"""Verify that game lighting comes on for an accepted click and clears immediately."""
import contextlib
import io
import json
from pathlib import Path
import re
import runpy
import sys
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
CMD = unreal.SystemLibrary.get_command_line()
STAGE = re.search(r'-EchoGameCheck=flash_(reference|build|compare|release)', CMD)[1]
ENABLED = STAGE != 'reference'
CAPTURE = '-EchoCaptureProof' in CMD
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
RESULT = ROOT / 'AI/test_runs' / f'echo_game_flash_{STAGE}.json'
STATE = {}
RUNS = []
RESTART = False


def write(error=None):
    RESULT.write_text(json.dumps(dict(passed=error is None, runs=RUNS, error=error), indent=2)+'\n', encoding='utf8')
    if error:
        unreal.log_error(error)


def finish(error=None):
    write(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def record(**values):
    global RESTART
    RUNS.append(dict(run=len(RUNS)+1, **values))
    previous = sys.argv
    try:
        sys.argv = ['mansion_live_checklist.py','--checks-passed',str(len(RUNS))]
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'), run_name='__main__')
    finally:
        sys.argv = previous
    if len(RUNS) == 5:
        finish()
    else:
        RESTART = True
        LEVEL.editor_request_end_play()


def event(world, pc, key, down):
    unreal.SystemLibrary.execute_console_command(world, f'Input.{"+" if down else "-"}key {key}', pc)


def press(world, pc, key):
    event(world,pc,key,True)
    STATE['release'] = key


def shot(world, pc, tag):
    if not CAPTURE or RUNS:
        return True
    if tag not in STATE:
        path = ROOT / 'AI/references/sidearm-wall-light' / f'{STAGE}_{tag}.png'
        path.unlink(missing_ok=True)
        unreal.SystemLibrary.execute_console_command(world, f'shot -nosuffix filename="{path.as_posix()}"', pc)
        STATE[tag] = path
    return STATE[tag].is_file()


def once(event_name, age, after):
    if event_name in STATE or age < after:
        return False
    STATE[event_name] = age
    return True


def find_wall(world, pawn, pc):
    camera = unreal.GameplayStatics.get_player_camera_manager(world,0)
    eye = camera.get_camera_location()
    choices = []
    for yaw in range(0,360,15):
        heading = unreal.Rotator(yaw=yaw)
        end = eye + unreal.MathLibrary.get_forward_vector(heading) * 300
        hit = unreal.SystemLibrary.line_trace_single(world, eye, end, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                     True, [pawn], unreal.DrawDebugTrace.NONE, True)
        if hit:
            blocked, _, _, distance, _, _, _, impact_normal, _, actor, *_ = hit.to_tuple()
            if blocked and not isinstance(actor,unreal.Pawn) and abs(impact_normal.z) < .3 and distance > 84:
                choices.append((distance,yaw))
    assert choices, 'No nearby wall at the front hall test point.'
    distance, yaw = min(choices)
    heading = unreal.Rotator(yaw=yaw)
    if distance > 175.0:
        start = pawn.get_actor_location()
        forward = unreal.MathLibrary.get_forward_vector(heading)
        intended = start + forward * (distance - 175.0)
        pawn.set_actor_location(intended, True, False)
        walked = pawn.get_actor_location() - start
        distance -= walked.x * forward.x + walked.y * forward.y
    assert 90 < distance < 225, distance
    pc.set_control_rotation(heading)
    STATE['wall'] = distance


def trace_flash(pawn):
    return next((light for light in pawn.get_components_by_class(unreal.PointLightComponent)
                 if light.get_name() == 'EchoShotLight'), None)


def play(world, pc, pawn, age):
    for key, after in (('M',.1),('A',.33),('One',.55),('Enter',.80)):
        if once(key,age,after):
            press(world,pc,key)
            return
    if age < 1.2:
        return
    op = pc.get_echo_operation()
    assert op.get_phase_code() == 1 and op.has_feature('flash') == ENABLED
    if once('place',age,1.2):
        assert pawn.set_actor_location(unreal.Vector(900,330,92),False,True)
        return
    if once('aim',age,1.48):
        find_wall(world,pawn,pc)
        return
    if age < 1.85:
        return
    kit = next(c for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'EquipmentView')
    light = trace_flash(pawn)
    if 'fired' not in STATE:
        assert not light or not light.is_visible()
        if shot(world,pc,'before'):
            STATE['fired'] = age
            press(world,pc,'LeftMouseButton')
        return
    delay = age - STATE['fired']
    is_lit = bool(light and light.is_visible())
    if kit.get_feedback_count() == 1 and 'sample' not in STATE:
        assert is_lit == ENABLED, (delay, light, ENABLED)
        STATE['sample'] = float(light.get_editor_property('intensity')) if is_lit else 0.0
        assert (STATE['sample'] > 0) == ENABLED
        shot(world,pc,'pulse')
    if delay > .05 and 'repeat' not in STATE:
        STATE['repeat'] = True
        press(world,pc,'LeftMouseButton')
        return
    if delay > .14:
        assert kit.get_feedback_count() == 1, 'The fast repeat was accepted during the cooldown.'
        assert not is_lit, 'The shot light did not clear.'
        assert 'sample' in STATE
        if not shot(world,pc,'pulse') or not shot(world,pc,'settled'):
            return
        record(wall_cm=round(STATE['wall'],1), accepted_clicks=1, prevented_repeat=True,
               first_frame_lumens=STATE['sample'], expired=True)


def tick(_delta):
    global RESTART
    try:
        world = EDITOR.get_game_world()
        if RESTART:
            if world is None:
                STATE.clear()
                RESTART = False
                LEVEL.editor_request_begin_play()
            return
        if world:
            now = unreal.GameplayStatics.get_time_seconds(world)
            if now < 1.0:
                return
            assert now < 16, dict(STATE)
            pc = unreal.GameplayStatics.get_player_controller(world,0)
            pawn = unreal.GameplayStatics.get_player_character(world,0)
            if pc and pawn:
                if key := STATE.pop('release',None):
                    event(world,pc,key,False)
                play(world,pc,pawn,now-1.0)
    except Exception:
        finish(traceback.format_exc())


try:
    if STAGE != 'release':
        asset = unreal.EditorAssetLibrary.load_asset('/Game/EchoProtocol/Game/DA_EchoOperation')
        features = [str(value) for value in asset.get_editor_property('features') if str(value) != 'flash']
        asset.set_editor_property('features', features + (['flash'] if ENABLED else []))
    TOKEN = unreal.register_slate_post_tick_callback(tick)
    LEVEL.editor_request_begin_play()
except Exception:
    write(traceback.format_exc())
    unreal.SystemLibrary.quit_editor()
