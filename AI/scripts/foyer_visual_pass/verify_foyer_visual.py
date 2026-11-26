"""Check the same Windows Attack views in five fresh play sessions."""
import json
import re
import time
import traceback
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
STAGE = re.search(r'-FoyerVisual=(\w+)', unreal.SystemLibrary.get_command_line())[1]
FOLDER = ROOT / 'AI/references/foyer-visual-pass'
RECEIPT = ROOT / f'AI/test_runs/foyer_visual_{STAGE}.json'
PROGRESS = RECEIPT.with_suffix('.progress')
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
VIEWS = (
    ('approach', (960, -430, 92), (-1, 84)),
    ('foyer', (900, 330, 92), (-3, 71)),
    ('gallery', (1030, 400, 92), (-1, 91)),
    ('study', (1070, 415, 92), (-8, 179)),
)
runs = []
state = {}
restart = False


def finish(error=None):
    RECEIPT.write_text(json.dumps(dict(passed=not error, runs=runs, error=error), indent=2), encoding='utf-8')
    if error:
        unreal.log_error(error)
    else:
        unreal.log(f'[FoyerVisual] {STAGE}: {len(runs)} sessions passed')
    unreal.unregister_slate_post_tick_callback(handle)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def key(world, controller, name, down):
    unreal.SystemLibrary.execute_console_command(world, f'Input.{"+" if down else "-"}key {name}', controller)


def place(pawn, controller, index):
    _, xyz, ab = VIEWS[index]
    assert pawn.set_actor_location(unreal.Vector(*xyz), False, True), xyz
    controller.set_control_rotation(unreal.Rotator(pitch=ab[0], yaw=ab[1]))
    state['view_started'] = time.perf_counter()


def verify_frames(world, pawn, guards):
    ignore = [pawn, *guards]
    probes = 0
    frames = {
        'Gallery frame to FOY': ((1000, 1000), 175, False),
        'Study door frame': ((600, 400), 90, True),
    }
    for label, ((x, y), width, study) in frames.items():
        def point(normal, side, height):
            return unreal.Vector(x + (normal if study else side), y + (side if study else normal), height)

        for direction in (-1, 1):
            hit = unreal.SystemLibrary.capsule_trace_single_by_profile(
                world, point(-52 * direction, 0, 92), point(52 * direction, 0, 92),
                42, 90, 'Pawn', True, ignore, unreal.DrawDebugTrace.NONE, True)
            assert not hit, (label, 'Blocked route', str(hit))
            probes += 1
        for side in (-width * .4, -width * .2, 0, width * .2, width * .4):
            head = unreal.SystemLibrary.line_trace_single_by_profile(
                world, point(0, side, 195), point(0, side, 224), 'Pawn', True, ignore,
                unreal.DrawDebugTrace.NONE, True)
            assert head and head.to_tuple()[9].get_actor_label() == label, (label, 'Missing head', side, str(head))
            assert abs(head.to_tuple()[5].z - 210) < .35, (label, 'Unexpected clear height', head.to_tuple()[5])
            probes += 1
        for side in (-1, 1):
            jamb = unreal.SystemLibrary.line_trace_single_by_profile(
                world, point(0, 0, 105), point(0, side * (width / 2 + 5), 105), 'Pawn', True, ignore,
                unreal.DrawDebugTrace.NONE, True)
            assert jamb and jamb.to_tuple()[9].get_actor_label() == label, (label, 'Missing jamb', side, str(jamb))
            impact = jamb.to_tuple()[5]
            clear_side = impact.y - y if study else impact.x - x
            assert abs(abs(clear_side) - width / 2) < .35, (label, 'Unexpected clear width', impact)
            probes += 1
    return probes


def tick(_delta):
    global restart
    try:
        world = EDITOR.get_game_world()
        if restart:
            if not world:
                restart = False
                state.clear()
                LEVEL.editor_request_begin_play()
            return
        if not world:
            return
        clock = time.perf_counter()
        state.setdefault('started', clock)
        assert clock - state['started'] < 32, f'View Timed out: {state}'
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now < 1:
            return
        controller = unreal.GameplayStatics.get_player_controller(world, 0)
        pawn = unreal.GameplayStatics.get_player_character(world, 0)
        assert pawn and pawn.get_class().get_name() == 'EchoTraversalCharacter'
        state.setdefault('input_started', now)
        if release := state.pop('release', None):
            key(world, controller, release, False)
        elapsed = now - state['input_started']
        for offset, activate in ((.14, 'M'), (.38, 'A'), (.62, 'One'), (.86, 'Enter')):
            if elapsed >= offset and activate not in state:
                state[activate] = True
                key(world, controller, activate, True)
                state['release'] = activate
        if elapsed < 1.4:
            return
        assert controller.get_echo_operation().get_phase_code() == 1, 'Attack did not deploy from briefing'
        guards = unreal.GameplayStatics.get_all_actors_with_tag(world, 'EchoEstateGuard')
        assert len(guards) == 2
        if 'index' not in state:
            probes = verify_frames(world, pawn, guards) if STAGE in ('frames', 'glare', 'attack') else 0
            state.update(index=0, views=[], screenshot_pending=False, doorway_checks=probes)
            place(pawn, controller, 0)
            return
        index = state['index']
        name, _, _ = VIEWS[index]
        if clock - state['view_started'] < 1.1:
            return
        screenshot = FOLDER / f'{STAGE}_{name}.png'
        if not runs:
            if not state['screenshot_pending']:
                screenshot.unlink(missing_ok=True)
                unreal.SystemLibrary.execute_console_command(world, f'shot -nosuffix filename="{screenshot.as_posix()}"', controller)
                state['screenshot_pending'] = True
                return
            if not screenshot.is_file() or screenshot.stat().st_size < 4000:
                return
        state['views'].append(name)
        if index + 1 < len(VIEWS):
            state.update(index=index + 1, screenshot_pending=False)
            place(pawn, controller, index + 1)
            return
        runs.append(dict(run=len(runs)+1, views=state['views'], guards=2, attack=True, doorway_checks=state['doorway_checks']))
        PROGRESS.write_text(str(len(runs)), encoding='utf-8')
        unreal.log(f'[FoyerVisual] {STAGE} run {len(runs)}: four views rendered')
        if len(runs) == 5:
            finish()
        else:
            restart = True
            LEVEL.editor_request_end_play()
    except Exception:
        finish(traceback.format_exc())


FOLDER.mkdir(parents=True, exist_ok=True)
handle = unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
