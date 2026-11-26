"""Audit the estate and walk the changed terrain in a clean Windows PIE session."""

import json
import math
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector
CMD = unreal.SystemLibrary.get_command_line()
STAGE = re.search(r'-OuterStage=(helipad|storm|hills)',CMD)[1]
RUN = re.search(r'-OuterRun=(\d+)',CMD)[1]
spec = json.loads((ROOT/'SourceArt/MansionLandscape/estate_grade.json').read_text(encoding='utf-8'))
design = spec['checkpoint_edits'][STAGE]
result = dict(stage=STAGE,run=int(RUN),probes=0,reached=[])
state = {}


def trace(world,player,a,b,ignore=()):
    result['probes'] += 1
    row = unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(*a),V(*b),'Pawn',True,[player,*ignore],unreal.DrawDebugTrace.NONE,True)
    return row.to_tuple() if row else None


def height(world,player,x,y):
    row = trace(world,player,(x,y,3200),(x,y,-620))
    assert row and isinstance(row[9],unreal.Landscape),f'No terrain at ({x}, {y}), hit {row}'
    return row[5].z


def grounded(world,player,x,y,z):
    hit = trace(world,player,(x,y,z+14),(x,y,z-28))
    assert hit and abs(hit[5].z-z)<8, f'No walking surface at ({x}, {y}, {z}), hit {hit}'
    return hit[5].z


def helipad(world,player):
    west,south,east,north = design['box_cm']
    surveyed = []
    for x in range(west-100,east+101,50):
        for y in range(south-100,north+101,50):
            surveyed.append(height(world,player,x,y))
            if x%200==0 and y%200==0:
                assert not trace(world,player,(x,y,-27.5),(x,y,650)), f'Obstruction over pad at {(x,y)}'
    assert max(surveyed)-min(surveyed)<.35 and abs(sum(surveyed)/len(surveyed)+28)<.25, +        (min(surveyed),max(surveyed))
    route = []
    most = 0.
    waypoints = design['access']
    for (ax,ay,_),(bx,by,_) in zip(waypoints,waypoints[1:]):
        length = math.hypot(bx-ax,by-ay)
        samples = max(1,math.ceil(length/50))
        heights = [height(world,player,ax+(bx-ax)*i/samples,ay+(by-ay)*i/samples)
                   for i in range(samples+1)]
        most = max(most,max(abs(b-a)/(length/samples) for a,b in zip(heights,heights[1:])))
        route.append((ax,ay,heights[0]))
    route.append((5100,4700,height(world,player,5100,4700)))
    for x,y in ((5800,4050),(5800,5350),(4500,5350),(4500,4300),(5100,4700)):
        route.append((x,y,height(world,player,x,y)))
    result.update(level_ground_samples=len(surveyed),level_range_cm=round(max(surveyed)-min(surveyed),3),
                  max_approach_grade_percent=round(most*100,2))
    assert most<.075, most
    return route


def storm(world,player):
    upstream = design['upstream']
    measured = []
    for x,y,z in upstream:
        # The first four stations after the mouth cross the existing concrete
        # apron. The projected ditch bed continues on earth beyond that slab.
        on_apron = 5110 < x < 5300 and y < 1750
        expected = -360-5*(x-3640)/1660 if on_apron else z
        found = grounded(world,player,x,y,expected)
        assert abs(found-expected)<(1 if on_apron else 4.5),(x,y,expected,found)
        measured.append(found)
    # The upper turn overlaps the concrete apron. Sample its centre transition separately.
    for x,y,z in ((5290,1560,-365),(5305,1570,-365),(5250,1610,-366.4),(5200,1660,-367.8)):
        grounded(world,player,x,y,z)
    for y in range(1800,2251,50):
        centre = height(world,player,5150,y)
        for x in (5100,5200):
            side = height(world,player,x,y)
            assert abs(side-centre)<4.3,(x,y,centre,side)
    receiver = []
    for x,y,z in design['receiving_cut']:
        if y<=2360:
            # The outlet end includes its pipe and bedding. Probe the earth after it.
            continue
        ground = height(world,player,x,y)
        assert abs(ground-z)<7,(x,y,z,ground)
        receiver.append(ground)
    assert all(b<a for a,b in zip(receiver,receiver[1:])),receiver
    for offset in (-10,0,10):
        hit = trace(world,player,(4788,2360,-372+offset),(5162,2360,-364.5+offset))
        assert not hit,f'Existing water bore is blocked at {offset} cm, hit {hit}'
    for x,y,z in ((4550,1075,-38),(4830,1050,-67),(5130,1010,-94),(5450,1230,-128),(5640,1475,-165)):
        assert abs(height(world,player,x,y)-z)<26
    for x in range(4800,5210,20):
        for y in range(1340,1790,20):
            cover = trace(world,player,(x,y,250),(x,y,-460))
            assert cover,f'Sky gap at the drain rim at X {x}, Y {y}'
            assert cover[5].z >= -375, f'Unsupported rim at X {x}, Y {y}, ground Z {cover[5].z}'
    for x in range(4760,5111,25):
        z = -360-5*(x-3640)/1660
        for y in (1455,1560,1665):
            hit = trace(world,player,(x,y,z+9),(x,y,z+222))
            assert not hit, f'Roof cover clipped the passage at {(x,y)}: {hit}'
    route = [(5160,1560,-364.58),(5290,1560,-365),(5305,1570,-365),(5250,1610,-366.4),
             (5200,1660,-367.83),(5150,1780,-370),(5150,1930,-373.64),(5150,2160,-378.24)]
    route = [(x,y,grounded(world,player,x,y,z)) for x,y,z in route]
    result.update(bed_centre_probes=len(upstream),downstream_drop_cm=round(receiver[0]-receiver[-1],1),
                  head_to_pipe_drop_cm=round(measured[0]-measured[-1],1),pipe_bore_cm=35)
    return route + list(reversed(route[:-1]))


def hills(world,player):
    grades = []
    peaks = []
    for angle in range(0,360,15):
        direction = (math.cos(math.radians(angle)),math.sin(math.radians(angle)))
        values = []
        for r in range(3750,20751,250):
            x,y = 2000+r*direction[0],1250+r*direction[1]
            if -22900<x<27300 and -23700<y<26500:
                values.append((r,height(world,player,x,y)))
        for (a,z),(b,h) in zip(values,values[1:]):
            if a>=9500:
                grades.append(abs(h-z)/(b-a))
        peaks.append(max(z for _,z in values))
    assert max(grades)<.32 and max(peaks)>1450,(max(grades),max(peaks))
    route_xy = [(7000,4500),(7480,4500),(7800,4600),(8175,4700),(8525,4800),(8900,4875)]
    route = [(x,y,height(world,player,x,y)) for x,y in route_xy]
    near_grades = []
    for (ax,ay,_),(bx,by,_) in zip(route,route[1:]):
        length = math.hypot(bx-ax,by-ay)
        samples = math.ceil(length/50)
        measured = [height(world,player,ax+(bx-ax)*i/samples,ay+(by-ay)*i/samples)
                    for i in range(samples+1)]
        near_grades.extend(abs(b-a)/(length/samples) for a,b in zip(measured,measured[1:]))
    assert max(near_grades)<.095,max(near_grades)
    for x,y,z in route:
        for yaw in range(0,360,30):
            angle = math.radians(yaw)
            end = (x+70000*math.cos(angle),y+70000*math.sin(angle),z-880)
            assert trace(world,player,(x,y,z+170),end),f'Void in foothills at {(x,y,yaw)}'
    result.update(outer_grade_samples=len(grades),highest_sample_cm=round(max(peaks),1),
                  max_radial_grade_percent=round(max(grades)*100,2),
                  max_foothill_walk_grade_percent=round(max(near_grades)*100,2))
    return route+list(reversed(route[:-1]))


def estate_audit():
    latest = ROOT/'AI/test_runs/estate_ground_latest.json'
    latest.unlink(missing_ok=True)
    unreal.SystemLibrary.execute_console_command(WORLD.get_editor_world(),'Faultline.EstateGroundCheck')
    audit = json.loads(latest.read_text(encoding='utf-8-sig'))
    fields = ('ground_holes','height_errors','component_join_errors','below_horizon_void')
    issues = {key:audit[key] for key in fields if audit[key]}
    result['estate_ground'] = audit
    assert not issues,{key:value[:5] for key,value in issues.items()}


def finish(error=None):
    result.update(passed=not error,error=error)
    receipt = ROOT/f'AI/test_runs/mansion_outer_{STAGE}_{RUN}.json'
    receipt.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[OuterGroundQA] {STAGE} {RUN} {"FAIL" if error else "PASS"}\n{error or ""}')
    unreal.unregister_slate_post_tick_callback(callback)
    LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(_delta):
    try:
        world = WORLD.get_game_world()
        if not world:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now<1.0:
            return
        player = unreal.GameplayStatics.get_player_character(world,0)
        assert player and player.get_class().get_name()=='EchoTraversalCharacter'
        movement = player.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            cap = player.get_component_by_class(unreal.CapsuleComponent)
            assert cap.get_scaled_capsule_radius()==42 and cap.get_scaled_capsule_half_height()==90
            assert len(unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Landscape))==1
            route = {'helipad':helipad,'storm':storm,'hills':hills}[STAGE](world,player)
            state.update(route=route,index=0,time=now)
            x,y,z = route[0]
            movement.stop_movement_immediately()
            assert player.set_actor_location(V(x,y,z+93),False,True)
            return
        if state['index']==len(state['route']):
            finish()
            return
        x,y,z = state['route'][state['index']]
        here = player.get_actor_location()
        distance = math.hypot(x-here.x,y-here.y)
        foot = here.z-90
        assert now-state['time']<9 and foot>-525, f'Stuck or fell at {here} going to {(x,y,z)}'
        if distance<10 and abs(foot-z)<9 and movement.is_moving_on_ground():
            movement.stop_movement_immediately()
            result['reached'].append([x,y,round(foot,1)])
            state.update(index=state['index']+1,time=now)
        elif distance>.1:
            player.add_movement_input(V((x-here.x)/distance,(y-here.y)/distance,0),
                                      min(1.,max(.19,distance/75)),True)
    except Exception:
        finish(traceback.format_exc())


callback = unreal.register_slate_post_tick_callback(tick)
try:
    estate_audit()
    LEVELS.editor_request_begin_play()
except Exception:
    finish(traceback.format_exc())
