"""Deploy a selected roster in five separate Windows games."""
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
COMMAND = unreal.SystemLibrary.get_command_line()
LABEL, MODE, PHASE = re.search(r'-EchoGameCheck=(squad([123]|follow|wait|point|watch)_(\w+))', COMMAND).groups()
FOLLOW = MODE == 'follow'
POINT = MODE == 'point'
WATCH = MODE == 'watch'
WAIT = MODE == 'wait' or POINT or WATCH
COMMAND_TEST = FOLLOW or WAIT
SIZE = 2 if COMMAND_TEST else int(MODE)
CAPTURE = '-EchoCaptureProof' in COMMAND
BASELINE = PHASE == 'reference'
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
RESULT = ROOT / 'AI/test_runs' / f'echo_game_{LABEL}.json'
STATE = {}
RUNS = []
RESTART = False


def write_result(error=None):
    RESULT.write_text(json.dumps(dict(passed=error is None, runs=RUNS, error=error), indent=2)+'\n', encoding='utf-8')
    if error:
        unreal.log_error(error)


def finish(error=None):
    write_result(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def record(entry, teammates, **movement):
    global RESTART
    RUNS.append(dict(run=len(RUNS)+1, entry=entry, picked=len(teammates),
                     on_ground=len(teammates), bodies=[[p.x,p.y,p.z] for p in (m.get_actor_location() for m in teammates)], **movement))
    previous = sys.argv
    try:
        sys.argv = ['mansion_live_checklist.py', '--checks-passed', str(len(RUNS))]
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'), run_name='__main__')
    finally:
        sys.argv = previous
    if len(RUNS) == 5:
        finish()
    else:
        RESTART = True
        LEVEL.editor_request_end_play()


def input_event(world, pc, key, pressed):
    unreal.SystemLibrary.execute_console_command(world, f'Input.{"+" if pressed else "-"}key {key}', pc)


def press(world, pc, key):
    input_event(world, pc, key, True)
    STATE['release'] = key


def capture(world, pc, tag):
    if not CAPTURE or RUNS:
        return True
    if tag not in STATE:
        path = ROOT / 'AI/references/teammate-roster' / f'{LABEL}_{tag}.png'
        path.unlink(missing_ok=True)
        unreal.SystemLibrary.execute_console_command(world, f'shot -nosuffix filename="{path.as_posix()}"', pc)
        STATE[tag] = path
    return STATE[tag].is_file()


def follow_test(world, pc, pawn, op, teammates, now):
    count = len(teammates)
    assert count == SIZE
    others = sorted(teammates, key=lambda mate: mate.get_name())
    here = pawn.get_actor_location()
    if 'follow_started' not in STATE:
        STATE['follow_started'] = now
        press(world, pc,'H')
        return
    elapsed = now - STATE['follow_started']
    if elapsed > .45 and 'before' not in STATE:
        assert op.is_squad_following() == BASELINE
        STATE['player_before'] = here
        STATE['before'] = [mate.get_actor_location() for mate in others]
        input_event(world, pc, 'W', True)
    if elapsed > 1.95 and 'walked' not in STATE:
        input_event(world, pc, 'W', False)
        distance = (here-STATE['player_before']).length()
        assert distance > 210, (here, STATE['player_before'], distance)
        STATE['walked'] = distance
    if elapsed > 3.30 and 'asked' not in STATE:
        shift = [(mate.get_actor_location() - position).length() for mate, position in zip(others, STATE['before'])]
        if BASELINE:
            assert max(shift) > 100.0, shift
        else:
            assert max(shift) < 30.0, shift
        STATE['held_drift'] = shift
        STATE['asked'] = [mate.get_actor_location() for mate in others]
        press(world,pc,'H')
        return
    if elapsed > 6.65:
        assert op.is_squad_following()
        shift = [(mate.get_actor_location() - position).length() for mate, position in zip(others, STATE['asked'])]
        if not BASELINE:
            assert min(shift) > 90.0, (shift, STATE['asked'], [mate.get_actor_location() for mate in others])
        record('E1', others, walked=round(STATE['walked'], 1),
               held_drift=[round(d, 1) for d in STATE['held_drift']],
               followed=[round(d, 1) for d in shift])


def door_test(world, pc, pawn, op, teammates, now):
    teammates = sorted(teammates, key=lambda mate: mate.get_name())
    if 'ordered' not in STATE:
        STATE['ordered'] = now
        press(world, pc, 'H')
        return
    elapsed = now - STATE['ordered']
    spots = ((685,418,5),(885,253,5),(1040,300,5))
    spot = spots[len(RUNS) % len(spots)] if POINT else spots[1] if WATCH else spots[0]
    door = unreal.Vector(*spot)
    if elapsed > .28 and 'placement' not in STATE:
        assert op.is_squad_following() is False
        starts = ((1105,250,90),(1080,545,90)) if WATCH else ((940,560,90),(1080,545,90))
        for mate, position in zip(teammates, starts):
            assert mate.set_actor_location(unreal.Vector(*position), False, True)
        assert pawn.set_actor_location(unreal.Vector(922,438,92),False,True)
        STATE['placement'] = [mate.get_actor_location() for mate in teammates]
        return
    if POINT and elapsed > .48 and 'bad_view' not in STATE:
        pc.set_control_rotation(unreal.Rotator(pitch=70, yaw=90))
        STATE['bad_view'] = True
    if POINT and elapsed > .69 and 'bad_order' not in STATE:
        STATE['bad_order'] = True
        press(world,pc,'G')
        return
    if elapsed > (1.03 if POINT else .62) and 'aimed' not in STATE:
        if POINT:
            assert not op.get_waiting_teammate(), 'The aim at the ceiling should reject the order.'
        camera = unreal.GameplayStatics.get_player_camera_manager(world,0)
        aim = unreal.MathLibrary.find_look_at_rotation(camera.get_camera_location(),door)
        pc.set_control_rotation(aim)
        STATE['aim_yaw'] = aim.yaw
        STATE['aimed'] = True
    if elapsed > (1.22 if POINT else .82) and 'sent_order' not in STATE:
        press(world, pc, 'Y' if WATCH else 'G')
        STATE['sent_order'] = True
        return
    if elapsed > (5.0 if POINT else 4.2) and 'recalled' not in STATE:
        active = op.get_waiting_teammate()
        assert bool(active) != BASELINE, (door, [mate.get_actor_location() for mate in teammates])
        shift = [(mate.get_actor_location()-old).length() for mate,old in zip(teammates,STATE['placement'])]
        if active:
            assert active in teammates
            assert (active.get_actor_location()-door).length() < 115.0, active.get_actor_location()
            assert min(shift) < 12.0 and max(shift) > (75.0 if POINT else 110.0), shift
            assert active.get_component_by_class(unreal.CharacterMovementComponent).is_moving_on_ground()
            if WATCH:
                yaw_error = abs((active.get_actor_rotation().yaw - STATE['aim_yaw'] + 180)%360 - 180)
                assert yaw_error < 9.0, yaw_error
                STATE['yaw_error'] = round(yaw_error, 2)
        else:
            assert max(shift) < 12.0, shift
        if 'doorway_aim' not in STATE:
            camera = unreal.GameplayStatics.get_player_camera_manager(world,0)
            pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_camera_location(),door+unreal.Vector(0,0,112)))
            STATE['doorway_aim'] = now
            return
        if now - STATE['doorway_aim'] < .2 or not capture(world,pc,'doorway'):
            return
        STATE['changes'] = [round(total,1) for total in shift]
        STATE['recalled'] = now
        press(world, pc, 'H')
        return
    if 'recalled' in STATE and now > STATE['recalled'] + .4:
        assert op.is_squad_following() and not op.get_waiting_teammate()
        record('E1', teammates, arrived=not BASELINE, moved_cm=STATE['changes'], recalled=True,
               wanted=[door.x,door.y,door.z], ceiling_order_rejected=POINT,
               toward_hall=STATE.get('yaw_error'))


def play(world, pc, pawn, now):
    op = pc.get_echo_operation()
    # Start with the front entrance for captures. Test the other approaches in subsequent runs.
    index = 0 if COMMAND_TEST else len(RUNS) % 3
    entry = ('E1','E2','E3')[index]
    plan = ['M','A',('One','Two','Three')[index]] + ['J'] * SIZE
    sent = STATE.setdefault('sent',0)
    if sent < len(plan):
        if now > STATE.get('next',1.3):
            press(world, pc, plan[sent])
            STATE.update(sent=sent+1, next=now+.18)
        return
    if now <= STATE['next']:
        return
    if 'deployed' not in STATE:
        assert pc.is_briefing_open() and pc.is_attack_selected()
        assert str(pc.get_selected_entry()) == entry
        assert op.has_feature('squad') == (not BASELINE or COMMAND_TEST)
        assert pc.get_selected_squad() == (0 if BASELINE and not COMMAND_TEST else SIZE), (entry, pc.get_selected_squad())
        if capture(world, pc, 'briefing'):
            press(world, pc, 'Enter')
            STATE['deployed'] = now
        return
    if now < STATE['deployed'] + 1.2:
        return
    assert op.get_phase_code() == 1 and str(op.get_entry()) == entry, (entry, op.get_phase_code(), pc.is_briefing_open())
    teammates = unreal.GameplayStatics.get_all_actors_with_tag(world,'EchoTeammate')
    assert op.get_squad_count() == len(teammates) == (0 if BASELINE and not COMMAND_TEST else SIZE), (entry, len(teammates))
    assert unreal.GameplayStatics.get_all_actors_with_tag(world,'EchoEstateGuard')
    if FOLLOW:
        return follow_test(world, pc, pawn, op, teammates, now)
    if WAIT:
        return door_test(world, pc, pawn, op, teammates, now)
    if CAPTURE and not RUNS:
        if 'view_step' not in STATE:
            STATE['view_step'] = now
            input_event(world, pc, 'W', True)
            return
        if now <= STATE['view_step'] + .38:
            return
        if 'view_stop' not in STATE:
            STATE['view_stop'] = now
            input_event(world, pc, 'W', False)
            return
        if now <= STATE['view_stop'] + .22:
            return
    here = pawn.get_actor_location()
    for i, mate in enumerate(teammates):
        assert (mate.get_actor_location()-here).length() < 390, mate.get_actor_location()
        assert mate.get_component_by_class(unreal.CharacterMovementComponent).is_moving_on_ground(), mate.get_actor_location()
        assert mate.get_controller() and mate.get_controller().get_class().get_name() == 'AIController'
        mesh = mate.get_component_by_class(unreal.SkeletalMeshComponent)
        assert mesh.get_material(0).get_name() == 'MI_EstateTeammate'
        for other in teammates[i+1:]:
            assert (mate.get_actor_location()-other.get_actor_location()).length() > 58, (entry, mate.get_actor_location(), other.get_actor_location())
    if CAPTURE and not RUNS and 'focused' not in STATE:
        # Use exactly the same shoulder-height framing for the baseline and comparison.
        eye = pawn.get_component_by_class(unreal.CameraComponent).get_world_location()
        angle = math.radians(pawn.get_actor_rotation().yaw)
        facing = unreal.Vector(math.cos(angle), math.sin(angle), 0.0)
        right = unreal.Vector(-facing.y, facing.x, 0.0)
        point = here - facing * 265 - right * (98 if SIZE == 1 else 0) + unreal.Vector(0, 0, 35)
        pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(eye, point))
        STATE['focused'] = now
    if now > STATE.get('focused',0)+.28 and capture(world, pc, 'entry'):
        record(entry, teammates)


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
            assert now < 23.0, dict(STATE)
            pc = unreal.GameplayStatics.get_player_controller(world,0)
            pawn = unreal.GameplayStatics.get_player_character(world,0)
            if pc and pawn:
                assert pawn.get_class().get_name() == 'EchoTraversalCharacter'
                if key := STATE.pop('release',None):
                    input_event(world, pc, key, False)
                play(world, pc, pawn, now)
    except Exception:
        finish(traceback.format_exc())


try:
    if PHASE != 'release':
        asset = unreal.EditorAssetLibrary.load_asset('/Game/EchoProtocol/Game/DA_EchoOperation')
        name = 'watch' if WATCH else 'wait' if WAIT else 'follow' if FOLLOW else 'squad'
        features = [str(value) for value in asset.get_editor_property('features') if str(value) != name]
        asset.set_editor_property('features', features if BASELINE else features + [name])
    TOKEN = unreal.register_slate_post_tick_callback(tick)
    LEVEL.editor_request_begin_play()
except Exception:
    write_result(traceback.format_exc())
    unreal.SystemLibrary.quit_editor()
