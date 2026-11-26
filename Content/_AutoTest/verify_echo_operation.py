"""Play the current Windows estate five times for one operation checklist row."""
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
CMD = unreal.SystemLibrary.get_command_line()
LABEL = re.search(r'-EchoGameCheck=(op_\w+)', CMD)[1]
_, TOPIC, PHASE = LABEL.split('_')
OLD = PHASE == 'reference'
CAPTURE = '-EchoCaptureProof' in CMD
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
STATE = {}
RUNS = []
RESTART = False
MISSION_ROUTE = ((5160,1560),(4900,1560),(4470,1560),(3995,1560),(3630,1560),
                 (3530,1560),(3530,1537),(3340,1537),(3340,1603),(3350,1750),
                 (3350,1850),(3350,1980),(3262,2016))


def finish(error=None):
    path = ROOT / 'AI/test_runs' / f'echo_game_{LABEL}.json'
    path.write_text(json.dumps(dict(passed=error is None, runs=RUNS, error=error), indent=2)+'\n', encoding='utf-8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def record(**values):
    global RESTART
    RUNS.append(dict(run=len(RUNS)+1, **values))
    if TOPIC not in ('loop','targets') or (TOPIC == 'loop' and PHASE.startswith('quiet')):
        state = (ROOT/'AI/scripts/mansion_checklist_state.json').read_text(encoding='utf-8')
        if '- [>] ' in state:
            previous = sys.argv
            try:
                sys.argv = ['mansion_live_checklist.py','--checks-passed',str(len(RUNS))]
                with contextlib.redirect_stdout(io.StringIO()):
                    runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'),run_name='__main__')
            finally:
                sys.argv = previous
    if len(RUNS) == 5:
        finish()
    else:
        RESTART = True
        LEVEL.editor_request_end_play()


def event(world, pc, key, down=True):
    command = f'Input.{"+" if down else "-"}key {key}'
    unreal.SystemLibrary.execute_console_command(world, command, pc)


def tap(world, pc, key):
    event(world, pc, key)
    STATE.setdefault('release', set()).add(key)


def step(now, after):
    if now >= after and after not in STATE:
        STATE[after] = True
        return True
    return False


def shot(world, pc, suffix):
    if not CAPTURE or RUNS:
        return True
    if suffix not in STATE:
        path = ROOT / 'AI/references' / f'operation-{TOPIC}' / f'{PHASE}_{suffix}.png'
        path.unlink(missing_ok=True)
        unreal.SystemLibrary.execute_console_command(world, f'shot -nosuffix filename="{path.as_posix()}"', pc)
        STATE[suffix] = path
        return False
    return STATE[suffix].is_file()


def vec(values):
    return unreal.Vector(*values)


def coords(v):
    return [round(v.x, 1), round(v.y, 1), round(v.z, 1)]


def baseline_attack(world, pc, pawn, elapsed):
    if elapsed < 1.5:
        return
    assert pc.is_briefing_open()
    assert not hasattr(pc, 'get_echo_operation')
    if not RUNS:
        actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
        hooks = []
        for actor in actors:
            tags = [str(tag) for tag in actor.tags]
            if isinstance(actor, (unreal.PlayerStart, unreal.EchoLadder)) or any(
                    'MansionHook' in tag or 'MansionMissionPoint' in tag for tag in tags):
                origin, bounds = actor.get_actor_bounds(False)
                hooks.append(dict(label=actor.get_actor_label(), position=coords(actor.get_actor_location()),
                                  center=coords(origin), extents=coords(bounds), tags=tags,
                                  yaw=actor.get_actor_rotation().yaw,
                                  start=str(actor.get_editor_property('player_start_tag')) if isinstance(actor, unreal.PlayerStart) else None,
                                  lower=coords(actor.get_editor_property('lower_landing')) if isinstance(actor, unreal.EchoLadder) else None,
                                  upper=coords(actor.get_editor_property('upper_landing')) if isinstance(actor, unreal.EchoLadder) else None))
        (ROOT / 'AI/test_runs/echo_operation_hooks.json').write_text(json.dumps(hooks, indent=2), encoding='utf-8')
    if shot(world, pc, 'player'):
        record(attack_selected=False, player_at_origin=True, plan_open=True)


def prepare(world, pc, pawn, elapsed):
    if TOPIC == 'targets':
        if step(elapsed, .04):
            event(world, pc, 'A')
        if step(elapsed, .25):
            event(world, pc, 'A', False)
            assert (pawn.get_actor_location()-STATE['origin']).length() > 8.0, 'A must still strafe during play'
    if step(elapsed, .30):
        tap(world, pc, 'M')
    if step(elapsed, .65):
        tap(world, pc, 'A')
    if .86 < elapsed < .97 and TOPIC != 'attack':
        assert pc.is_attack_selected() and pc.is_briefing_open()
    return elapsed >= .97


def entry_case(world, pc, pawn, op, elapsed):
    if not prepare(world, pc, pawn, elapsed):
        return
    name, key, expected, limit = {
        'attack': ('E1', 'One', (940, -620), 10),
        'service': ('E2', 'Two', (4100, 1150), 10),
        'drain': ('E3', 'Three', (5240, 1560), 10),
    }[TOPIC]
    if step(elapsed, 1.15):
        assert op.has_feature(unreal.Name(TOPIC)) != OLD
        if TOPIC == 'attack':
            assert pc.is_attack_selected() and op.get_phase_code() == 0
        tap(world, pc, key)
    if elapsed > 1.36 and 'sent' not in STATE:
        selected = str(pc.get_selected_entry())
        assert selected == ('None' if OLD else name), (TOPIC, selected)
        assert op.get_phase_code() == 0
        if not shot(world, pc, 'player'):
            return
        tap(world, pc, 'Enter')
        STATE['sent'] = elapsed
    if 'sent' not in STATE or elapsed - STATE['sent'] < .26:
        return
    p = pawn.get_actor_location()
    if OLD:
        assert pc.is_briefing_open() and op.get_phase_code() == 0
        record(selected=False, started=False, x_cm=round(p.x, 1), y_cm=round(p.y, 1), walked=False)
        return
    if 'reached' not in STATE:
        assert not pc.is_briefing_open() and op.get_phase_code() == 1, (pc.is_briefing_open(), op.get_phase_code(), coords(p))
        assert str(op.get_entry()) == name and op.get_objective(), (op.get_entry(), op.get_objective())
        assert abs(p.x-expected[0]) < limit and abs(p.y-expected[1]) < limit, coords(p)
        assert pawn.get_movement_component().is_moving_on_ground(), coords(p)
        if TOPIC == 'attack':
            record(attack_selected=True, player_at_origin=False, plan_open=False, mission_started=True)
            return
        if not shot(world, pc, 'approach'):
            return
        STATE['reached'] = elapsed, coords(p)
        event(world, pc, 'W')
    elif elapsed - STATE['reached'][0] > (3.0 if TOPIC == 'service' else 4.4):
        event(world, pc, 'W', False)
        before = STATE['reached'][1]
        assert p.x < (3580 if TOPIC == 'service' else 4340), (TOPIC, coords(p))
        record(selected=True, started=True, x_cm=before[0], y_cm=before[1], walked=True, afterward_x_cm=round(p.x, 1))


def look_at(pc, pawn, target):
    view = pawn.get_component_by_class(unreal.CameraComponent)
    pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(view.get_world_location(), target))


def move_to(pawn, xyz):
    assert pawn.set_actor_location(vec(xyz), False, True), xyz
    pawn.get_movement_component().stop_movement_immediately()


def get_hook(world, code):
    matches = [a for a in unreal.GameplayStatics.get_all_actors_with_tag(world, f'MansionMissionPoint.{code}')]
    assert len(matches) == 1, code
    return matches[0]


def get_operation_started(world, pc, pawn, op, elapsed):
    if not prepare(world, pc, pawn, elapsed):
        return False
    kit = {'armor': 2, 'light': 1, 'heavy': 2}.get(TOPIC, 0)
    if kit and step(elapsed, 1.01):
        tap(world, pc, 'K')
    if kit > 1 and step(elapsed, 1.17):
        tap(world, pc, 'K')
    entrance = len(RUNS) % 3 if TOPIC == 'targets' else 0 if TOPIC == 'relocate' else 2
    picked_key, picked_code, objective_code = (('One','E1','O1'),('Two','E2','O3'),('Three','E3','O2'))[entrance]
    if step(elapsed, 1.38):
        tap(world, pc, picked_key)
    if elapsed >= 1.65 and 'start_set' not in STATE:
        assert TOPIC in ('loop','targets') or op.has_feature(unreal.Name(TOPIC)) != OLD, TOPIC
        assert pc.is_briefing_open() and str(pc.get_selected_entry()) == picked_code
        if TOPIC == 'armor':
            assert pc.get_selected_armor() == (0 if OLD else kit)
            if not shot(world, pc, 'player'):
                return False
        tap(world, pc, 'Enter')
        STATE['start_set'] = elapsed
    if 'start_set' not in STATE or elapsed - STATE['start_set'] < .33:
        return False
    if 'started' not in STATE:
        assert op.get_phase_code() == 1 and not pc.is_briefing_open(), (op.get_phase_code(), coords(pawn.get_actor_location()))
        STATE['started'] = elapsed
        STATE['document'] = op.get_objective()
        assert STATE['document'] and str(op.get_objective_code()) == objective_code
    return True


def pick_document(world, pc, pawn, op, t):
    item = STATE['document']
    if step(t, .42):
        tap(world, pc, 'F')
    if step(t, .64):
        assert op.get_phase_code() == 1 and item.get_actor_enable_collision()
        move_to(pawn, (3262, 2016, -267))
        pc.set_control_rotation(unreal.Rotator(yaw=25))
    if step(t, .86):
        tap(world, pc, 'F')
    if step(t, 1.05):
        assert op.get_phase_code() == 1
        look_at(pc, pawn, item.get_actor_bounds(False)[0])
    if step(t, 1.30):
        tap(world, pc, 'F')
    if t < 1.6:
        return False
    if 'picked' not in STATE:
        should_get = TOPIC != 'objective' or not OLD
        assert op.get_phase_code() == (2 if should_get else 1), (op.get_phase_code(), coords(pawn.get_actor_location()))
        assert item.get_actor_enable_collision() != should_get
        STATE['picked'] = should_get
    return True


def mission_cases(world, pc, pawn, op, t):
    if TOPIC in ('exit', 'result') and 'early_exit_tried' not in STATE:
        if step(t, .02):
            move_to(pawn, (5060, 4700, 69))
        if step(t, .22):
            tap(world, pc, 'F')
            STATE['early_exit_tried'] = True
        return
    if not pick_document(world, pc, pawn, op, t):
        return
    if TOPIC == 'objective':
        if shot(world, pc, 'player'):
            record(phase=op.get_phase_code(), correct_item=str(op.get_objective_code()),
                   item_recovered=STATE['picked'], ignored_remote_and_facing_away=True)
        return

    if TOPIC in ('backup', 'shaft'):
        backup_cases(world, pc, pawn, op, t)
        return
    if step(t, 1.8):
        tap(world, pc, 'F')
    if step(t, 2.03):
        assert op.get_phase_code() == 2
        move_to(pawn, (5060, 4700, 69))
        pc.set_control_rotation(unreal.Rotator(yaw=-116))
    if step(t, 2.34):
        tap(world, pc, 'F')
    if t < 2.66:
        return
    if TOPIC == 'exit':
        assert op.get_phase_code() == (2 if OLD else 3), op.get_phase_code()
        if shot(world, pc, 'player'):
            record(completed=not OLD, phase=op.get_phase_code(), exit=str(op.get_exit()), early_or_remote_finish=False)
        return
    if 'result_checked' not in STATE:
        assert op.get_phase_code() == 3 and pc.is_move_input_ignored() != OLD
        seconds = op.get_elapsed()
        assert seconds > 2.0
        if not shot(world, pc, 'player'):
            return
        STATE['result_checked'] = t, seconds
        tap(world, pc, 'Enter')
    if t - STATE['result_checked'][0] > .48:
        assert op.get_phase_code() == (3 if OLD else 0)
        assert not pc.is_move_input_ignored()
        assert STATE['document'].get_actor_enable_collision() != OLD
        record(result_seen=not OLD, time_seconds=round(STATE['result_checked'][1], 2), restored_lobby=not OLD)


def damage(world, pc, pawn, amount):
    unreal.GameplayStatics.apply_damage(pawn, amount, pc, None, None)


def player_cases(world, pc, pawn, op, t):
    if TOPIC == 'armor':
        assert op.get_armor() == (0 if OLD else 2)
        record(armor=op.get_armor(), picks_before_deploy=not OLD)
        return
    if step(t, .10):
        move_to(pawn, (5100, 4700, 69))
        pc.set_control_rotation(unreal.Rotator(yaw=90))
    if TOPIC in ('light', 'heavy'):
        if step(t, .34):
            event(world, pc, 'W')
        if step(t, 1.08):
            speed = pawn.get_velocity().length()
            expected = 270 if OLD else 297 if TOPIC == 'light' else 216
            assert abs(speed-expected)<4, (TOPIC, speed, expected)
            STATE['mobility'] = speed
            event(world, pc, 'W', False)
            damage(world, pc, pawn, 20.0)
        if t > 1.27:
            expected_health = 80 if OLD else 83 if TOPIC == 'light' else 88
            assert abs(op.get_health()-expected_health)<.1, op.get_health()
            record(kit=op.get_armor(), walking_cm_s=round(STATE['mobility'],1), health_after_20=op.get_health())
        return
    if TOPIC == 'shake':
        if step(t, .38):
            damage(world, pc, pawn, 13.0)
        if .40 < t < .72:
            pitch = abs(pc.player_camera_manager.get_camera_rotation().pitch)
            STATE['shake'] = max(STATE.get('shake',0.),pitch)
        if t > .92:
            peak=STATE['shake']
            assert peak < .02 if OLD else .75 < peak < 1.8, peak
            assert abs(pc.player_camera_manager.get_camera_rotation().pitch)<.03
            record(camera_peak_degrees=round(peak,3), recovered=True)
        return
    if step(t, .35):
        damage(world, pc, pawn, 140.0)
    if t < .52:
        return
    assert op.is_down() == (TOPIC == 'death' or not OLD) or (TOPIC == 'death' and op.get_phase_code() in (0,4))
    if TOPIC == 'down':
        if step(t, .63):
            camera_height = pc.player_camera_manager.get_camera_location().z - pawn.get_actor_location().z
            assert abs(camera_height - (80 if OLD else 31)) < 4, camera_height
            STATE['camera_height'] = camera_height
            event(world, pc, 'W')
            event(world, pc, 'LeftShift')
        if t > 1.53:
            event(world, pc, 'W',False)
            event(world, pc, 'LeftShift',False)
            speed = pawn.get_velocity().length()
            assert (735 < speed < 760) if OLD else (70 < speed < 80), speed
            assert op.get_phase_code() == 1
            record(downed=op.is_down(), still_active=True, speed_cm_s=round(speed,1),
                   camera_above_capsule_center_cm=round(STATE['camera_height'],1))
        return
    wait_bleed = not OLD and len(RUNS) % 2 == 1
    if not wait_bleed and step(t, .76):
        damage(world, pc, pawn, 10.0)
    if t < (16.75 if wait_bleed else 1.06):
        return
    if OLD:
        assert op.get_phase_code() == 1 and op.is_down()
        record(ended=False, input_locked=False, restart=False, cause='follow-up hit')
        return
    if 'death_seen' not in STATE:
        assert op.get_phase_code() == 4
        assert 'NONE' in str(pawn.get_movement_component().get_editor_property('movement_mode'))
        STATE['death_seen'] = t
        tap(world, pc, 'Enter')
    if t - STATE['death_seen'] > .45:
        assert op.get_phase_code() == 0 and op.get_health() > 99
        assert abs(pawn.get_actor_location().y-110)<10
        record(ended=True, input_locked=True, restart=True, cause='timer' if wait_bleed else 'follow-up hit')


def plant_lights(world):
    def installed(room):
        actors = unreal.GameplayStatics.get_all_actors_with_tag(world,f'MansionRoomLamp_{room}')
        return [c for a in actors for c in a.get_components_by_class(unreal.LightComponent)]

    lights, others = installed('PLANT'), installed('SEC')
    if not lights or not others:
        lights_nearby = [(a.get_actor_label(),coords(a.get_actor_location()),[str(tag) for tag in a.tags])
                         for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.RectLight)
                         if a.get_actor_location().x>3100 and a.get_actor_location().z<0]
        raise AssertionError((len(lights),len(others),lights_nearby[:35]))
    return lights, others


def lighting_cases(world, pc, pawn, op, t):
    if step(t, .08):
        p0 = get_hook(world,'P0')
        move_to(pawn,(3507,1740,-267))
        STATE['panel'] = p0.get_actor_bounds(False)[0]
        fixtures, other = plant_lights(world)
        assert any(light.is_visible() for light in fixtures)
        STATE['fixtures'] = [(light, light.is_visible()) for light in fixtures]
        STATE['other'] = [(light, light.is_visible()) for light in other]
    if step(t, .25):
        look_at(pc,pawn,STATE['panel'])
    if step(t, .48):
        tap(world,pc,'F')
    if step(t, .72):
        assert op.is_circuit_off('P0') == (TOPIC != 'power' or not OLD)
        pc.set_control_rotation(unreal.Rotator(yaw=-127,pitch=-4))
        assert all(light.is_visible()==value for light,value in STATE['other'])
        enabled = sum(light.is_visible() for light,value in STATE['fixtures'])
        assert enabled == (sum(value for light,value in STATE['fixtures']) if TOPIC=='power' and OLD else 0), enabled
    if TOPIC=='power':
        if t>1.40 and 'circuit_seen' not in STATE:
            if not shot(world,pc,'player'):
                return
            look_at(pc,pawn,STATE['panel'])
            STATE['circuit_seen']=t
        if 'circuit_seen' in STATE and t-STATE['circuit_seen']>.21 and 'restored_key' not in STATE:
            tap(world,pc,'F')
            STATE['restored_key']=t
        if 'restored_key' in STATE and t-STATE['restored_key']>.3:
            assert not op.is_circuit_off('P0') and all(light.is_visible()==value for light,value in STATE['fixtures'])
            record(switched_off=not OLD, fixture_count=len(STATE['fixtures']), other_room_unchanged=True, restored=True)
        return
    if step(t, .95):
        tap(world,pc,'N')
    assist = pawn.get_component_by_class(unreal.SpotLightComponent)
    if t>2.2 and 'night_seen' not in STATE:
        assert op.is_night_on()!=OLD and assist.is_visible()!=OLD
        if not shot(world,pc,'player'):
            return
        tap(world,pc,'N')
        STATE['night_seen']=t
    if 'night_seen' in STATE and t-STATE['night_seen']>.3:
        assert not op.is_night_on() and not assist.is_visible() and op.is_circuit_off('P0')
        record(night_altered_view=not OLD, kept_main_lights_off=True, restored_original_view=True, range_cm=round(assist.get_editor_property('attenuation_radius'),1) if not OLD else 0)


def telemetry_cases(world, pc, pawn, op, t):
    if step(t,.10):
        move_to(pawn,(5100,4700,69))
        pc.set_control_rotation(unreal.Rotator(yaw=90))
    if TOPIC == 'tool':
        if step(t,.35): tap(world,pc,'M')
        if step(t,.58): tap(world,pc,'N')
        if step(t,.76):
            assert not op.is_night_on() and op.get_tool_uses()==0
            tap(world,pc,'M')
        if step(t,1.05): tap(world,pc,'N')
        if step(t,1.26):
            assert op.is_night_on()
            tap(world,pc,'N')
        if step(t,1.48):
            assert not op.is_night_on()
            tap(world,pc,'N')
        if t>5.18:
            assert op.get_tool_uses()==(0 if OLD else 2)
            assert op.get_last_tool_uses()==op.get_tool_uses(),(op.get_last_tool_uses(),op.get_tool_uses())
            record(activations=op.get_tool_uses(), first_window=op.get_last_tool_uses(), ignored_preview_press=True)
        return
    if step(t,5.06):
        assert op.get_mean_speed()<.06 and op.get_last_noise()<.02
        record_baseline = 0 if (TOPIC=='speed' and OLD) else 1
        assert op.get_samples()==record_baseline,op.get_samples()
        STATE['idle']=op.get_mean_speed()
        event(world,pc,'LeftShift')
        event(world,pc,'W')
    if step(t,6.34):
        event(world,pc,'W',False)
        event(world,pc,'LeftShift',False)
    if t>10.12:
        detector_on = TOPIC!='speed' or not OLD
        assert op.get_samples()==(2 if detector_on else 0),op.get_samples()
        avg = op.get_mean_speed()
        assert (1.2<avg<3.2) if detector_on else avg==0,avg
        peak=op.get_last_noise()
        if TOPIC=='noise':
            assert (peak==0) if OLD else .56<peak<=.74,peak
        record(idle_m_s=round(STATE['idle'],3), sample_m_s=round(avg,3), samples=op.get_samples(), noise_peak=round(peak,3))


def blackout_case(world, pc, pawn, op, t):
    if step(t, .08):
        move_to(pawn, (3507, 1740, -267))
        STATE['panel'] = get_hook(world, 'P0').get_actor_bounds(False)[0]
        fixtures, other = plant_lights(world)
        STATE['fixtures'] = [(light, light.is_visible()) for light in fixtures]
        STATE['other'] = [(light, light.is_visible()) for light in other]
        assert any(initial for _, initial in STATE['fixtures'])
        pc.set_control_rotation(unreal.Rotator(yaw=-127, pitch=-4))
    if t > 5.10 and 'quiet' not in STATE:
        assert op.get_samples() >= 1 and op.get_last_shot_count() == 0
        assert not op.is_circuit_off('P0') and not op.has_director_cut_power()
        if not shot(world, pc, 'quiet'):
            return
        STATE['quiet'] = t
    for moment in (5.42, 5.86, 6.30):
        if 'quiet' in STATE and step(t, moment):
            tap(world, pc, 'LeftMouseButton')
    if t > 10.28 and 'response' not in STATE:
        assert op.get_last_shot_count() == 3 and op.get_samples() == 2
        assert op.is_circuit_off('P0') != OLD and op.has_director_cut_power() != OLD
        assert all(light.is_visible() == visible for light, visible in STATE['other'])
        assert all(light.is_visible() == (OLD and visible) for light, visible in STATE['fixtures'])
        if not shot(world, pc, 'response_frame'):
            return
        if OLD:
            record(quiet_lit=True, accepted_actions=3, cut=False, changed_other_lights=False)
            return
        STATE['response'] = t
        tap(world, pc, 'N')
    if 'response' not in STATE:
        return
    assist = pawn.get_component_by_class(unreal.SpotLightComponent)
    if t - STATE['response'] > .48 and 'night_verified' not in STATE:
        assert op.is_night_on() and assist.is_visible() and op.is_circuit_off('P0')
        if not shot(world, pc, 'night'):
            return
        STATE['night_verified'] = t
        tap(world, pc, 'N')
        look_at(pc, pawn, STATE['panel'])
    if 'night_verified' in STATE:
        age = t - STATE['night_verified']
        if age > .38 and step(t, 10.75):
            tap(world, pc, 'F')
        if age > .68:
            assert not op.is_night_on() and not assist.is_visible()
            assert not op.is_circuit_off('P0') and op.has_director_cut_power()
            assert all(light.is_visible() == visible for light, visible in STATE['fixtures'])
            if shot(world, pc, 'restored'):
                record(quiet_lit=True, accepted_actions=3, cut=True, changed_other_lights=False,
                       night_view=True, manual_restore=True)


def relocation_case(world, pc, pawn, op, t):
    if step(t, .12):
        assert str(op.get_objective_code()) == 'O1'
        STATE['original'] = op.get_objective()
        move_to(pawn, (900, 330, 92))
        guard = next(actor for actor in unreal.GameplayStatics.get_all_actors_with_tag(world, 'EchoEstateGuard')
                     if str(actor.get_guard_route()) == 'Hall')
        guard.get_controller().stop_movement()
        guard.get_component_by_class(unreal.CharacterMovementComponent).disable_movement()
        guard.set_actor_location(vec((1030, 575, 88)), False, True)
        STATE['target'] = guard
    if step(t, .40):
        camera = unreal.GameplayStatics.get_player_camera_manager(world, 0)
        look = unreal.MathLibrary.find_look_at_rotation(camera.get_camera_location(), STATE['target'].get_actor_location())
        pc.set_control_rotation(look)
    if step(t, .66) or step(t, 1.28):
        tap(world, pc, 'LeftMouseButton')
    if step(t, 1.65):
        assert op.get_hits_recorded() == 2, op.get_hits_recorded()
        assert str(op.get_objective_code()) == 'O1'
    if t > 5.16 and 'move_verified' not in STATE:
        assert op.get_samples() == 1 and op.get_last_shot_count() == 2
        assert str(op.get_objective_code()) == ('O1' if OLD else 'O2')
        assert op.has_director_moved_objective() != OLD
        if OLD:
            assert op.get_objective() == STATE['original']
            record(initial='O1', current='O1', moved=False)
            return
        assert op.get_objective() != STATE['original']
        STATE['move_verified'] = t
        move_to(pawn, (190, 386, 93))
        pawn.set_crouching(True)
    if 'move_verified' not in STATE:
        return
    if step(t, 5.54):
        safe, = unreal.GameplayStatics.get_all_actors_with_tag(world, 'MansionFitting.obj_study.Safe')
        look_at(pc, pawn, safe.get_actor_bounds(False)[0])
    if step(t, 5.77):
        tap(world, pc, 'F')
    if step(t, 6.10):
        assert op.get_phase_code() == 1 and STATE['original'].get_actor_enable_collision()
        pawn.set_crouching(False)
        move_to(pawn, (3262, 2016, -267))
    if step(t, 6.46):
        look_at(pc, pawn, op.get_objective().get_actor_bounds(False)[0])
    if step(t, 6.70):
        tap(world, pc, 'F')
    if t > 7.08:
        assert op.get_phase_code() == 2
        assert str(op.get_objective_code()) == 'O2' and not op.get_objective().get_actor_enable_collision()
        record(initial='O1', current='O2', moved=True, old_rejected=True, new_recovered=True)


def environment_cases(world, pc, pawn, op, t):
    if TOPIC in ('power','night'):
        lighting_cases(world,pc,pawn,op,t)
    elif TOPIC == 'blackout':
        blackout_case(world, pc, pawn, op, t)
    elif TOPIC == 'relocate':
        relocation_case(world, pc, pawn, op, t)
    else:
        telemetry_cases(world,pc,pawn,op,t)


def backup_cases(world, pc, pawn, op, t):
    if step(t,1.78):
        tap(world,pc,'B')
    if step(t,1.99):
        assert str(op.get_exit())==('X1' if TOPIC=='backup' and OLD else 'X5')
        if TOPIC=='shaft':
            tap(world,pc,'B')
    if step(t,2.22):
        final = 'Lift' if not OLD and TOPIC=='shaft' else 'X1' if OLD else 'X5'
        assert str(op.get_exit())==final,str(op.get_exit())
        tap(world,pc,'M')
    if t>2.55 and 'backup_seen' not in STATE:
        assert pc.is_briefing_open()
        if not shot(world,pc,'player'):
            return
        tap(world,pc,'M')
        STATE['backup_seen']=t
    if 'backup_seen' not in STATE:
        return
    local = t-STATE['backup_seen']
    if TOPIC=='backup':
        if step(local,.31):
            move_to(pawn,(5160,1560,-271))
        if step(local,.62): tap(world,pc,'F')
        if local>1.02:
            assert op.get_phase_code()==(2 if OLD else 3)
            record(exit=str(op.get_exit()), alternative_available=not OLD, completed=not OLD)
        return
    ladder, = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.EchoLadder) if a.actor_has_tag('MansionLiftTraversal')]
    lower = ladder.get_editor_property('lower_landing')
    upper = ladder.get_editor_property('upper_landing')
    if step(local,.31):
        move_to(pawn,(lower.x,lower.y,lower.z+93))
    if step(local,.62): tap(world,pc,'F')
    if step(local,.90):
        assert op.get_phase_code()==2 and not op.is_shaft_reached()
        if OLD:
            record(exit=str(op.get_exit()), ladder_steps_verified=False, ended=False)
            return
        move_to(pawn,(upper.x,upper.y,upper.z+93))
        pc.set_control_rotation(unreal.MathLibrary.make_rot_from_x(ladder.get_editor_property('facing')))
    if step(local,1.24): event(world,pc,'S')
    if 1.70<local<5.7:
        if pawn.is_climbing(): STATE['on_ladder']=True
    if op.is_shaft_reached() and 'bottom' not in STATE:
        event(world,pc,'S',False)
        STATE['bottom']=local
    if local>8.4 and 'bottom' not in STATE:
        raise AssertionError(('No lower landing',coords(pawn.get_actor_location()),pawn.is_climbing()))
    if 'bottom' in STATE and local-STATE['bottom']>.33 and 'final_key' not in STATE:
        assert STATE.get('on_ladder') and not pawn.is_climbing()
        assert abs(pawn.get_actor_location().z - lower.z - 93)<10
        tap(world,pc,'F')
        STATE['final_key']=local
    if 'final_key' in STATE and local-STATE['final_key']>.3:
        assert op.get_phase_code()==3, op.get_phase_code()
        record(exit=str(op.get_exit()), ladder_steps_verified=True, ended=True, height_cm=round(upper.z-lower.z))


def complete_drain_loop(world, pc, pawn, op, t):
    """Use real crouched movement on the checked physical path and interact at both ends."""
    if 'walk_index' not in STATE:
        pawn.set_crouching(True)
        tap(world, pc, 'B')
        STATE.update(walk_index=0, last_progress=t, mission=(*MISSION_ROUTE,*reversed(MISSION_ROUTE[:-1])))
    if t < .2:
        return
    assert str(op.get_exit()) == 'X5'
    capsule = pawn.get_component_by_class(unreal.CapsuleComponent)
    assert abs(capsule.get_scaled_capsule_half_height()-58)<.1
    p = pawn.get_actor_location()
    assert -388 < p.z-58 < -329, coords(p)
    index = STATE['walk_index']
    route = STATE['mission']
    if index == len(route):
        if 'end_pressed' not in STATE:
            tap(world, pc, 'F')
            STATE['end_pressed']=t
        elif t-STATE['end_pressed']>.4:
            assert op.get_phase_code()==3 and op.get_elapsed()<40, (op.get_phase_code(),op.get_elapsed())
            assert op.get_last_noise()<.2,op.get_last_noise()
            if PHASE.startswith('quiet'):
                assert op.get_shots_recorded() == 0
                assert not op.has_director_cut_power() and not op.has_director_moved_objective()
            if not shot(world,pc,'player'):
                return
            record(exit=str(op.get_exit()), objective=str(op.get_objective_code()), stops=len(route),
                   duration_s=round(op.get_elapsed(),2), noise=round(op.get_last_noise(),3), finished=True,
                   quiet=PHASE.startswith('quiet'))
        return
    if 'pick_pressed' in STATE and index == len(MISSION_ROUTE)-1:
        if t-STATE['pick_pressed']>.3:
            assert op.get_phase_code()==2, op.get_phase_code()
            STATE.update(walk_index=index+1,last_progress=t)
        return
    x,y = route[index]
    dx,dy = x-p.x,y-p.y
    dist = math.hypot(dx,dy)
    if dist<8 and pawn.get_movement_component().is_moving_on_ground():
        if index == len(MISSION_ROUTE)-1:
            pawn.get_movement_component().stop_movement_immediately()
            look_at(pc,pawn,STATE['document'].get_actor_bounds(False)[0])
            tap(world,pc,'F')
            STATE['pick_pressed']=t
        else:
            STATE.update(walk_index=index+1,last_progress=t)
    else:
        assert t-STATE['last_progress']<6.5,(index, coords(p), (x,y))
        pawn.add_movement_input(vec((dx/dist,dy/dist,0)),min(1.,max(.24,dist/45.)),True)


def all_objectives(world, pc, pawn, op, t):
    code = str(op.get_objective_code())
    approach = {'O1':(190,386,93),'O2':(3262,2016,-267),'O3':(3240,2080,473)}[code]
    item = STATE['document']
    if step(t,.11):
        move_to(pawn,approach)
        if code == 'O1':
            pawn.set_crouching(True)
    if step(t,.42):
        focus = item
        if code == 'O1':
            focus, = unreal.GameplayStatics.get_all_actors_with_tag(world,'MansionFitting.obj_study.Safe')
        look_at(pc,pawn,focus.get_actor_bounds(False)[0])
    if step(t,.63):
        tap(world,pc,'F')
    if t>.97:
        if op.get_phase_code()!=2 or item.get_actor_enable_collision():
            here = pawn.get_actor_location()
            point = item.get_actor_bounds(False)[0]
            view = pawn.get_component_by_class(unreal.CameraComponent).get_world_location()

            def obstacle(origin):
                direct = unreal.SystemLibrary.line_trace_single(world,origin,point,unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                                True,[pawn],unreal.DrawDebugTrace.NONE,True)
                a = direct.to_tuple()[9] if direct else None
                return a.get_actor_label() if a and a!=item else 'clear'

            candidates = []
            for x in (145,175,205,235,265):
                for y in (325,350,375,386,395,420,445):
                    origin = vec((x,y,view.z))
                    if (origin-point).length()<=200 and obstacle(origin)=='clear':
                        candidates.append((x,y))
            raise AssertionError((code,coords(here),coords(view),coords(point),obstacle(view),candidates))
        record(entry=str(op.get_entry()), document=code, picked=True)


def test_topic(world, pc, pawn, elapsed):
    if OLD and TOPIC == 'attack':
        prepare(world, pc, pawn, elapsed)
        baseline_attack(world, pc, pawn, elapsed)
        return
    op = pc.get_echo_operation()
    assert op
    if TOPIC in ('attack', 'service', 'drain'):
        entry_case(world, pc, pawn, op, elapsed)
        return
    if not get_operation_started(world, pc, pawn, op, elapsed):
        return
    t = elapsed - STATE['started']
    if TOPIC == 'loop':
        complete_drain_loop(world,pc,pawn,op,t)
        return
    if TOPIC == 'targets':
        all_objectives(world,pc,pawn,op,t)
        return
    if TOPIC in ('objective','exit','result','backup','shaft'):
        mission_cases(world, pc, pawn, op, t)
    elif TOPIC in ('armor','light','heavy','down','death','shake'):
        player_cases(world, pc, pawn, op, t)
    else:
        environment_cases(world, pc, pawn, op, t)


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
        if world is None:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now < 1.0:
            return
        pawn = unreal.GameplayStatics.get_player_character(world, 0)
        pc = unreal.GameplayStatics.get_player_controller(world, 0)
        assert pawn and pawn.get_class().get_name() == 'EchoTraversalCharacter'
        if not STATE:
            STATE.update(origin=pawn.get_actor_location(), start=now)
        for key in STATE.pop('release', ()):
            event(world, pc, key, False)
        elapsed = now - STATE['start']
        assert elapsed < (46 if TOPIC == 'loop' else 34), str(STATE)[:800]
        test_topic(world, pc, pawn, elapsed)
    except Exception:
        finish(traceback.format_exc())


try:
    if TOPIC in ('blackout', 'relocate') and PHASE != 'release':
        data = unreal.EditorAssetLibrary.load_asset('/Game/EchoProtocol/Game/DA_EchoOperation')
        features = [str(name) for name in data.get_editor_property('features') if str(name) != TOPIC]
        data.set_editor_property('features', features if OLD else features + [TOPIC])
    elif PHASE == 'build':
        runpy.run_path(str(ROOT/'Content/_AutoTest/set_echo_operation.py'))['setup'](TOPIC)
    TOKEN = unreal.register_slate_post_tick_callback(tick)
    LEVEL.editor_request_begin_play()
except Exception:
    (ROOT/'AI/test_runs'/f'echo_game_{LABEL}.json').write_text(json.dumps(
        dict(passed=False, runs=[], error=traceback.format_exc()), indent=2), encoding='utf-8')
    unreal.log_error(traceback.format_exc())
    unreal.SystemLibrary.quit_editor()
