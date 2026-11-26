"""Exercise the left and right lean keys on open floor and at a fitted wall."""

import json
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
LABEL = re.search(r'-EchoGameCheck=(\w+)', unreal.SystemLibrary.get_command_line())[1]
LEFT = LABEL.startswith('lean_left')
BEFORE = LABEL.endswith('_reference')
KEY = 'Q' if LEFT else 'E'
SIGN = -1 if LEFT else 1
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
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now < 1:
            return
        pawn = unreal.GameplayStatics.get_player_character(world, 0)
        assert pawn and pawn.get_class().get_name() == 'EchoTraversalCharacter'
        camera = pawn.get_component_by_class(unreal.CameraComponent)
        controller = unreal.GameplayStatics.get_player_controller(world, 0)
        manager = unreal.GameplayStatics.get_player_camera_manager(world, 0)
        loc = pawn.get_actor_location()
        eye = camera.get_world_location()
        roll = manager.get_camera_rotation().roll

        def key(down):
            prefix = '+' if down else '-'
            unreal.SystemLibrary.execute_console_command(world, f'Input.{prefix}key {KEY}', controller)

        def phase(name):
            STATE.update(phase=name, at=now)

        if not STATE:
            assert pawn.set_actor_location(unreal.Vector(900, 200, 93), False, True)
            controller.set_control_rotation(unreal.Rotator(yaw=0))
            phase('settle')
            return
        elapsed = now - STATE['at']
        current = STATE['phase']
        assert elapsed < 3, (current, elapsed)
        if current == 'settle' and elapsed > .25:
            assert abs(eye.y - loc.y) < .05 and abs(roll) < .05
            key(True)
            phase('open')
        elif current == 'open' and elapsed > .67:
            assert abs(loc.y - 200) < .2 and abs(loc.x - 900) < .2
            amount = SIGN * (eye.y - loc.y)
            if BEFORE:
                assert abs(amount) < .1 and abs(roll) < .1
            else:
                assert 47 < amount < 49 and 7.8 < SIGN * roll < 8.1, (amount, roll, eye, loc)
            self_yaw = manager.get_camera_rotation().yaw
            assert abs(self_yaw) < .1, self_yaw
            STATE['open_shift'] = round(amount, 2)
            STATE['roll'] = round(roll, 2)
            key(False)
            phase('release')
        elif current == 'release' and elapsed > .67:
            assert abs(eye.y - loc.y) < .06 and abs(roll) < .06
            if BEFORE:
                RUNS.append(dict(run=len(RUNS)+1, open_shift_cm=0., open_roll_deg=0.))
                if len(RUNS) == 5:
                    finish()
                else:
                    RESTART = True
                    LEVEL.editor_request_end_play()
                return
            hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(1225,130,173),
                unreal.Vector(1225,-50,173), unreal.TraceTypeQuery.TRACE_TYPE_QUERY2,
                False, [pawn], unreal.DrawDebugTrace.NONE, True)
            assert hit, 'The foyer south wall was not found.'
            face = hit.to_tuple()[5].y
            STATE['wall_y'] = face
            assert pawn.set_actor_location(unreal.Vector(1225, face+45, 93), False, True)
            controller.set_control_rotation(unreal.Rotator(yaw=0 if LEFT else 180))
            phase('settle_wall')
        elif current == 'settle_wall' and elapsed > .25:
            key(True)
            phase('at_wall')
        elif current == 'at_wall' and elapsed > .67:
            assert abs(loc.y - (STATE['wall_y']+45)) < 2, loc
            margin = eye.y - STATE['wall_y']
            amount = loc.y - eye.y
            assert 3.7 <= margin < 8 and 35 < amount < 46, (margin, amount, eye, loc)
            assert 5.8 < SIGN * roll < 8.0, roll
            key(False)
            RUNS.append(dict(run=len(RUNS)+1, open_shift_cm=STATE['open_shift'], open_roll_deg=STATE['roll'],
                             blocked_shift_cm=round(amount,2), camera_wall_margin_cm=round(margin,2)))
            if len(RUNS) == 5:
                finish()
            else:
                RESTART = True
                LEVEL.editor_request_end_play()
    except Exception:
        finish(traceback.format_exc())


TOKEN = unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
