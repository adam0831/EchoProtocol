"""Run targeted collision and first-person movement checks in a fresh Windows PIE session."""

import json
import math
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
ENV = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector
CMD = unreal.SystemLibrary.get_command_line()
STAGE = re.search(r'-EstateCheckpoint=(drain|stair|garden)', CMD)[1]
RUN = re.search(r'-EstateRun=(\d+)', CMD)[1]
result = dict(stage=STAGE, run=int(RUN), probes=0, reached=[])
state = {'route': None}


def trace(world, player, a, b, other=()):
    result['probes'] += 1
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world, V(*a), V(*b), 'Pawn', True, [player, *other], unreal.DrawDebugTrace.NONE, True)
    return hit.to_tuple() if hit else None


def ground(world, player, x, y, z=0, margin=25, landscape=False):
    hit = trace(world, player, (x, y, z+margin), (x, y, z-margin))
    assert hit, f'Ground missing at {x}, {y}, expected {z} ± {margin}'
    if landscape:
        assert isinstance(hit[9], unreal.Landscape), f'Expected landscape at {(x,y)}, hit {hit[9]}'
    return hit[5].z, hit[9]


def drain(world, player):
    def invert(x):
        return -360 - 5 * max(0, x - 3640) / 1660

    for x in range(3670, 5281, 25):
        for y in (1455, 1560, 1665):
            floor, actor = ground(world, player, x, y, invert(x), 10)
            assert abs(floor-invert(x)) < .6, f'E3 floor at {(x, y)} = {floor}'
            assert actor.static_mesh_component.static_mesh.get_name() == 'SM_Mansion_E3_Lining'
            hit = trace(world, player, (x, y, floor+10), (x, y, floor+222))
            assert not hit, f'Blocked E3 at {(x, y)} by {hit[9] if hit else ""}'
        if x < 5100:
            for y in (1440, 1680):
                hit = trace(world, player, (x, 1560, invert(x)+95), (x,y+math.copysign(10,y-1560),invert(x)+95))
                assert hit and abs(hit[5].y-y) < .45, f'Unsealed E3 side at {(x,y)}, hit {hit}'
    along_bed = [(5290,1560),(5305,1570),(5250,1610),(5200,1660),(5150,1730),(5150,1840),(5150,1940)]
    grades = [ground(world, player, x, y, -367, 32)[0] for x,y in along_bed]
    assert max(abs(b-a) for a,b in zip(grades, grades[1:])) < 11, grades
    # The pre-existing downhill footpath and water-only pipe remain separate.
    for x,y,z in ((4550,1075,-38),(4830,1050,-67),(5130,1010,-94),(5450,1230,-128),(5640,1475,-165)):
        ground(world, player, x, y, z, 30, landscape=True)
    for offset in (-10,0,10):
        hit = trace(world, player, (4788,2360,-372+offset), (5162,2360,-364.5+offset))
        assert not hit, f'Water-only bore is blocked at height {offset}'
    route = [(3180,1560,-360),(3550,1560,-360),(3890,1560,invert(3890)),
             (4500,1560,invert(4500)),(5100,1560,invert(5100))]
    route += [(x,y,z) for (x,y),z in zip(along_bed,grades)]
    result.update(drain_clear_cm=240, drain_headroom_cm=230, ditch_join_cm=[5305,1570,round(grades[1],2)])
    return route + list(reversed(route[:-1]))


def stair(world, player):
    # The tenth riser of each flight lands on the upper platform.
    for tread in range(9):
        for x, y0, direction, base, name in (
            (2687,1370,1,-360,'SM_Pilot_Lower_Flight_1'),
            (2514,1670,-1,-180,'SM_Pilot_Lower_Flight_2'),
        ):
            y = y0 + direction*(tread+.5)*300/9
            expected = base+(tread+1)*18
            z, actor = ground(world, player, x,y,expected,4)
            assert actor.static_mesh_component.static_mesh.get_name() == name, (name, x,y,z,actor)
            assert abs(z-expected)<.4, (x,y,z,expected)
    for y, expected in ((1725,-180),(1345,0),(1255,0)):
        z, actor = ground(world,player,2514,y,expected,8)
        assert abs(z-expected)<.4, (y,z,actor)
    # Test across the width near the two stair/landing joints and the outer sill.
    for x in range(2460, 2570, 25):
        last, _ = ground(world,player,x,1374,-18,2)
        landing, _ = ground(world,player,x,1366,0,2)
        assert abs(landing-last-18)<.5, (x,last,landing)
        lip,_ = ground(world,player,x,1214,0,3)
        terrain,_ = ground(world,player,x,1206,-2,4,landscape=True)
        assert 0 <= lip-terrain < 3, (x,lip,terrain)
    for x in range(2630, 2740, 25):
        last,_ = ground(world,player,x,1666,-198,3)
        landing,_ = ground(world,player,x,1674,-180,3)
        assert abs(landing-last-18)<.5, (x,last,landing)
    for y in range(1425, 1826, 25):
        for inner, outer in ((2450,2360),(2750,2840)):
            z, _ = ground(world,player,outer,y,-2,3)
            assert abs(z+2)<.45, (outer,y,z)
            for h in (10,100):
                hit = trace(world,player,(outer,y,h),(inner,y,h))
                assert hit and hit[9].static_mesh_component.static_mesh.get_name() == 'SM_Mansion_B1_StairCore', \
                    f'Stair shaft guard missing at {(outer,y,h)}'
    for x in range(2360, 2850, 25):
        z, _ = ground(world,player,x,1880,-2,3)
        assert abs(z+2)<.45, (x,1880,z)
    outside, _ = ground(world,player,2514,1140,0,10,landscape=True)
    route = [(2687,1190,-360),(2687,1725,-180),(2514,1725,-180),
             (2514,1310,0),(2514,1255,0),(2514,1140,outside)]
    result.update(stair_rise_cm=360, riser_cm=18, risers=20)
    return route + list(reversed(route[:-1]))


def garden(world, player):
    for x in range(450, 2851, 100):
        for y in range(2850, 3451, 50):
            expected = -2 - (y-2800)*.015
            measured,_ = ground(world,player,x,y,expected,15,landscape=True)
            assert abs(measured-expected) <= 1.2, (x,y,expected,measured)
    for x in range(-1600,-199,50):
        for y in range(3300,3801,50):
            expected = -12
            measured,_ = ground(world,player,x,y,expected,15,landscape=True)
            assert abs(measured-expected) <= 1.2, (x,y,expected,measured)
    for x in range(-1650,-149,50):
        for y in (3250,3850):
            ground(world,player,x,y,-12,6,landscape=True)
    points = [(-1725,3250),(-1425,3250),(-925,3250),(-425,3250),(-100,3250),
              (175,3250),(450,3250),(1100,3250),(1760,3250),(2500,3250),
              (2800,3250),(2800,2900)]
    result['terrace_slope_percent'] = 1.5
    route = [(x,y,ground(world,player,x,y,-12,18,landscape=True)[0]) for x,y in points]
    return route + list(reversed(route[:-1]))


def finish(error=None):
    result.update(passed=not error,error=error)
    out = ROOT / f'AI/test_runs/mansion_checkpoint_{STAGE}_{RUN}.json'
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[MansionCheckpointQA] {STAGE} {RUN}: {"FAIL" if error else "PASS"}\n{error or ""}')
    unreal.unregister_slate_post_tick_callback(callback)
    LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(_delta):
    try:
        world = ENV.get_game_world()
        if not world:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now < 1:
            return
        player = unreal.GameplayStatics.get_player_character(world,0)
        assert player and player.get_class().get_name() == 'EchoTraversalCharacter'
        movement = player.get_component_by_class(unreal.CharacterMovementComponent)
        if state['route'] is None:
            capsule = player.get_component_by_class(unreal.CapsuleComponent)
            assert capsule.get_scaled_capsule_radius() == 42 and capsule.get_scaled_capsule_half_height() == 90
            assert len(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Landscape)) == 1
            route = {'drain':drain, 'stair':stair, 'garden':garden}[STAGE](world, player)
            state.update(route=route,index=0,time=now)
            x,y,z = route[0]
            movement.stop_movement_immediately()
            assert player.set_actor_location(V(x,y,z+93),False,True)
            return
        if state['index'] == len(state['route']):
            finish()
            return
        x,y,z = state['route'][state['index']]
        position = player.get_actor_location()
        distance = math.hypot(x-position.x,y-position.y)
        base = position.z-90
        tolerance = 13 if STAGE == 'stair' else 8
        assert now-state['time'] < 6 and base > -460, +            f'Stuck or fell at {position} going to {(x,y,z)} after {result["reached"]}'
        if distance < 8 and abs(base-z) < tolerance and movement.is_moving_on_ground():
            movement.stop_movement_immediately()
            result['reached'].append([x,y,round(base,1)])
            state.update(index=state['index']+1,time=now)
        elif distance > .1:
            speed = min(1.,max(.19,distance/75))
            player.add_movement_input(V((x-position.x)/distance,(y-position.y)/distance,0),speed,True)
    except Exception:
        finish(traceback.format_exc())


LEVELS.editor_request_begin_play()
callback = unreal.register_slate_post_tick_callback(tick)
