"""Check keyboard crouch, camera easing and safe exit from a real crawlspace."""

import json
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
LABEL = re.search(r'-EchoGameCheck=(\w+)', unreal.SystemLibrary.get_command_line())[1]
BEFORE = LABEL == 'crouch_reference'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
STATE = {}
RUNS = []
RESTART = False


def finish(error=None):
    (ROOT / f'AI/test_runs/echo_game_{LABEL}.json').write_text(
        json.dumps(dict(passed=not error, runs=RUNS, error=error), indent=2) + '\n', encoding='utf8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(_dt):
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
        elapsed_world = unreal.GameplayStatics.get_time_seconds(world)
        if elapsed_world < 1:
            return
        pawn = unreal.GameplayStatics.get_player_character(world, 0)
        assert pawn and pawn.get_class().get_name() == 'EchoTraversalCharacter'
        capsule = pawn.get_component_by_class(unreal.CapsuleComponent)
        camera = pawn.get_component_by_class(unreal.CameraComponent)
        movement = pawn.get_component_by_class(unreal.CharacterMovementComponent)
        controller = unreal.GameplayStatics.get_player_controller(world, 0)
        loc = pawn.get_actor_location()
        half = capsule.get_scaled_capsule_half_height()
        eye = camera.get_world_location().z - (loc.z - half)

        def key(name, down):
            prefix = '+' if down else '-'
            unreal.SystemLibrary.execute_console_command(world, f'Input.{prefix}key {name}', controller)

        def phase(name):
            STATE.update(phase=name, at=elapsed_world)

        if not STATE:
            assert pawn.set_actor_location(unreal.Vector(900, 200, 93), False, True)
            controller.set_control_rotation(unreal.Rotator(yaw=90))
            phase('settle')
            return
        elapsed = elapsed_world - STATE['at']
        assert elapsed < 4.0, (STATE, loc, half, eye)
        current = STATE['phase']
        if current == 'settle' and elapsed > .2:
            assert half == 90 and abs(eye - 170) < .1
            STATE['eye_history'] = [eye]
            key('LeftControl', True)
            phase('lower')
        elif current == 'lower':
            STATE['eye_history'].append(eye)
            if elapsed > .65:
                assert half == 58 and abs(eye - 103) < .5 and movement.is_moving_on_ground()
                changes = [abs(a-b) for a,b in zip(STATE['eye_history'], STATE['eye_history'][1:])]
                STATE['largest_drop'] = round(max(changes), 2)
                if BEFORE:
                    assert STATE['largest_drop'] > 50, changes
                else:
                    assert STATE['largest_drop'] < 20 and sum(change > 1 for change in changes) > 5, changes
                key('LeftControl', False)
                phase('stand')
        elif current == 'stand' and elapsed > .65:
            assert half == 90 and abs(eye - 170) < .5
            assert pawn.set_actor_location(unreal.Vector(2520, 2235, -267), False, True)
            movement.stop_movement_immediately()
            key('LeftControl', True)
            phase('tunnel_enter')
        elif current == 'tunnel_enter' and elapsed > .60:
            assert half == 58
            key('W', True)
            phase('tunnel_move')
        elif current == 'tunnel_move' and loc.y >= 2342:
            key('LeftControl', False)
            phase('under_roof')
        elif current == 'under_roof':
            if loc.y <= 2395:
                assert half == 58 and camera.get_world_location().z < -237, (loc, half, eye)
                STATE['kept_low'] = True
            if loc.y > 2429 and half == 90:
                assert STATE['kept_low']
                key('W', False)
                RUNS.append(dict(run=len(RUNS)+1, standing_eye_cm=170, crouched_eye_cm=103,
                                 largest_lowering_step_cm=STATE['largest_drop'], kept_low_until_clear=True,
                                 stood_at_y_cm=round(loc.y, 1)))
                if len(RUNS) == 5:
                    finish()
                else:
                    RESTART = True
                    LEVEL.editor_request_end_play()
    except Exception:
        finish(traceback.format_exc())


TOKEN = unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
