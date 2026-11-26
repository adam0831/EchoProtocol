"""Measure a hit, a miss and an occluded target in the live Attack implementation."""
import json
from pathlib import Path
import re
import runpy
import sys
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
STAGE = re.search(r'-EchoGameCheck=accuracy_(reference|build|compare|release)', unreal.SystemLibrary.get_command_line())[1]
ENABLED = STAGE != 'reference'
ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
RUNS = []
STATE = {}
RESTART = False


def event(world, pc, key, down):
    unreal.SystemLibrary.execute_console_command(world, f'Input.{"+" if down else "-"}key {key}', pc)


def press(world, pc, key):
    event(world, pc, key, True)
    STATE['release'] = key


def once(key, elapsed, at):
    if key in STATE or elapsed < at:
        return False
    STATE[key] = True
    return True


def finish(error=None):
    path = ROOT / f'AI/test_runs/echo_game_accuracy_{STAGE}.json'
    path.write_text(json.dumps(dict(passed=not error, runs=RUNS, error=error), indent=2), encoding='utf-8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(handle)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def record(operation, kit):
    global RESTART
    assert kit.get_feedback_count() == 3
    assert operation.get_shots_recorded() == (3 if ENABLED else 0)
    assert operation.get_hits_recorded() == (1 if ENABLED else 0)
    assert operation.get_last_shot_count() == (3 if ENABLED else 0)
    ratio = operation.get_last_accuracy()
    assert abs(ratio - (1/3 if ENABLED else 0.0)) < .001, ratio
    RUNS.append(dict(run=len(RUNS)+1, clicks=kit.get_feedback_count(), visible_hit=ENABLED,
                     wall_blocked=True, shots=operation.get_last_shot_count(), accuracy=round(ratio, 4)))
    if STAGE != 'release':
        saved = sys.argv
        try:
            sys.argv = ['mansion_live_checklist.py', '--checks-passed', str(len(RUNS))]
            runpy.run_path(str(ROOT / 'AI/scripts/mansion_live_checklist.py'), run_name='__main__')
        finally:
            sys.argv = saved
    if len(RUNS) == 5:
        finish()
    else:
        RESTART = True
        LEVEL.editor_request_end_play()


def inspect(world, player, pc, elapsed):
    if release := STATE.pop('release', None):
        event(world, pc, release, False)
    for offset, key in ((.14, 'M'), (.38, 'A'), (.62, 'One'), (.86, 'Enter')):
        if once(key, elapsed, offset):
            press(world, pc, key)
    if elapsed < 1.40:
        return
    operation = pc.get_echo_operation()
    assert operation.get_phase_code() == 1 and operation.has_feature('accuracy') == ENABLED
    if once('place', elapsed, 1.40):
        assert player.set_actor_location(unreal.Vector(900, 330, 92), False, True)
        guard = next(actor for actor in unreal.GameplayStatics.get_all_actors_with_tag(world, 'EchoEstateGuard')
                     if str(actor.get_guard_route()) == 'Hall')
        guard.get_controller().stop_movement()
        guard.get_component_by_class(unreal.CharacterMovementComponent).disable_movement()
        STATE['guard'] = guard
    guard = STATE['guard']
    camera = unreal.GameplayStatics.get_player_camera_manager(world, 0)
    if once('visible_aim', elapsed, 1.65):
        assert guard.set_actor_location(unreal.Vector(1030, 575, 88), False, True)
        aim = unreal.MathLibrary.find_look_at_rotation(camera.get_camera_location(), guard.get_actor_location())
        pc.set_control_rotation(aim)
    if once('visible_press', elapsed, 1.85):
        press(world, pc, 'LeftMouseButton')
    if once('miss_aim', elapsed, 2.23):
        assert operation.get_hits_recorded() == (1 if ENABLED else 0), operation.get_hits_recorded()
        pc.set_control_rotation(unreal.Rotator(pitch=70, yaw=66))
    if once('miss_press', elapsed, 2.45):
        press(world, pc, 'LeftMouseButton')
    if once('blocked_aim', elapsed, 2.80):
        assert operation.get_hits_recorded() == (1 if ENABLED else 0)
        assert guard.set_actor_location(unreal.Vector(480, 690, 88), False, True)
        origin = camera.get_camera_location()
        target = guard.get_actor_location()
        wall = unreal.SystemLibrary.line_trace_single(world, origin, target, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                       True, [player, guard], unreal.DrawDebugTrace.NONE, True)
        assert wall, 'The wall-check fixture has no blocking geometry.'
        pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(origin, target))
    if once('blocked_press', elapsed, 3.0):
        press(world, pc, 'LeftMouseButton')
    if elapsed >= 6.6:
        assert operation.get_samples() == 1, operation.get_samples()
        kit = next(c for c in player.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'EquipmentView')
        record(operation, kit)


def tick(_dt):
    global RESTART
    try:
        world = ED.get_game_world()
        if RESTART:
            if not world:
                RESTART = False
                STATE.clear()
                LEVEL.editor_request_begin_play()
            return
        if not world:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now < 1:
            return
        pawn = unreal.GameplayStatics.get_player_character(world, 0)
        assert pawn
        STATE.setdefault('started', now)
        inspect(world, pawn, unreal.GameplayStatics.get_player_controller(world, 0), now - STATE['started'])
    except Exception:
        finish(traceback.format_exc())


handle = unreal.register_slate_post_tick_callback(tick)
try:
    if STAGE != 'release':
        asset = unreal.EditorAssetLibrary.load_asset('/Game/EchoProtocol/Game/DA_EchoOperation')
        features = [str(label) for label in asset.get_editor_property('features') if str(label) != 'accuracy']
        if ENABLED:
            features.append('accuracy')
        asset.set_editor_property('features', features)
    LEVEL.editor_request_begin_play()
except Exception:
    finish(traceback.format_exc())
