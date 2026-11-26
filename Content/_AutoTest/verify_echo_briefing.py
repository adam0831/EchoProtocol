"""Run the live briefing keyboard and the front entrance through five PIE starts."""

import json
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
COMMAND = unreal.SystemLibrary.get_command_line()
NAME = re.search(r'-EchoGameCheck=(briefing_\w+)', COMMAND)[1]
_, TOPIC, PHASE = NAME.split('_')
BASELINE = PHASE == 'reference'
CAPTURE = '-EchoCaptureProof' in COMMAND
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
FOLDER = ROOT / 'AI/references' / f'briefing-{TOPIC}'
STATE = {}
RUNS = []
RESTART = False


def finish(error=None):
    (ROOT / f'AI/test_runs/echo_game_{NAME}.json').write_text(
        json.dumps(dict(passed=error is None, runs=RUNS, error=error), indent=2)+'\n',encoding='utf-8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def record(**values):
    global RESTART
    RUNS.append(dict(run=len(RUNS)+1, **values))
    if len(RUNS) == 5:
        finish()
    else:
        RESTART = True
        LEVEL.editor_request_end_play()


def hold(world, controller, key, pressed=True):
    action = '+' if pressed else '-'
    unreal.SystemLibrary.execute_console_command(world, f'Input.{action}key {key}', controller)


def tap(world, controller, key):
    hold(world, controller, key)
    # Forced keys generate a press each engine frame. Release after one frame.
    STATE.setdefault('releases', set()).add(key)


def complete_phase(now, at):
    marker = round(at, 3)
    if now >= at and marker not in STATE:
        STATE[marker] = True
        return True
    return False


def capture(world, controller, suffix):
    if not CAPTURE or RUNS:
        return True
    if suffix not in STATE:
        shot = FOLDER / f'{PHASE}_{suffix}.png'
        shot.unlink(missing_ok=True)
        unreal.SystemLibrary.execute_console_command(world, f'shot -nosuffix filename="{shot.as_posix()}"', controller)
        STATE[suffix] = shot
        return False
    return STATE[suffix].is_file()


def plan(world, controller, pawn, elapsed, open_state):
    if BASELINE:
        assert not open_state and controller.get_class().get_name() != 'EchoBriefingController'
        if elapsed > .9 and capture(world, controller, 'plan'):
            record(briefing_visible=False, floor_pages=0, movement_restored_after_briefing=False)
        return
    if complete_phase(elapsed, .80):
        assert controller.is_briefing_open() and controller.get_briefing_page() == 1
        assert controller.is_move_input_ignored() and controller.is_look_input_ignored()
        hold(world, controller, 'W')
    if elapsed > 1.05 and 'ground_done' not in STATE:
        assert (pawn.get_actor_location() - STATE['origin']).length() < 2.0
        if not capture(world, controller, 'plan'):
            return
        hold(world, controller, 'W', False)
        STATE['ground_done'] = elapsed
        tap(world, controller, 'Left')
    if 'ground_done' not in STATE:
        return
    local = elapsed - STATE['ground_done']
    if complete_phase(local, .13):
        assert controller.get_briefing_page() == 0, controller.get_briefing_page()
        tap(world, controller, 'Left')
    if complete_phase(local, .28):
        assert controller.get_briefing_page() == 3, controller.get_briefing_page()
        tap(world, controller, 'Left')
    if complete_phase(local, .43):
        assert controller.get_briefing_page() == 2, controller.get_briefing_page()
        tap(world, controller, 'Right')
    if complete_phase(local, .58):
        assert controller.get_briefing_page() == 3, controller.get_briefing_page()
        tap(world, controller, 'M')
    if complete_phase(local, .73):
        assert not controller.is_briefing_open() and not controller.is_move_input_ignored()
        hold(world, controller, 'W')
    if local > 1.12:
        hold(world, controller, 'W', False)
        assert (pawn.get_actor_location() - STATE['origin']).length() > 40.0
        record(briefing_visible=True, floor_pages=4, movement_restored_after_briefing=True)


def front(world, controller, pawn, elapsed):
    assert controller.is_front_entry_available() != BASELINE
    if complete_phase(elapsed, .8):
        assert controller.is_briefing_open() and not controller.is_front_entry_selected()
        tap(world, controller, 'Enter')
    if complete_phase(elapsed, 1.03):
        assert controller.is_briefing_open() and (pawn.get_actor_location() - STATE['origin']).length() < 2.0
        tap(world, controller, 'One')
    if elapsed > 1.20 and 'select_checked' not in STATE:
        assert controller.is_front_entry_selected() != BASELINE
        assert controller.get_briefing_page() == 1
        if not capture(world, controller, 'selection'):
            return
        STATE['select_checked'] = elapsed
        tap(world, controller, 'Enter')
    if elapsed - STATE.get('select_checked', elapsed) < .42:
        return
    location = pawn.get_actor_location()
    if BASELINE:
        assert controller.is_briefing_open() and (location-STATE['origin']).length() < 2.0
        record(front_available=False, confirmed=False, approach_y_cm=round(location.y,1), steps_inside=False)
        return
    if 'reached' not in STATE:
        assert not controller.is_briefing_open() and not controller.is_move_input_ignored(), location
        assert abs(location.x-940)<10 and abs(location.y+620)<10, location
        assert pawn.get_movement_component().is_moving_on_ground()
        assert abs(controller.get_control_rotation().yaw-90)<.1
        if not capture(world, controller, 'approach'):
            return
        STATE['reached'] = elapsed, location.y
        hold(world, controller, 'W')
    elif elapsed - STATE['reached'][0] > 3.35:
        hold(world, controller, 'W', False)
        assert location.y > 100, f'The front path stopped at {location}'
        record(front_available=True, confirmed=True, approach_y_cm=round(STATE['reached'][1],1), steps_inside=True)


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
        if now < 1.05:
            return
        pawn = unreal.GameplayStatics.get_player_character(world, 0)
        controller = unreal.GameplayStatics.get_player_controller(world, 0)
        assert pawn and pawn.get_class().get_name() == 'EchoTraversalCharacter'
        if not STATE:
            STATE.update(start=now, origin=pawn.get_actor_location())
        for key in STATE.pop('releases', ()):
            hold(world, controller, key, False)
        elapsed = now - STATE['start']
        assert elapsed < 30, STATE
        if complete_phase(elapsed, .55):
            tap(world, controller, 'M')
        if TOPIC == 'plan':
            plan(world, controller, pawn, elapsed, bool(getattr(controller,'is_briefing_open',lambda:False)()))
        else:
            front(world, controller, pawn, elapsed)
    except Exception:
        finish(traceback.format_exc())


TOKEN = unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
