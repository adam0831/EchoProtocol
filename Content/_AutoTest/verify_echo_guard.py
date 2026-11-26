"""Exercise actual Windows guard routes in five independent play sessions."""

import contextlib
import io
import json
import math
import re
import runpy
import sys
import traceback
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
CMD = unreal.SystemLibrary.get_command_line()
LABEL = re.search(r'-EchoGameCheck=(guard_\w+)', CMD)[1]
_, TOPIC, PHASE = LABEL.split('_')
OLD = PHASE == 'reference'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
STATE = {}
RUNS = []
RESTART = False
CAPTURE = '-EchoCaptureProof' in CMD
ROUTE_TEST = '-EchoGuardRouteTest' in CMD
V = unreal.Vector


def receipt(error=None):
    path = ROOT / 'AI/test_runs' / f'echo_game_{LABEL}.json'
    path.write_text(json.dumps(dict(passed=error is None, runs=RUNS, error=error), indent=2)+'\n', encoding='utf8')
    if error:
        unreal.log_error(error)


def finish(error=None):
    receipt(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def record(**facts):
    global RESTART
    RUNS.append(dict(run=len(RUNS)+1, **facts))
    if PHASE in ('reference','build','compare'):
        saved = sys.argv
        try:
            sys.argv = ['mansion_live_checklist.py','--checks-passed',str(len(RUNS))]
            with contextlib.redirect_stdout(io.StringIO()):
                runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'),run_name='__main__')
        finally:
            sys.argv = saved
    if len(RUNS) == 5:
        finish()
    else:
        RESTART = True
        LEVEL.editor_request_end_play()


def press(world, pc, key, down=True):
    unreal.SystemLibrary.execute_console_command(world, f'Input.{"+" if down else "-"}key {key}', pc)


def tap(world, pc, key):
    press(world, pc, key)
    STATE.setdefault('release', set()).add(key)


def step(t, after):
    if t >= after and after not in STATE:
        STATE[after] = True
        return True
    return False


def deploy(world, pc, t):
    for when,key in ((.12,'M'),(.36,'A'),(.60,'One'),(.86,'Enter')):
        if step(t, when):
            tap(world, pc, key)
    return t > 1.22 and pc.get_echo_operation().get_phase_code() == 1


def get_guards(world):
    return unreal.GameplayStatics.get_all_actors_with_tag(world,'EchoEstateGuard')


def nav_feasibility(world, pawn):
    rooms = {
        'hall': [(900,690,1),(900,250,1),(1140,710,1)],
        'gallery': [(710,1150,1),(1380,1150,1),(1940,1150,1)],
        'study': [(365,405,1),(365,220,1)],
        'basement': [(3325,1670,-359),(3340,1750,-359),(3350,1980,-359)],
        'first': [(2730,1150,381),(2970,1150,381),(3290,1150,381)],
    }
    origin = lambda xyz: V(*xyz)
    nav = unreal.NavigationSystemV1.get_navigation_system(world)
    data = next(iter(unreal.GameplayStatics.get_all_actors_of_class(world,unreal.RecastNavMesh)),None)
    checks = {}
    for label, pts in rooms.items():
        facts = []
        for a,b in zip(pts,pts[1:]):
            path = nav.find_path_to_location_synchronously(world,origin(a),origin(b),data) if nav and data else None
            facts.append(bool(path and path.is_valid() and not path.is_partial()))
        checks[label] = facts
    return checks


def shot(world, pc, suffix):
    if not CAPTURE or RUNS:
        return True
    if suffix not in STATE:
        path = ROOT/'AI/references'/f'guard-{TOPIC}'/f'{PHASE}_{suffix}.png'
        path.unlink(missing_ok=True)
        unreal.SystemLibrary.execute_console_command(world, f'shot -nosuffix filename="{path.as_posix()}"', pc)
        STATE[suffix] = path
        return False
    return STATE[suffix].is_file()


def position_patrol_camera(pc,pawn):
    if 'camera' in STATE:
        return
    pawn.set_actor_location(V(1900,1020,92),False,True)
    pc.set_control_rotation(unreal.Rotator(yaw=170,pitch=-3))
    STATE['camera'] = True


def baseline(world, pc, pawn, elapsed):
    if elapsed < 1.45:
        return
    assert not get_guards(world), 'Unexpected actual patrol in baseline'
    if 'navigation' not in STATE:
        STATE['navigation'] = nav_feasibility(world,pawn)
    if CAPTURE:
        position_patrol_camera(pc,pawn)
    if shot(world,pc,'player'):
        record(guards=0, hall_navigation=all(STATE['navigation']['hall']), nav=STATE['navigation'])


def patrol(world,pc,pawn,elapsed):
    guards = get_guards(world)
    if not guards:
        assert elapsed < 2.5, ('Guard spawn failed', nav_feasibility(world,pawn))
        return
    assert len(guards) == 1
    guard = guards[0]
    assert guard.get_controller(), 'Guard has no controller'
    point = guard.get_actor_location()
    if CAPTURE:
        position_patrol_camera(pc,pawn)
    if 'movement' not in STATE:
        STATE.update(movement=0.0, last=point, min_x=point.x, max_x=point.x, animation=False)
    STATE['movement'] += math.hypot(point.x-STATE['last'].x,point.y-STATE['last'].y)
    STATE.update(last=point, min_x=min(point.x,STATE['min_x']), max_x=max(point.x,STATE['max_x']))
    assert abs(point.z-90)<15, ('Guard left the gallery floor', point)
    if PHASE not in ('navigation','reference'):
        skin=guard.get_component_by_class(unreal.SkeletalMeshComponent)
        assert skin and skin.get_skeletal_mesh_asset() and skin.is_visible(), 'Approved guard mesh is missing'
        assert skin.get_bone_index('foot_L')>=0, 'The imported mesh is missing its left foot joint'
        velocity=guard.get_velocity()
        if skin.get_position()>.15 and velocity.length()>40:
            STATE['animation']=True
            facing=skin.get_right_vector()
            STATE['facing_dot']=(facing.x*velocity.x+facing.y*velocity.y+facing.z*velocity.z)/velocity.length()
    if CAPTURE and 1460 < point.x < 1610:
        shot(world,pc,'player')
    if guard.get_patrol_stops() >= 3 and STATE['movement'] > 1500:
        if PHASE != 'navigation':
            assert STATE['animation'], 'The walk clip did not advance while the guard moved'
            assert STATE['facing_dot']>.90, ('Guard body points across the direction of travel', STATE['facing_dot'])
        if CAPTURE and not RUNS and not (STATE.get('player') and STATE['player'].is_file()):
            return
        record(guards=1, reached_waypoints=guard.get_patrol_stops(), walked_cm=round(STATE['movement'],1),
               range_x_cm=[round(STATE['min_x'],1),round(STATE['max_x'],1)],
               mesh_and_advancing_animation=STATE['animation'], facing_dot=STATE.get('facing_dot'))


def guards_ready(world, elapsed, count):
    guards = get_guards(world)
    if len(guards) != count:
        assert elapsed < 2.5, (count,len(guards))
        return None
    return {str(guard.get_guard_route()):guard for guard in guards}


def post(world,pc,pawn,elapsed):
    guards = guards_ready(world,elapsed,1 if OLD else 2)
    if not guards:
        return
    stationary = guards.get('Hall')
    patrol_guard = guards['Gallery']
    if CAPTURE and 'camera' not in STATE:
        pawn.set_actor_location(V(900,330,92),False,True)
        pc.set_control_rotation(unreal.Rotator(yaw=90,pitch=-1))
        STATE['camera'] = True
    if stationary:
        where = stationary.get_actor_location()
        STATE.setdefault('post_xyz', where)
        STATE['post_drift'] = max(STATE.get('post_drift',0),(where-STATE['post_xyz']).length())
        assert stationary.get_guard_mode() == 0 and STATE['post_drift'] < 4.0, (where,STATE['post_drift'])
        assert stationary.get_component_by_class(unreal.SkeletalMeshComponent).get_skeletal_mesh_asset()
    if elapsed > 7 and patrol_guard.get_patrol_stops() >= 1 and shot(world,pc,'player'):
        record(guards=len(guards), stationary_post=stationary is not None, drift_cm=round(STATE.get('post_drift',0),2),
               patrol_waypoints=patrol_guard.get_patrol_stops())


def set_pose(pc,pawn,point,heading):
    assert pawn.set_actor_location(point,False,True), point
    pawn.get_movement_component().stop_movement_immediately()
    pc.set_control_rotation(heading)


def turn_to(guard,target):
    heading=unreal.MathLibrary.find_look_at_rotation(guard.get_actor_location(),target)
    heading.pitch=0
    guard.set_actor_rotation(heading,False)
    guard.get_controller().set_control_rotation(heading)


def sight(world,pc,pawn,elapsed):
    guards = guards_ready(world,elapsed,2)
    if not guards:
        return
    guard = guards['Hall']
    hidden=V(365,410,92)
    visible=V(900,400,92)
    if step(elapsed,1.3):
        set_pose(pc,pawn,hidden,unreal.Rotator())
        turn_to(guard,hidden)
    if step(elapsed,2.15):
        start=guard.get_actor_location()+V(0,0,64)
        end=pawn.get_actor_location()+V(0,0,65)
        occluded=unreal.SystemLibrary.line_trace_single(world,start,end,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                   False,[guard,pawn],unreal.DrawDebugTrace.NONE,True)
        assert occluded, 'The test requires a real solid wall between study and foyer'
        assert not guard.sees_player(), 'Guard saw the player through the study wall'
        set_pose(pc,pawn,visible,unreal.Rotator(yaw=90,pitch=-1))
        turn_to(guard,visible)
    if elapsed>=3.75 and shot(world,pc,'player'):
        obstruction=unreal.SystemLibrary.line_trace_single(world,guard.get_actor_location()+V(0,0,64),
                   pawn.get_actor_location(),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                   False,[guard,pawn],unreal.DrawDebugTrace.NONE,True)
        assert not obstruction, ('The visible test spot is behind geometry', obstruction)
        assert guard.sees_player() != OLD and guard.has_seen_player() != OLD, (guard.get_guard_mode(),guard.get_last_signal())
        assert guard.get_guard_mode() == (0 if OLD else 2)
        record(solid_wall_blocks_sight=True, direct_sight=guard.sees_player(), post_mode=guard.get_guard_mode())


def hearing(world,pc,pawn,elapsed):
    guards=guards_ready(world,elapsed,2)
    if not guards:
        return
    guard=guards['Hall']
    if step(elapsed,1.34):
        set_pose(pc,pawn,V(367,415,92),unreal.Rotator(yaw=-90))
    if step(elapsed,1.65):
        STATE['walk_started']=pawn.get_actor_location()
        assert not guard.sees_player()
        press(world,pc,'W')
        press(world,pc,'LeftShift')
    if step(elapsed,2.31):
        press(world,pc,'W',False)
        press(world,pc,'LeftShift',False)
    if elapsed>=2.65:
        walk_cm=(pawn.get_actor_location()-STATE['walk_started']).length()
        assert walk_cm>40, walk_cm
        assert not guard.sees_player(), 'The study wall should occlude the test player'
        heard=guard.get_heard_steps()
        tag=str(guard.get_last_heard_step())
        assert (heard>0)!=OLD and (tag=='Echo.Step.Wood')!=OLD,(heard,tag,walk_cm)
        record(wood_step_detected=heard>0, last_noise=tag, saw_player=False, actual_walk_cm=round(walk_cm,1))


def curious(world,pc,pawn,elapsed):
    guards=guards_ready(world,elapsed,2)
    if not guards:
        return
    guard=guards['Hall']
    if step(elapsed,1.34):
        set_pose(pc,pawn,V(900,270,92),unreal.Rotator(yaw=90))
        turn_to(guard,V(1300,650,92))
        STATE['post_start']=guard.get_actor_location()
    if step(elapsed,1.57):
        press(world,pc,'W')
        press(world,pc,'LeftShift')
    if guard.get_guard_mode()==3:
        STATE['responded']=True
    if ('responded' in STATE or elapsed >= 2.23) and 'hidden_again' not in STATE:
        press(world,pc,'W',False)
        press(world,pc,'LeftShift',False)
        set_pose(pc,pawn,V(3310,1690,-266),unreal.Rotator())
        STATE['hidden_again']=True
    if guard.get_heard_steps()>0 and 'signal' not in STATE:
        STATE['signal']=guard.get_last_signal()
    if 'signal' in STATE:
        offset=guard.get_actor_location()-STATE['signal']
        STATE['nearest']=min(STATE.get('nearest',10000),math.hypot(offset.x,offset.y))
    if elapsed>17:
        assert guard.get_heard_steps()>0 and bool(STATE.get('responded'))!=OLD, (STATE,guard.get_heard_steps())
        assert guard.get_guard_mode()==0 and not guard.sees_player()
        assert OLD or STATE['nearest']<75, STATE['nearest']
        back=guard.get_actor_location()-STATE['post_start']
        assert math.hypot(back.x,back.y)<32, ('Guard failed to return to its original post',back)
        record(heard=guard.get_heard_steps(), investigated=bool(STATE.get('responded')),
               nearest_to_noise_cm=round(STATE['nearest'],1), returned_to_post_mode=True)


def search(world,pc,pawn,elapsed):
    guards=guards_ready(world,elapsed,2)
    if not guards:
        return
    guard=guards['Hall']
    if step(elapsed,1.34):
        target=V(900,405,92)
        STATE['post_start']=guard.get_actor_location()
        set_pose(pc,pawn,target,unreal.Rotator(yaw=90))
        turn_to(guard,target)
    if step(elapsed,2.25):
        assert guard.sees_player()
        set_pose(pc,pawn,V(3310,1690,-266),unreal.Rotator())
    if elapsed>2.25 and guard.get_guard_mode()==4:
        STATE['searching']=True
    if elapsed>12:
        checked=guard.get_search_stops()
        assert bool(STATE.get('searching'))!=OLD and (checked>=2)!=OLD,(guard.get_guard_mode(),checked,guard.get_last_signal())
        assert not guard.sees_player() and guard.get_guard_mode()==0
        back=guard.get_actor_location()-STATE['post_start']
        assert math.hypot(back.x,back.y)<32, ('Guard failed to return to its original post',back)
        record(search_started=bool(STATE.get('searching')), checked_points=checked, safely_resumed=True)


def fight(world, pc, pawn, elapsed):
    guards = guards_ready(world,elapsed,2)
    if not guards:
        return
    guard = guards['Hall']
    operation = pc.get_echo_operation()
    visible = V(900,400,92)
    if step(elapsed,1.45):
        STATE['health_before'] = operation.get_health()
        set_pose(pc,pawn,visible,unreal.Rotator(yaw=90))
        turn_to(guard,visible)
    if step(elapsed,1.82):
        camera = unreal.GameplayStatics.get_player_camera_manager(world,0)
        pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_camera_location(),
            guard.get_actor_location()+V(0,0,38)))
    if elapsed < 3.80:
        return
    if 'moved_behind_wall' not in STATE:
        assert guard.sees_player() and guard.has_seen_player()
        if OLD:
            assert operation.get_health() == STATE['health_before']
        else:
            assert guard.has_raised_prop() and guard.get_response_count() >= 1
            assert operation.get_health() < STATE['health_before']
            view = next(c for c in guard.get_components_by_class(unreal.SkeletalMeshComponent)
                        if c.get_name() == 'GuardHeldView')
            assert view.is_visible() and view.get_skeletal_mesh_asset().get_name() == 'SK_EstateGuardHeldProp'
        if not shot(world,pc,'player'):
            return
        if OLD:
            record(guard_visible=True, spotted=True, guard_mode=guard.get_guard_mode(),
                   health_before=STATE['health_before'], health_after=operation.get_health())
            return
        STATE['health_exposed'] = operation.get_health()
        STATE['responses_exposed'] = guard.get_response_count()
        STATE['moved_behind_wall'] = elapsed
        origin = guard.get_actor_location() + V(0,0,63)
        hidden = next((point for point in (V(365,220,92),V(365,410,92),V(365,130,92))
                       if unreal.SystemLibrary.line_trace_single(
                           world,origin,point,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                           True,[guard,pawn],unreal.DrawDebugTrace.NONE,True)),None)
        assert hidden, 'No solid blocker at the chosen study positions.'
        # Hold the test guard at its observation point so the fixture measures
        # the wall for the full response interval, including during search.
        guard.get_movement_component().disable_movement()
        set_pose(pc,pawn,hidden,unreal.Rotator(yaw=0))
        return
    if elapsed >= STATE['moved_behind_wall'] + 2.5:
        assert operation.get_health() == STATE['health_exposed']
        assert guard.get_response_count() == STATE['responses_exposed']
        assert not guard.has_raised_prop(), 'The guard kept the raised pose after losing sight.'
        record(guard_visible=True, spotted=True, guard_mode=guard.get_guard_mode(),
               health_before=STATE['health_before'], health_after=operation.get_health(),
               guard_responses=STATE['responses_exposed'], wall_blocked=True, prop_lowered=True)


def defeat(world, pc, pawn, elapsed):
    guards = guards_ready(world,elapsed,2)
    if not guards:
        return
    guard = guards['Hall']
    visible = V(1030,575,88)
    occluded = V(480,690,88)
    camera = unreal.GameplayStatics.get_player_camera_manager(world,0)
    if step(elapsed,1.42):
        set_pose(pc,pawn,V(900,330,92),unreal.Rotator(yaw=66,pitch=70))
        guard.get_controller().stop_movement()
        guard.get_movement_component().disable_movement()
        assert guard.set_actor_location(visible,False,True)
    if step(elapsed,1.73):
        tap(world,pc,'LeftMouseButton')
    if step(elapsed,2.13):
        assert guard.get_accepted_hits() == 0
        assert guard.set_actor_location(occluded,False,True)
        eye = camera.get_camera_location()
        wall = unreal.SystemLibrary.line_trace_single(world,eye,occluded,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                      True,[guard,pawn],unreal.DrawDebugTrace.NONE,True)
        assert wall, 'The test requires geometry in front of the guard.'
        pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(eye,occluded))
    if step(elapsed,2.32):
        tap(world,pc,'LeftMouseButton')
    if step(elapsed,2.70):
        assert guard.get_accepted_hits() == 0
        assert guard.set_actor_location(visible,False,True)
    for when in (2.95,3.33,3.71):
        if step(elapsed,when):
            pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_camera_location(),visible))
    for when in (3.06,3.44,3.82):
        if step(elapsed,when):
            tap(world,pc,'LeftMouseButton')
    if elapsed < 5.50:
        return
    assert guard.get_accepted_hits() == (0 if OLD else 3), guard.get_accepted_hits()
    assert guard.is_defeated() != OLD
    body = next(c for c in guard.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() != 'GuardHeldView')
    chest = body.get_socket_location('chest')
    if not OLD:
        assert not guard.get_controller() and not guard.has_raised_prop()
        assert -3.0 < chest.z < 92.0, chest
        assert 0.0 <= guard.get_fallen_contact_gap() <= 1.0, guard.get_fallen_contact_gap()
        capsule = guard.get_component_by_class(unreal.CapsuleComponent)
        assert capsule.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION
        if 'down_responses' not in STATE:
            STATE['down_responses'] = guard.get_response_count()
        assert guard.get_response_count() == STATE['down_responses']
    if step(elapsed,5.51):
        pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_camera_location(),chest))
    if elapsed <= 6.2 or not shot(world,pc,'player'):
        return
    walked = 0.0
    if not OLD:
        if 'crossing' not in STATE:
            STATE['crossing'] = elapsed
            STATE['walk_origin'] = pawn.get_actor_location()
            press(world,pc,'W')
            return
        if elapsed < STATE['crossing'] + 1.8:
            return
        press(world,pc,'W',False)
        start = STATE['walk_origin']
        step_taken = pawn.get_actor_location()-start
        toward = visible-start
        walked = (step_taken.x*toward.x + step_taken.y*toward.y) / math.hypot(toward.x,toward.y)
        assert walked > math.hypot(toward.x,toward.y), (walked,step_taken,toward)
    if elapsed > 6.2:
        record(miss_rejected=True,wall_rejected=True,accepted_hits=guard.get_accepted_hits(),
               defeated=guard.is_defeated(),chest_height=round(chest.z,1),capsule_disabled=not OLD,
               walked_past_cm=round(walked,1),contact_gap_cm=round(guard.get_fallen_contact_gap(),1))


def test(world,pc,pawn,elapsed):
    if not deploy(world,pc,elapsed):
        return
    case = {'patrol':baseline if OLD else patrol,'post':post,'sight':sight,
            'hearing':hearing,'curious':curious,'search':search,'fight':fight,'defeat':defeat}[TOPIC]
    case(world,pc,pawn,elapsed)


def tick(_dt):
    global RESTART
    try:
        world=EDITOR.get_game_world()
        if RESTART:
            if world is None:
                STATE.clear()
                RESTART=False
                LEVEL.editor_request_begin_play()
            return
        if world is None:
            return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1:
            return
        pawn=unreal.GameplayStatics.get_player_character(world,0)
        pc=unreal.GameplayStatics.get_player_controller(world,0)
        assert pawn and pawn.get_class().get_name()=='EchoTraversalCharacter'
        if not STATE:
            STATE['start']=now
        for key in STATE.pop('release',()):
            press(world,pc,key,False)
        elapsed=now-STATE['start']
        assert elapsed<24,(str(STATE)[:1200], [(guard.get_actor_location(),guard.get_patrol_stops())
                                             for guard in get_guards(world)])
        test(world,pc,pawn,elapsed)
    except Exception:
        finish(traceback.format_exc())


TOKEN=unreal.register_slate_post_tick_callback(tick)
try:
    if ROUTE_TEST:
        runpy.run_path(str(ROOT/'Content/_AutoTest/set_echo_guard.py'))['setup'](
            TOPIC, OLD, PHASE!='navigation' and (TOPIC!='patrol' or not OLD))
    if TOPIC in ('fight','defeat') and PHASE != 'release':
        data = unreal.EditorAssetLibrary.load_asset('/Game/EchoProtocol/Game/DA_EchoGuardSettings')
        flags = [str(flag) for flag in data.get_editor_property('features') if str(flag) != TOPIC]
        data.set_editor_property('features', flags if OLD else flags + [TOPIC])
    LEVEL.editor_request_begin_play()
except Exception:
    finish(traceback.format_exc())
