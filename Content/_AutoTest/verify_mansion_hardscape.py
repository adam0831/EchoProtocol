"""Check contacts and walk the finished hardscape in a fresh Windows session."""

import json
import math
from pathlib import Path
import re
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
OUT = ROOT/'AI/test_runs'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector
CMD = unreal.SystemLibrary.get_command_line()
STAGE = re.search(r'-HardscapeStage=(drive|walk|helipad)',CMD)[1]
RUN = re.search(r'-HardscapeRun=(\d+)',CMD)[1]
parts = json.loads((ROOT/f'SourceArt/MansionHardscape/{STAGE}.json').read_text(encoding='utf-8'))['parts']
result = dict(stage=STAGE,run=int(RUN),surface_probes=0,contact_probes=0,joint_probes=0,reached=[])
state = {}


def cast(world,a,b,ignored):
    row = unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(*a),V(*b),'Pawn',True,ignored,unreal.DrawDebugTrace.NONE,True)
    return row.to_tuple() if row else None


def ground(world,player,x,y):
    row = cast(world,(x,y,390),(x,y,-750),[player])
    assert row, f'No support at X {x}, Y {y}'
    return row[5].z,row[9]


def contacts(world,player):
    all_meshes = unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    active = [actor for actor in all_meshes if f'Hardscape_{STAGE}' in [str(t) for t in actor.tags]]
    assert len(active)==len(parts),len(active)
    found = {actor.static_mesh_component.static_mesh.get_name():actor for actor in active}
    assert len(found)==len(parts)
    highest = 0.
    for spec in parts:
        name = spec['name']
        actor = found[name]
        comp = actor.static_mesh_component
        scale = actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.),name
        assert str(comp.get_collision_profile_name())=='BlockAll',name
        for j in range(comp.get_num_materials()):
            mat = comp.get_material(j)
            assert mat and '/Game/Assets/PolyHaven/' in mat.get_path_name(),(name,j,mat)
        for x,y,expected in spec['probes']:
            top = cast(world,(x,y,expected+12),(x,y,expected-8),[player])
            assert top and top[9]==actor, f'Missing or crossed surface {name} at {(x,y,expected)} hit {top}'
            delta = abs(top[5].z-expected)
            assert delta < 1.42, (name,x,y,top[5].z,expected)
            highest = max(highest,delta)
            result['surface_probes'] += 1
            base = cast(world,(x,y,expected+6),(x,y,expected-spec['depth']-6),[player,*all_meshes])
            assert base and isinstance(base[9],unreal.Landscape),(name,x,y,base)
            reveal = top[5].z-base[5].z
            assert -.26<=reveal<=spec['depth']-3.5,(name,x,y,reveal)
            result['contact_probes'] += 1
    result['max_surface_error_cm'] = round(highest,3)
    return found


def seam(world,player,a,b,ceiling=4):
    za,_ = ground(world,player,*a)
    zb,_ = ground(world,player,*b)
    result['joint_probes'] += 1
    assert abs(za-zb)<=ceiling,(a,b,za,zb)


def drive(world,player,found):
    for y in (-3370,-3100,-2700,-2250,-1750,-1050):
        z,_ = ground(world,player,1000,y)
        a = cast(world,(1000,y,z+7),(675,y,z+7),[player])
        b = cast(world,(1000,y,z+7),(1325,y,z+7),[player])
        assert a and b and a[9]==found['SM_Mansion_WestDriveCurb'] and b[9]==found['SM_Mansion_EastDriveCurb'], +            (y,a,b)
        assert abs(b[5].x-a[5].x-600)<.7,(y,a[5].x,b[5].x)
        result['joint_probes'] += 2
    for x in (740,850,960,1070,1180,1280):
        seam(world,player,(x,-805),(x,-795))
    for x in (850,940,1000):
        seam(world,player,(x,-5),(x,5))
    result['lane_clear_cm'] = 600
    return [[(1000,-3880),(1000,-3500),(1000,-2850),(1000,-2200),(1000,-1510),
             (1000,-850),(960,-480),(940,-35),(940,35),(940,-30)]]


def walk(world,player,found):
    for x in (-1550,-1220,-920,-560,-220):
        seam(world,player,(x,3206),(x,3214),4.2)
    for y in (3065,3100,3140,3170):
        seam(world,player,(396,y),(405,y))
    for x in (2620,2660,2710):
        seam(world,player,(x,3495),(x,3505))
    for x,y in ((-1585,3530),(-215,3500),(-700,3315),(-780,3785)):
        _,actor = ground(world,player,x,y)
        assert actor==found['SM_Mansion_PoolCoping'],(x,y,actor)
        result['joint_probes'] += 1
    z,actor = ground(world,player,-900,3550)
    assert isinstance(actor,unreal.Landscape) and abs(z+12)<.3,(actor,z)
    seam(world,player,(3917,1150),(3928,1150),6)
    result['pool_outline_cm'] = [1400,500]
    return [
        [(-1890,3130),(-1480,3130),(-1480,3250),(-1000,3250),(-1000,3130),(-450,3130),
         (-85,3130),(405,3110),(1090,3170),(1810,3260),(2670,3450),(2670,3570)],
        [(3980,1150),(4320,1140),(4610,1055),(4850,1020),(5110,993),(5360,1190),(5620,1455)],
    ]


def helipad(world,player,found):
    tile = found['SM_Mansion_HelipadDeck'].static_mesh_component
    assert tile.get_num_materials()==2
    assert {tile.get_material(i).get_name() for i in range(2)}=={'MI_LandingMark','MI_LandingConcrete'}
    data = []
    for x in (4210,4500,4800,5100,5500,5800,5990):
        for y in (3810,4100,4400,4700,5100,5450,5590):
            height,actor = ground(world,player,x,y)
            assert actor==found['SM_Mansion_HelipadDeck'],(x,y,actor)
            assert not cast(world,(x,y,height+1),(x,y,height+600),[player]),(x,y)
            data.append(height)
    assert max(data)-min(data)<.26,data
    for v in range(3900,5501,50):
        for x in (4185,6015):
            _,actor = ground(world,player,x,v)
            assert actor==found['SM_Mansion_HelipadEdge'],(x,v,actor)
        seam(world,player,(4180,v),(4207,v))
        seam(world,player,(5993,v),(6020,v))
    for x in range(4300,5901,100):
        seam(world,player,(x,3780),(x,3807))
        seam(world,player,(x,5592),(x,5620))
    seam(world,player,(4166,4400),(4174,4400))
    result.update(pad_size_cm=[1800,1800],level_range_cm=round(max(data)-min(data),3))
    return [[(3900,4200),(4050,4400),(4187,4400),(4420,4400),(5100,4700),(5740,4740),
             (5750,5200),(5100,5430),(4450,5150),(4200,4430),(4100,4400)]]


def world_ground_audit():
    path = OUT/'estate_ground_latest.json'
    path.unlink(missing_ok=True)
    unreal.SystemLibrary.execute_console_command(EDITOR.get_editor_world(),'Faultline.EstateGroundCheck')
    check = json.loads(path.read_text(encoding='utf-8-sig'))
    for key in ('ground_holes','height_errors','component_join_errors','below_horizon_void'):
        assert not check[key],(key,check[key][:3])
    result['ground'] = check


def finish(error=None):
    result.update(passed=not error,error=error)
    (OUT/f'mansion_hardscape_{STAGE}_{RUN}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[HardscapeQA] {STAGE} {RUN} {"FAIL" if error else "PASS"}\n{error or ""}')
    unreal.unregister_slate_post_tick_callback(callback)
    LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def begin(player,movement,now):
    x,y,z = state['routes'][state['walk']][0]
    movement.stop_movement_immediately()
    assert player.set_actor_location(V(x,y,z+93),False,True)
    state.update(at=now,index=0)


def tick(_delta):
    try:
        world = EDITOR.get_game_world()
        if not world:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now<1:
            return
        player = unreal.GameplayStatics.get_player_character(world,0)
        assert player and player.get_class().get_name()=='EchoTraversalCharacter'
        move = player.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            cap = player.get_component_by_class(unreal.CapsuleComponent)
            assert cap.get_scaled_capsule_radius()==42 and cap.get_scaled_capsule_half_height()==90
            found = contacts(world,player)
            walks = {'drive':drive,'walk':walk,'helipad':helipad}[STAGE](world,player,found)
            routes = [[(x,y,ground(world,player,x,y)[0]) for x,y in walk] for walk in walks]
            state.update(routes=routes,walk=0)
            begin(player,move,now)
            return
        route = state['routes'][state['walk']]
        if state['index']==len(route):
            state['walk'] += 1
            if state['walk']==len(state['routes']):
                finish()
            else:
                begin(player,move,now)
            return
        x,y,z = route[state['index']]
        here = player.get_actor_location()
        distance = math.hypot(x-here.x,y-here.y)
        foot = here.z-90
        assert now-state['at']<7 and foot>-460, f'Stuck or fell at {here} on the way to {(x,y,z)}'
        if distance<9 and abs(foot-z)<9 and move.is_moving_on_ground():
            move.stop_movement_immediately()
            result['reached'].append([x,y,round(foot,2)])
            state.update(at=now,index=state['index']+1)
        elif distance>.1:
            player.add_movement_input(V((x-here.x)/distance,(y-here.y)/distance,0),
                                      min(1,max(.19,distance/75)),True)
    except Exception:
        finish(traceback.format_exc())


callback = unreal.register_slate_post_tick_callback(tick)
try:
    world_ground_audit()
    LEVELS.editor_request_begin_play()
except Exception:
    finish(traceback.format_exc())
