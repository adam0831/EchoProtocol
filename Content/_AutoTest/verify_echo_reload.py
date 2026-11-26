"""Play the existing mission and check reload inputs, playback and ammo transfer."""
import json
from pathlib import Path
import re
import runpy
import sys
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
CMD = unreal.SystemLibrary.get_command_line()
LABEL = re.search(r'-EchoGameCheck=(arms_reload\w+)', CMD)[1]
_, MODE, STAGE = LABEL.split('_')
EMPTY = MODE == 'reloadempty'
BASELINE = STAGE == 'reference'
RENDER = '-EchoCaptureProof' in CMD
ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
RUNS = []
STATE = {}
RESTART = False
EXPECTED_DURATION = 2.7083 if EMPTY else 1.8333


def event(world, controller, key, pressed):
    unreal.SystemLibrary.execute_console_command(world, f'Input.{"+" if pressed else "-"}key {key}', controller)


def press(world, controller, key):
    event(world, controller, key, True)
    STATE['release'] = key


def finish(error=None):
    file = ROOT / f'AI/test_runs/echo_game_{LABEL}.json'
    file.write_text(json.dumps(dict(passed=not error, runs=RUNS, error=error), indent=2), encoding='utf-8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(handle)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def record(**result):
    global RESTART
    RUNS.append(dict(run=len(RUNS) + 1, **result))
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


def shot(world, controller, name):
    if not RENDER or RUNS:
        return
    if name not in STATE:
        topic = 'reload-empty' if EMPTY else 'reload-with-rounds'
        file = ROOT / 'AI/references' / topic / f'{STAGE}_{name}.png'
        file.unlink(missing_ok=True)
        unreal.SystemLibrary.execute_console_command(world, f'shot -nosuffix filename="{file.as_posix()}"', controller)
        STATE[name] = file


def inspect(world, pc, pawn, now):
    kit = next((c for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent)
                if c.get_name() == 'EquipmentView'), None)
    assert kit
    STATE.setdefault('start', now)
    elapsed = now - STATE['start']
    assert elapsed < 14, STATE
    if release := STATE.pop('release', None):
        event(world, pc, release, False)
    for offset, key in ((.14, 'M'), (.38, 'A'), (.62, 'One'), (.86, 'Enter')):
        if elapsed >= offset and key not in STATE:
            STATE[key] = True
            press(world, pc, key)
    if elapsed < 1.4:
        return
    assert pc.get_echo_operation().get_phase_code() == 1 and kit.is_visible()
    if 'phase' not in STATE:
        assert pawn.set_actor_location(unreal.Vector(900, 330, 92), False, True)
        pc.set_control_rotation(unreal.Rotator(pitch=-3, yaw=71))
        assert kit.get_rounds() > 2 and kit.get_reserve() > 0
        STATE.update(capacity=kit.get_rounds(), reserve=kit.get_reserve(), phase='full', at=now)
        press(world, pc, 'R')
        return
    phase = STATE['phase']
    if phase == 'full':
        if now - STATE['at'] < .30:
            return
        assert kit.get_reload_state() == 0 and kit.get_completed_reloads() == 0
        target = 0 if EMPTY else STATE['capacity'] - 2
        STATE.update(phase='drain', target=target, sent=0, at=now)
    elif phase == 'drain':
        if now - STATE['at'] < .32:
            return
        assert kit.get_rounds() == STATE['capacity'] - STATE['sent']
        if kit.get_rounds() > STATE['target']:
            press(world, pc, 'LeftMouseButton')
            STATE.update(sent=STATE['sent'] + 1, at=now)
        else:
            shot(world, pc, 'before')
            STATE.update(phase='pre_reload', at=now)
    elif phase == 'pre_reload':
        if now - STATE['at'] < .10:
            return
        press(world, pc, 'R')
        STATE.update(phase='reloading', at=now, max_position=0., repeat_sent=False, blocked_shot=False)
    elif phase == 'reloading':
        age = now - STATE['at']
        if age < .09:
            return
        if BASELINE:
            assert kit.get_reload_state() == 0 and kit.get_rounds() == STATE['target']
            assert kit.get_reserve() == STATE['reserve'] and kit.get_completed_reloads() == 0
            shot(world, pc, 'during')
            if age > .65:
                record(reload=False, before=STATE['target'], after=kit.get_rounds(), reserve=kit.get_reserve())
            return
        if kit.get_reload_state() == 0:
            assert kit.get_completed_reloads() == 1
            assert abs(age - EXPECTED_DURATION) < .12, age
            transfer = min(STATE['reserve'], STATE['capacity'] - STATE['target'])
            assert kit.get_rounds() == STATE['target'] + transfer
            assert kit.get_reserve() == STATE['reserve'] - transfer
            assert STATE['max_position'] > EXPECTED_DURATION - .25, STATE['max_position']
            assert kit.get_feedback_count() == STATE['sent'], 'A click consumed ammo during reload.'
            STATE.update(phase='settled', seconds=age, at=now)
            return
        assert kit.get_reload_state() == (2 if EMPTY else 1)
        assert kit.get_rounds() == STATE['target'] and kit.get_reserve() == STATE['reserve']
        STATE['max_position'] = max(STATE['max_position'], kit.get_position())
        if age > .25 and not STATE['repeat_sent']:
            press(world, pc, 'R')
            STATE['repeat_sent'] = True
        elif age > .40 and not STATE['blocked_shot']:
            press(world, pc, 'LeftMouseButton')
            STATE['blocked_shot'] = True
        if age >= EXPECTED_DURATION * .43:
            shot(world, pc, 'during')
    elif phase == 'settled' and now - STATE['at'] > .32:
        shot(world, pc, 'after')
        if RENDER and not RUNS:
            assert STATE['during'].is_file(), 'The moving reload frame is missing.'
            if not STATE['after'].is_file():
                return
        record(reload=True, before=STATE['target'], after=kit.get_rounds(), reserve=kit.get_reserve(),
               seconds=round(STATE['seconds'], 3), seconds_animated=round(STATE['max_position'], 3))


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
        player = unreal.GameplayStatics.get_player_character(world, 0)
        assert player and player.get_class().get_name() == 'EchoTraversalCharacter'
        inspect(world, unreal.GameplayStatics.get_player_controller(world, 0), player, now)
    except Exception:
        finish(traceback.format_exc())


handle = unreal.register_slate_post_tick_callback(tick)
try:
    if STAGE != 'release':
        stage = runpy.run_path(str(ROOT / 'Content/_AutoTest/stage_echo_reload.py'))
        stage['setup'](partial=EMPTY or not BASELINE, empty=not EMPTY or not BASELINE)
    LEVEL.editor_request_begin_play()
except Exception:
    finish(traceback.format_exc())
