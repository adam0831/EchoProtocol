"""Measure the mansion player on the foyer floor in five new play sessions."""

import json
import math
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
COMMAND = unreal.SystemLibrary.get_command_line()
LABEL = re.search(r'-EchoWalkCheck=(\w+)', COMMAND)[1]
TARGET = 500 if LABEL == 'baseline' else 270
SMOOTH_BRAKE = LABEL in ('brake', 'brake_compare', 'sprint_refs', 'sprint_compare', 'stamina_baseline')
START = unreal.Vector(900, 200, 93)
RUNS = []
STATE = {}
RESTART = False


def finish(error=None):
    path = ROOT / f'AI/test_runs/echo_walk_{LABEL}.json'
    path.write_text(json.dumps(dict(passed=not error, target_cm_s=TARGET, runs=RUNS, error=error), indent=2) + '\n', encoding='utf-8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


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
        if not world:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now < 1.0:
            return
        pawn = unreal.GameplayStatics.get_player_character(world, 0)
        assert pawn and pawn.get_class().get_name() == 'EchoTraversalCharacter'
        controller = unreal.GameplayStatics.get_player_controller(world, 0)
        movement = pawn.get_component_by_class(unreal.CharacterMovementComponent)
        def key(name, pressed):
            unreal.SystemLibrary.execute_console_command(world, f"Input.{ '+' if pressed else '-'}key {name}", controller)

        if not STATE:
            assert pawn.set_actor_location(START, False, True)
            movement.stop_movement_immediately()
            controller.set_control_rotation(unreal.Rotator(yaw=90))
            STATE.update(phase='settle', at=now, values={}, curve=[])
            return
        phase = STATE['phase']
        elapsed = now - STATE['at']
        velocity = pawn.get_velocity()
        speed = math.hypot(velocity.x, velocity.y)
        if phase == 'settle':
            if elapsed >= .20:
                assert movement.is_moving_on_ground() and speed < 1
                STATE.update(phase='walk', at=now, origin=pawn.get_actor_location().y)
                key('W', True)
            return
        assert movement.is_moving_on_ground(), (phase, pawn.get_actor_location())
        assert abs(pawn.get_actor_location().x - START.x) < 2, phase
        if phase == 'walk':
            curve = STATE['curve']
            curve.append((round(elapsed, 4), round(speed, 2)))
            if elapsed < .62:
                return
            reach = next(t for t, s in curve if s >= .9 * TARGET)
            onset = next(t for t, s in curve if s > 1)
            early = next(s for t, s in curve if t >= .095)
            assert onset <= .051 and .12 < reach < .55, (onset, reach, curve)
            assert abs(speed - TARGET) < 3 and abs(velocity.x) < 1, (speed, velocity)
            assert all(b[1] + .10 >= a[1] for a, b in zip(curve, curve[1:])), curve
            assert 25 < early < .63 * TARGET, (early, curve)
            if LABEL != 'baseline':
                assert .27 < reach < .45 and early <= .37 * TARGET, (reach, early)
            STATE['values'].update(walk_cm_s=round(speed, 2), reaches_90_s=reach, first_motion_s=onset,
                                   speed_at_point_one_cm_s=early, distance_cm=round(pawn.get_actor_location().y-STATE['origin'],2), curve=curve)
            key('W', False)
            STATE.update(phase='stop', at=now, origin=pawn.get_actor_location().y, stop_curve=[speed])
        elif phase == 'stop':
            stop_curve = STATE['stop_curve']
            stop_curve.append(speed)
            assert speed <= stop_curve[-2] + .1, stop_curve
            if speed > 1:
                assert elapsed < .8, (phase, elapsed, speed)
                return
            distance = pawn.get_actor_location().y - STATE['origin']
            if SMOOTH_BRAKE:
                assert .20 < elapsed < .32 and 22 < distance < 44, (elapsed, distance, stop_curve)
                assert velocity.y >= -.1
            STATE['values'].update(stop_s=round(elapsed,4), stop_cm=round(distance,2),
                                   stop_curve=[round(s, 2) for s in stop_curve])
            movement.stop_movement_immediately()
            assert pawn.set_actor_location(START, False, True)
            key('LeftShift', True)
            key('W', True)
            STATE.update(phase='sprint', at=now)
        elif phase == 'sprint':
            if elapsed < .47:
                return
            assert abs(speed - 750) < 3, (phase, speed)
            STATE['values']['sprint_cm_s'] = round(speed, 2)
            key('LeftShift', False)
            STATE.update(phase='sprint_release', at=now)
        elif phase == 'sprint_release':
            if elapsed < .39:
                return
            assert abs(speed - TARGET) < 3, (phase, speed)
            STATE['values']['release_cm_s'] = round(speed, 2)
            movement.stop_movement_immediately()
            assert pawn.set_actor_location(START, False, True)
            key('LeftControl', True)
            STATE.update(phase='crouch', at=now)
        elif phase == 'crouch':
            if elapsed < .43:
                return
            assert abs(speed - 235) < 3, (phase, speed)
            key('W', False)
            key('LeftControl', False)
            STATE['values']['crouch_cm_s'] = round(speed, 2)
            RUNS.append(dict(run=len(RUNS) + 1, **STATE['values']))
            if len(RUNS) == 5:
                finish()
            else:
                RESTART = True
                LEVEL.editor_request_end_play()
    except Exception:
        finish(traceback.format_exc())


TOKEN = unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
