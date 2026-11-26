"""Check lens attachment, step sway, metering and fast-turn blur on the live pawn."""

import json
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
COMMAND = unreal.SystemLibrary.get_command_line()
LABEL = re.search(r'-EchoGameCheck=(\w+)', COMMAND)[1]
TOPIC = LABEL.split('_')[0]
BEFORE = LABEL.endswith('_reference')
CAPTURE = '-EchoCaptureProof' in COMMAND
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector
STATE = {}
RUNS = []
RESTART = False


def finish(error=None):
    (ROOT / f'AI/test_runs/echo_game_{LABEL}.json').write_text(
        json.dumps(dict(passed=not error,runs=RUNS,error=error),indent=2)+'\n',encoding='utf8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def record(**values):
    global RESTART
    RUNS.append(dict(run=len(RUNS)+1,**values))
    if len(RUNS) == 5:
        finish()
    else:
        RESTART = True
        LEVEL.editor_request_end_play()


def capture(world, controller, suffix):
    folder = ROOT / 'AI/references' / f'bodycam-{TOPIC}'
    path = folder / f'{LABEL}_{suffix}.png'
    path.unlink(missing_ok=True)
    unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, str(path), delay=0.25)
    return path


def lens(world, controller, settings, elapsed):
    entries = settings.get_editor_property('weighted_blendables').get_editor_property('array')
    lens_items = [entry for entry in entries if entry.object and entry.object.get_name()=='MI_EchoBodycamLens']
    assert len(lens_items) == (0 if BEFORE else 1)
    if lens_items:
        assert abs(lens_items[0].weight-1)<.001
        strength=unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(lens_items[0].object,'Barrel')
        assert .032 < strength < .042, strength
    else:
        strength=0.0
    if CAPTURE and not RUNS:
        if elapsed > 1.2 and 'shot' not in STATE:
            STATE['shot']=capture(world, controller,'foyer')
        if 'shot' not in STATE or not STATE['shot'].is_file():
            return
    elif elapsed < .45:
        return
    record(player_lens=len(lens_items), barrel=round(strength,4))


def sway(world, pawn, controller, camera, elapsed):
    center = camera.get_world_location().z - pawn.get_actor_location().z
    if 'walking' not in STATE and elapsed > .30:
        assert abs(center-80)<.1
        unreal.SystemLibrary.execute_console_command(world,'Input.+key W',controller)
        STATE.update(walking=True, samples=[])
    if .72 < elapsed < 1.65 and 'walking' in STATE:
        assert pawn.get_velocity().length()>265
        STATE['samples'].append(center)
    if elapsed > 1.65 and 'stopped' not in STATE:
        unreal.SystemLibrary.execute_console_command(world,'Input.-key W',controller)
        samples=STATE['samples']
        assert len(samples)>25, len(samples)
        swing=max(samples)-min(samples)
        assert swing < .05 if BEFORE else 2.1 < swing < 3.1, (min(samples),max(samples))
        STATE.update(stopped=True,swing=round(swing,3))
    if elapsed > 2.40:
        assert abs(center-80)<.1 and pawn.get_velocity().length()<1
        record(walk_peak_to_peak_cm=STATE['swing'],settled_to_cm=round(center,3))


def exposure(world,pawn,controller,settings,elapsed):
    enabled=settings.get_editor_property('override_auto_exposure_method')
    assert enabled != BEFORE
    if enabled:
        assert 'HISTOGRAM' in str(settings.get_editor_property('auto_exposure_method'))
        bright=settings.get_editor_property('auto_exposure_speed_up')
        dark=settings.get_editor_property('auto_exposure_speed_down')
        assert 2.4 < bright < 2.6 and 1.2 < dark < 1.3
        assert settings.get_editor_property('auto_exposure_min_brightness') < settings.get_editor_property('auto_exposure_max_brightness')
    else:
        bright=dark=0.
    if CAPTURE and not RUNS:
        if elapsed > 1.40 and 'light' not in STATE:
            STATE['light']=capture(world,controller,'outside')
        if 'light' not in STATE or not STATE['light'].is_file():
            return
        if 'entered' not in STATE:
            assert pawn.set_actor_location(V(3390,2100,-267),False,True)
            controller.set_control_rotation(unreal.Rotator(pitch=-5,yaw=-137))
            STATE['entered']=elapsed
        elif elapsed-STATE['entered'] > 0.25 and 'early' not in STATE:
            STATE['early']=capture(world,controller,'dark_early')
        elif 'early' in STATE and STATE['early'].is_file() and elapsed-STATE['entered']>3.5 and 'dark' not in STATE:
            STATE['dark']=capture(world,controller,'dark_settled')
        if 'dark' not in STATE or not STATE['dark'].is_file():
            return
    elif elapsed < .60:
        return
    record(camera_metering_active=enabled, bright_rate=bright, dark_rate=dark)


def blur(controller,settings,elapsed):
    enabled=settings.get_editor_property('override_motion_blur_amount')
    assert enabled != BEFORE
    amount=settings.get_editor_property('motion_blur_amount')
    if .20 < elapsed < .62:
        controller.set_control_rotation(unreal.Rotator(yaw=40*(elapsed-.20)))
        if enabled and elapsed>.32:
            assert amount < .008, amount
    elif .62 <= elapsed < 1.02:
        controller.set_control_rotation(unreal.Rotator(yaw=17+520*(elapsed-.62)))
        if elapsed > .72:
            STATE['peak']=max(amount,STATE.get('peak',0.))
    elif elapsed > 1.17:
        if enabled:
            assert .15<STATE['peak']<.17 and amount<.008,(STATE,amount)
        record(camera_blur_active=enabled,rest_amount=round(amount,3),fast_turn_amount=round(STATE['peak'],3))


def tick(_dt):
    global RESTART
    try:
        world = EDITOR.get_game_world()
        if RESTART:
            if world is None:
                STATE.clear()
                RESTART=False
                LEVEL.editor_request_begin_play()
            return
        if not world:
            return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1:
            return
        pawn=unreal.GameplayStatics.get_player_character(world,0)
        assert pawn and pawn.get_class().get_name()=='EchoTraversalCharacter'
        controller=unreal.GameplayStatics.get_player_controller(world,0)
        camera=pawn.get_component_by_class(unreal.CameraComponent)
        settings=camera.get_editor_property('post_process_settings')
        if not STATE:
            starts={'lens':(V(1190,810,93),unreal.Rotator(pitch=-5.6,yaw=-106)),
                    'exposure':(V(950,-620,92),unreal.Rotator(pitch=-4,yaw=90)),
                    'sway':(V(900,200,93),unreal.Rotator(yaw=90)),
                    'blur':(V(900,200,93),unreal.Rotator())}
            location,rotation=starts[TOPIC]
            assert pawn.set_actor_location(location,False,True)
            controller.set_control_rotation(rotation)
            STATE['start']=now
            return
        elapsed=now-STATE['start']
        assert elapsed<20,STATE
        if TOPIC=='lens':
            lens(world,controller,settings,elapsed)
        elif TOPIC=='sway':
            sway(world,pawn,controller,camera,elapsed)
        elif TOPIC=='exposure':
            exposure(world,pawn,controller,settings,elapsed)
        else:
            blur(controller,settings,elapsed)
    except Exception:
        finish(traceback.format_exc())


TOKEN=unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
