"""Audit the research baseline, floor and front wall and walk E1 in real PIE."""

import json
import math
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
OUTPUT = ROOT/'AI/test_runs'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
CMD = unreal.SystemLibrary.get_command_line()
STAGE = re.search(r'-FrontHallStage=(study|floor|south|door|window|east|west|north|ceiling|walkthrough|handoff)', CMD)[1]
RUN = re.search(r'-FrontHallRun=(\d+)', CMD)[1]
result = dict(stage=STAGE, run=int(RUN), probes=0, reached=[])
state = {}
V = unreal.Vector


def trace(world, start, end, ignore):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world, V(*start), V(*end), 'Pawn', True, ignore, unreal.DrawDebugTrace.NONE, True)
    result['probes'] += 1
    return hit.to_tuple() if hit else None


def ground(world, x, y, ignore):
    hit = trace(world, (x, y, 8), (x, y, -32), ignore)
    assert hit, f'Missing support at {x}, {y}'
    return hit[5].z, hit[9]


def survey():
    plan = json.loads((ROOT/'docs/floorplans/mansion_design.json').read_text(encoding='utf-8'))
    assert next(r for r in plan['rooms']['G']['rooms'] if r[0] == 'FOY')[2:6] == [6, 0, 10, 10]
    assert next(h for h in plan['hooks']['G'] if h[0] == 'E1')[1:] == [9.4, 1.1]
    if STAGE == 'study':
        folder = ROOT/'AI/references/mansion-front-hall'
        sources = json.loads((folder/'sources.json').read_text(encoding='utf-8'))
        assert len({s['page'] for s in sources}) == 5
        assert all((folder/s['file']).read_bytes().startswith(b'\xff\xd8\xff') for s in sources)
        assert all((folder/f'study_{n}.png').stat().st_size > 10000 for n in ('approach','threshold','interior'))
        assert (folder/'notes.md').stat().st_size > 2000
        result['photos'] = len(sources)


def find_mesh(world, name):
    found = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor)
             if a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() == name]
    assert len(found) == 1, (name, len(found))
    actor = found[0]
    scale = actor.get_actor_scale3d()
    assert (scale.x, scale.y, scale.z) == (1., 1., 1.), name
    rotation = actor.get_actor_rotation()
    assert (rotation.pitch, rotation.yaw, rotation.roll) == (0., 0., 0.), name
    component = actor.static_mesh_component
    assert str(component.get_collision_profile_name()) == 'BlockAll', name
    for i in range(component.get_num_materials()):
        assert '/Game/Assets/PolyHaven/' in component.get_material(i).get_path_name(), (name,i)
    return actor


def floor_checks(world, player, foreground):
    slab = find_mesh(world, 'SM_Mansion_FrontHallSlab')
    basement_wall = find_mesh(world, 'SM_Mansion_B1_ExteriorWall')
    terrain = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Landscape)
    assert len(terrain) == 1
    heights = []
    for x in range(610, 1600, 25):
        for y in range(12, 1000, 25):
            z, actor = ground(world, x, y, [player,*foreground])
            assert actor == slab and -.58 < z < .12, (x,y,z,actor)
            heights.append(z)
    for x in (870, 905, 940, 973, 1008):
        a, court = ground(world,x,-1,[player,*foreground])
        b, inside = ground(world,x,1,[player,*foreground])
        assert court != slab and inside == slab and abs(a-b) < 1., (x,a,b,court,inside)
    for x in range(645, 1580, 25):
        # At the south-side overlap the slab's underside meets the basement wall.
        hit = trace(world,(x,380,5),(x,380,-28),[player,slab,*terrain])
        assert hit and hit[9] == basement_wall and abs(hit[5].z+20) < .2, (x,hit)
    result['floor_range_cm'] = [round(min(heights),3), round(max(heights),3)]
    return slab


def wall_checks(world, player, slab, foreground):
    wall = find_mesh(world, 'SM_Mansion_FrontHallSouth')
    limits = json.loads((ROOT/'SourceArt/MansionFrontHall/south.json').read_text(encoding='utf-8'))
    for x in range(617,1600,25):
        for z in range(1,379,25):
            expected = not any(low < x < high and bottom < z < top for low,high,bottom,top in limits['openings'])
            hit = trace(world,(x,25,z),(x,-52,z),[player,slab,*foreground])
            if expected:
                assert hit and hit[9] == wall, (x,z,hit)
            else:
                assert not hit or hit[9] != wall, (x,z,hit)
    for x in (630,800,1040,1160,1500,1575):
        # Prove contact 1 cm above the finished floor and through the buried overlap.
        _, actor = ground(world,x,-10,[player,wall])
        assert actor != wall
        hit = trace(world,(x,5,-4),(x,-42,-4),[player,slab])
        assert hit and hit[9] == wall,(x,hit)
    clear = limits['openings'][0]
    result['door_opening_cm'] = [clear[1]-clear[0], clear[3]]
    return wall


def window_actor(world):
    candidates = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                  if 'MansionFrontHall_window' in [str(t) for t in a.tags]]
    assert len(candidates) == 1, candidates
    actor, = candidates
    assert actor.static_mesh_component.static_mesh.get_name().endswith('WindowCenteredLarge01')
    scale = actor.get_actor_scale3d()
    assert (scale.x,scale.y,scale.z) == (1.,1.,1.), actor
    component = actor.static_mesh_component
    assert str(component.get_collision_profile_name()) == 'BlockAll', actor
    assert any(component.get_material(i).get_name() == 'M_PilotClearGlass'
               for i in range(component.get_num_materials()))
    return actor


def window_checks(world, player, window, wall):
    start_count = result['probes']
    for x in (1212,1230,1260,1292,1318,1350,1380,1408):
        for z in (62,71,92,124,151,185,213,245,270,278):
            hit = trace(world,(x,26,z),(x,-61,z),[player])
            assert hit and hit[9] in (window,wall), ('open window seam',x,z,hit)
    for x in (1270,1350):
        hit = trace(world,(x,26,152),(x,-61,152),[player])
        assert hit and hit[9] == window, ('glazing must block',x,hit)
    result['window_probes'] = result['probes']-start_count


def partition_checks(world, player, slab, south_wall, side, actor, extra=()):
    start_count = result['probes']
    layout = json.loads((ROOT/f'SourceArt/MansionFrontHall/{side}.json').read_text(encoding='utf-8'))
    axis = layout['axis_x']
    opening = layout['opening']
    direction = 1 if side == 'west' else -1
    inside,outside = axis+32*direction,axis-32*direction
    for y in range(12,993,25):
        for z in range(1,379,25):
            pass_through = opening and opening[0] < y < opening[1] and z < opening[3]
            hit = trace(world,(inside,y,z),(outside,y,z),[player,slab,*extra])
            if pass_through:
                assert not hit, ('study opening obstructed',y,z,hit)
            else:
                assert hit and hit[9] == actor, ('partition gap',side,y,z,hit)
    for z in range(1,379,25):
        for y in (14,17,20):
            hit = trace(world,(inside,y,z),(outside,-25,z),[player,slab,*extra])
            assert hit and hit[9] in (actor,south_wall), ('south corner gap',side,y,z,hit)
    for y in (50,250,550,800,950):
        a = trace(world,(inside,y,175),(outside,y,175),[player])
        b = trace(world,(outside,y,175),(inside,y,175),[player])
        assert a and b and a[9] == b[9] == actor and abs(abs(a[5].x-b[5].x)-20) < .2, (side,y,a,b)
        hit = trace(world,(inside,y,-4),(outside,y,-4),[player,slab,*unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Landscape)])
        assert hit and hit[9] == actor, ('buried wall bearing',side,y,hit)
    if opening:
        result['study_opening_cm'] = [opening[1]-opening[0], opening[3]]
    result['partition_probes'] = result.get('partition_probes',0)+result['probes']-start_count


def north_checks(world, player, slab, north, partitions, extra=()):
    start_count = result['probes']
    spec = json.loads((ROOT/'SourceArt/MansionFrontHall/north.json').read_text(encoding='utf-8'))
    low,high,_,top = spec['opening']
    axis = spec['axis_y']
    for x in range(617,1587,25):
        for z in range(1,378,25):
            hit = trace(world,(x,axis-33,z),(x,axis+33,z),[player,slab,*extra])
            if low < x < high and z < top:
                assert not hit, ('blocked gallery opening',x,z,hit)
            else:
                assert hit and hit[9] == north, ('north gap',x,z,hit)
    for side,inside,outside in (('west',638,580),('east',1562,1620)):
        for z in range(1,378,25):
            for y in (957,961,968,974,980):
                hit = trace(world,(inside,y,z),(outside,1025,z),[player,slab,*extra])
                assert hit and hit[9] in (north,partitions[side]), ('north corner gap',side,y,z,hit)
    terrain = unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Landscape)
    for x in (640,730,820,1170,1370,1570):
        a = trace(world,(x,axis-33,170),(x,axis+33,170),[player])
        b = trace(world,(x,axis+33,170),(x,axis-33,170),[player])
        assert a and b and a[9] == b[9] == north and abs(b[5].y-a[5].y-20) < .2,(x,a,b)
        support,part = ground(world,x,axis-2,[player,north])
        assert part == slab and abs(support) < .12,('north bearing slab',x,part)
        bottom = trace(world,(x,axis-26,-4),(x,axis+26,-4),[player,slab,*terrain])
        assert bottom and bottom[9] == north, ('north bearing overlap',x,bottom)
    result['gallery_opening_cm'] = [high-low,top]
    result['north_probes'] = result['probes']-start_count


def ceiling_checks(world,player,model,front,sides,north):
    start_count = result['probes']
    spec = json.loads((ROOT/'SourceArt/MansionFrontHall/ceiling.json').read_text(encoding='utf-8'))
    x0,y0,x1,y1 = spec['footprint']
    sx0,sy0,sx1,sy1 = spec['opening']
    bottom,top = spec['bottom'],spec['top']
    assert top-bottom == 25, spec
    ignored = [player,front,*sides.values(),north]
    clear_atrium,clear_stair = 0,0
    for x in range(613,1590,25):
        for y in range(13,989,25):
            hit = trace(world,(x,y,bottom-8),(x,y,top+8),ignored)
            stair = sx0 < x < sx1 and sy0 < y < sy1
            if x < x0 or stair:
                assert not hit, ('reserved overhead opening blocked',x,y,hit)
                clear_atrium += int(x < x0)
                clear_stair += int(stair)
            else:
                assert hit and hit[9] == model and abs(hit[5].z-bottom) < .25, ('ceiling gap',x,y,hit)
    joints = [(x,y) for x in range(1205,1590,25) for y in (-10,2,988,995)]
    joints.extend((x,y) for y in range(15,990,25) for x in (1588,1595))
    joints.extend((x,y) for x in (1588,1595) for y in (2,988,995))
    for x,y in joints:
        up = trace(world,(x,y,bottom-8),(x,y,top+8),ignored)
        down = trace(world,(x,y,top+8),(x,y,bottom-8),ignored)
        assert up and down and up[9] == down[9] == model, ('ceiling joint gap', x,y,up,down)
        assert abs(up[5].z-bottom) < .25 and abs(down[5].z-top) < .25, (x,y,up,down)
    for x,y,start,end,wall in (
        (1300,-10,(1300,15,366),(1300,-40,366),front),
        (1555,995,(1555,966,366),(1555,1020,366),north),
        (1595,550,(1572,550,366),(1625,550,366),sides['east']),
    ):
        support = trace(world,start,end,[player,model])
        assert support and support[9] == wall, ('missing ceiling support', x,y,support)
    result.update(ceiling_probes=result['probes']-start_count,ceiling_joint_locations=len(joints),
                  clear_atrium_probes=clear_atrium,clear_stair_probes=clear_stair)


def walkthrough_joints(world, player, slab, front, north, sides, foreground, cap):
    """Sample just inside the flooring and directly through each assembled corner."""
    start_count = result['probes']
    ignore_floor = [player,front,*foreground]
    runs = (
        (front, range(617,1590,25), lambda x: (x,1), lambda x: (x,-42), (850,1030)),
        (north, range(617,1590,25), lambda x: (x,989), lambda x: (x,1024), (907.5,1092.5)),
        (sides['west'], range(13,990,25), lambda y: (611,y), lambda y: (577,y), (350,450)),
        (sides['east'], range(13,990,25), lambda y: (1589,y), lambda y: (1623,y), (0,0)),
    )
    for wall,stations,inner,outer,opening in runs:
        for station in stations:
            start,end = inner(station),outer(station)
            height,part = ground(world,*start,ignore_floor)
            assert part == slab and abs(height) < .12, ('missing floor at wall edge', start, part)
            if not opening[0] < station < opening[1]:
                hit = trace(world,(*start,1),(*end,1),[player,slab])
                assert hit and hit[9] == wall, ('open wall at floor',start,hit)
    result['floor_edge_probes'] = result['probes']-start_count
    start_count = result['probes']
    for side,start_x,end_x in (('west',627,570),('east',1573,1630)):
        for wall,start_y,end_y in ((front,19,-40),(north,971,1038)):
            for z in range(1,379,25):
                for shift in (-3,0,3):
                    hit = trace(world,(start_x,start_y+shift,z),(end_x,end_y,z),[player,slab,cap])
                    assert hit and hit[9] in (sides[side],wall), ('open corner',side,start_y,z,hit)
    result['corner_probes'] = result['probes']-start_count


def door_parts(world):
    found = {}
    for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor):
        if 'MansionFrontHall_door' not in [str(t) for t in actor.tags]:
            continue
        mesh = actor.static_mesh_component.static_mesh
        assert '/Game/Assets/PolyHaven/' in mesh.get_path_name(), mesh
        scale = actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z) == (1.,1.,1.),actor
        assert str(actor.static_mesh_component.get_collision_profile_name()) == 'BlockAll',actor
        found[mesh.get_name().removeprefix('SM_Mansion_WideDoor')] = actor
    assert set(found) == {'Frame','Left','Right'},found
    return found


def closed_door(world, player, door):
    for x, leaf in ((900,'Right'),(980,'Left')):
        for z in (55,108,155):
            hit = trace(world,(x,-72,z),(x,20,z),[player])
            assert hit and hit[9] == door[leaf], (x,z,leaf,hit)
    for x in (855,1025):
        for z in range(20,221,25):
            hit = trace(world,(x,-72,z),(x,26,z),[player])
            assert hit and hit[9] == door['Frame'], ('jamb',x,z,hit)
    for x in range(870,1011,20):
        hit = trace(world,(x,-72,245),(x,26,245),[player])
        assert hit and hit[9] == door['Frame'], ('head',x,hit)
    result['both_leaves_block_when_shut'] = True


def open_door(world, player, door):
    widths = []
    for y in (-29,-17,-4):
        for z in (50,106,165):
            a = trace(world,(940,y,z),(830,y,z),[player])
            b = trace(world,(940,y,z),(1050,y,z),[player])
            assert a and b,(y,z,a,b)
            widths.append(b[5].x-a[5].x)
    assert min(widths) > 130, widths
    for x in (928,940,952):
        threshold = trace(world,(x,-17,8),(x,-17,-6),[player])
        assert threshold and threshold[9] == door['Frame'] and 0 <= threshold[5].z <= 2.2, threshold
    result['minimum_open_clearance_cm'] = round(min(widths),2)


def begin_walk(world, player, movement, now):
    path = [(940,-740),(940,-425),(940,-155),(940,65),(940,300)]
    if STAGE == 'handoff':
        path += [(940,620),(1000,910),(1000,1070),(1000,910),(940,620),(940,300),
                 (940,65),(940,-155),(940,-425)]
    elif STAGE == 'walkthrough':
        path += [(1155,175),(1170,52),(1538,52),(1538,370),(1538,710),(1538,938),
                 (1220,938),(1000,938),(1000,1065),(1000,938),(820,938),(662,938),
                 (662,725),(665,400),(536,400),(665,400),(662,220),(662,55),
                 (790,58),(801,176),(940,178),(940,70),(940,-150),(940,-425)]
    elif STAGE in ('west','north','ceiling'):
        path += [(940,400),(673,400),(536,400),(673,400),(940,400)]
        if STAGE in ('north','ceiling'):
            path += [(1000,910),(1000,1065),(1000,910)]
    if STAGE not in ('walkthrough','handoff'):
        path += [(940,610),(1130,835),(940,610),(940,300),(940,70),(940,-150),(940,-425)]
    route = [(x,y,ground(world,x,y,[player])[0]) for x,y in path]
    x,y,z = route[0]
    movement.stop_movement_immediately()
    assert player.set_actor_location(V(x,y,z+93),False,True)
    state.update(route=route,i=0,at=now,phase='walk')


def finish(error=None):
    result.update(passed=error is None, error=error)
    (OUTPUT/f'mansion_front_hall_{STAGE}_{RUN}.json').write_text(
        json.dumps(result, indent=2)+'\n', encoding='utf-8')
    unreal.log(f'[FrontHallQA] {STAGE} {RUN} {"PASS" if error is None else "FAIL"}\n{error or ""}')
    unreal.unregister_slate_post_tick_callback(callback)
    LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(_delta):
    try:
        world = EDITOR.get_game_world()
        if not world:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now < 1:
            return
        player = unreal.GameplayStatics.get_player_character(world, 0)
        assert player and player.get_class().get_name() == 'EchoTraversalCharacter'
        movement = player.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            capsule = player.get_component_by_class(unreal.CapsuleComponent)
            assert capsule.get_scaled_capsule_radius() == 42 and capsule.get_scaled_capsule_half_height() == 90
            door = door_parts(world) if STAGE not in ('study','floor','south') else {}
            window = window_actor(world) if STAGE not in ('study','floor','south','door') else None
            sides = ('east','west') if STAGE in ('west','north','ceiling','walkthrough') else (
                ('east',) if STAGE == 'east' else ())
            partitions = {side:find_mesh(world,f'SM_Mansion_FrontHall{side.title()}') for side in sides}
            foreground = [*door.values(),*partitions.values(),*([window] if window else [])]
            if STAGE == 'handoff':
                foreground.extend(a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                                  if a.actor_has_tag('UpperAccess') or a.actor_has_tag('UpperStructure'))
            north = find_mesh(world,'SM_Mansion_FrontHallNorth') if STAGE in ('north','ceiling','walkthrough') else None
            cap = find_mesh(world,'SM_Mansion_FrontHallCeiling') if STAGE in ('ceiling','walkthrough') else None
            if north:
                foreground.append(north)
            if cap:
                foreground.append(cap)
            if STAGE != 'study':
                slab = floor_checks(world, player, foreground)
                if STAGE != 'floor':
                    wall = wall_checks(world, player, slab, foreground)
                    if window:
                        window_checks(world,player,window,wall)
                    overhead = [cap] if cap else []
                    for side,actor in partitions.items():
                        partition_checks(world,player,slab,wall,side,actor,overhead)
                    if north:
                        north_checks(world,player,slab,north,partitions,overhead)
                    if cap:
                        ceiling_checks(world,player,cap,wall,partitions,north)
                    if STAGE == 'walkthrough':
                        walkthrough_joints(world,player,slab,wall,north,partitions,foreground,cap)
            if door:
                for leaf in ('Left','Right'):
                    assert door[leaf].set_actor_rotation(unreal.Rotator(yaw=180),True)
                state.update(phase='close',at=now,door=door)
            else:
                begin_walk(world,player,movement,now)
            return
        if state['phase'] == 'close':
            if now-state['at'] > .24:
                door = state['door']
                closed_door(world,player,door)
                for leaf,yaw in (('Left',90),('Right',270)):
                    assert door[leaf].set_actor_rotation(unreal.Rotator(yaw=yaw),True)
                state.update(phase='open',at=now)
            return
        if state['phase'] == 'open':
            if now-state['at'] > .24:
                open_door(world,player,state['door'])
                begin_walk(world,player,movement,now)
            return
        if state['i'] == len(state['route']):
            finish()
            return
        x,y,z = state['route'][state['i']]
        loc = player.get_actor_location()
        distance = math.hypot(x-loc.x,y-loc.y)
        assert now-state['at'] < 6 and loc.z >= 78, f'Stuck or fell at {loc} going to {(x,y,z)}'
        if distance < 9 and abs(loc.z-90-z) < 6 and movement.is_moving_on_ground():
            movement.stop_movement_immediately()
            result['reached'].append([x,y,round(loc.z-90,2)])
            state.update(i=state['i']+1,at=now)
        elif distance > .1:
            player.add_movement_input(V((x-loc.x)/distance,(y-loc.y)/distance,0),
                                      min(1,max(.18,distance/68)),True)
    except Exception:
        finish(traceback.format_exc())


callback = unreal.register_slate_post_tick_callback(tick)
try:
    survey()
    if STAGE != 'study':
        ground_report = OUTPUT/'estate_ground_latest.json'
        ground_report.unlink(missing_ok=True)
        unreal.SystemLibrary.execute_console_command(EDITOR.get_editor_world(),'Faultline.EstateGroundCheck')
        audit = json.loads(ground_report.read_text(encoding='utf-8-sig'))
        for key in ('ground_holes','height_errors','component_join_errors','below_horizon_void'):
            assert not audit[key], (key,audit[key][:3])
    LEVELS.editor_request_begin_play()
except Exception:
    finish(traceback.format_exc())
