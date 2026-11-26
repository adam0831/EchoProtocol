"""Measure sprint depletion on the real landscaped exterior and the restart rules."""

import json
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
LABEL = re.search(r'-EchoGameCheck=(\w+)', unreal.SystemLibrary.get_command_line())[1]
BEFORE = LABEL == 'stamina_reference'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
STATE = {}
RUNS = []
RESTART = False


def finish(error=None):
    path = ROOT / f'AI/test_runs/echo_game_{LABEL}.json'
    path.write_text(json.dumps(dict(passed=not error, runs=RUNS, error=error), indent=2) + '\n', encoding='utf8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def finish_run(**measurements):
    global RESTART
    RUNS.append(dict(run=len(RUNS) + 1, **measurements))
    if len(RUNS) == 5:
        finish()
    else:
        RESTART = True
        LEVEL.editor_request_end_play()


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
        if now < 1.0:
            return
        pawn = unreal.GameplayStatics.get_player_character(world, 0)
        assert pawn and pawn.get_class().get_name() == 'EchoTraversalCharacter'
        controller = unreal.GameplayStatics.get_player_controller(world, 0)
        movement = pawn.get_component_by_class(unreal.CharacterMovementComponent)
        speed = pawn.get_velocity().length()
        reserve = 1.0 if BEFORE else pawn.get_editor_property('sprint_stamina')

        def key(name, down):
            prefix = '+' if down else '-'
            unreal.SystemLibrary.execute_console_command(world, f'Input.{prefix}key {name}', controller)

        def phase(name):
            STATE.update(phase=name, at=now)

        if not STATE:
            start = unreal.Vector(1000, -4400, 7000)
            end = unreal.Vector(1000, -4400, -7000)
            floor = unreal.SystemLibrary.line_trace_single_by_profile(world, start, end, 'Pawn',
                True, [pawn], unreal.DrawDebugTrace.NONE, True)
            assert floor, 'No ground at the estate test start'
            location = floor.to_tuple()[5] + unreal.Vector(0, 0, 93)
            assert pawn.set_actor_location(location, False, True)
            controller.set_control_rotation(unreal.Rotator(yaw=-90))
            key('LeftShift', True)
            phase('idle_shift')
            return

        elapsed = now - STATE['at']
        assert elapsed < 10, (STATE, speed, reserve, pawn.get_actor_location())
        assert 0 <= reserve <= 1
        current = STATE['phase']
        if current == 'idle_shift' and elapsed > .55:
            assert speed < 1 and reserve >= .999 and movement.is_moving_on_ground()
            key('W', True)
            phase('sprint')
        elif current == 'sprint':
            if speed > 690:
                STATE['saw_full_pace'] = True
            if BEFORE and elapsed > 6.60:
                assert STATE['saw_full_pace'] and speed > 680, speed
                key('W', False)
                key('LeftShift', False)
                finish_run(held_s=round(elapsed, 3), speed_cm_s=round(speed, 1))
            elif not BEFORE and reserve <= .001:
                assert STATE['saw_full_pace'] and 5.9 < elapsed < 6.6, (speed, elapsed)
                STATE['depleted_s'] = round(elapsed, 3)
                phase('held_after_depletion')
        elif current == 'held_after_depletion' and elapsed > 2.35:
            assert 257 < speed < 283 and reserve > .265, (speed, reserve)
            STATE['walk_cm_s'] = round(speed, 1)
            STATE['reserve_after_wait'] = round(reserve, 3)
            key('LeftShift', False)
            phase('release')
        elif current == 'release' and elapsed > .18:
            assert 257 < speed < 283, speed
            key('LeftShift', True)
            phase('restart')
        elif current == 'restart' and elapsed > .54:
            assert speed > 699 and reserve < STATE['reserve_after_wait'], (speed, reserve)
            assert abs(pawn.get_actor_location().x - 1000) < 8
            key('W', False)
            key('LeftShift', False)
            finish_run(depleted_s=STATE['depleted_s'], speed_while_held_cm_s=STATE['walk_cm_s'],
                       reserve_after_wait=STATE['reserve_after_wait'], restart_speed_cm_s=round(speed, 1))
    except Exception:
        finish(traceback.format_exc())


TOKEN = unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
