"""Exercise the Windows renderer and inspect the real materials in the estate."""

from pathlib import Path
import json
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
COMMAND = unreal.SystemLibrary.get_command_line()
TOPIC, PHASE = re.search(r'-EchoGameCheck=visual_(\w+)_(reference|build|compare|install)', COMMAND).groups()
BASELINE = PHASE == 'reference'
RENDER = '-EchoCaptureProof' in COMMAND
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector
FOLDER = ROOT / 'AI/references' / f'visual-{TOPIC}'
CV = 'r.Lumen.TranslucencyReflections.FrontLayer.EnableForProject'
DETAILS = {
    'metal': ('BasementGym/MI_BasementGymWeightSteel', .32),
    'stone': ('FrontHall/MI_FrontHallFloor', .40),
}
POSES = {
    'bounce': ((1190, 810, 93), (-5.6, -106)),
    'glass': ((1295, -493, 92), (1.0, 109)),
    'metal': ((1490, 1515, -267), (-17.6, 139.3)),
    'stone': ((970, 237, 93), (-57, 105)),
}
RUNS = []
STATE = {}
RESTART = False


def detail_material():
    relative, strength = DETAILS[TOPIC]
    material = unreal.load_asset(f'/Game/Assets/PolyHaven/MansionRoomFinishes/{relative}.{relative.split("/")[-1]}')
    assert isinstance(material, unreal.MaterialInstanceConstant), relative
    return material, strength


def install():
    try:
        material, strength = detail_material()
        EDIT.set_material_instance_scalar_parameter_value(material, 'FinishNormalContrast', strength)
        assert abs(EDIT.get_material_instance_scalar_parameter_value(material, 'FinishNormalContrast')-strength) < .001
        EDIT.update_material_instance(material)
        assert LIB.save_loaded_asset(material, False)
        unreal.log(f'[EchoVisual] Saved {TOPIC} detail')
    except Exception:
        unreal.log_error(traceback.format_exc())
    finally:
        unreal.SystemLibrary.quit_editor()


def finish(error=None):
    path = ROOT / 'AI/test_runs' / f'echo_game_visual_{TOPIC}_{PHASE}.json'
    path.write_text(json.dumps(dict(passed=error is None, runs=RUNS, error=error), indent=2)+'\n', encoding='utf-8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def record(result):
    global RESTART
    RUNS.append(dict(run=len(RUNS)+1, **result))
    if len(RUNS) == 5:
        finish()
    else:
        RESTART = True
        LEVEL.editor_request_end_play()


def verify(world):
    cvar = unreal.SystemLibrary.get_console_variable_int_value
    if TOPIC == 'bounce':
        assert cvar('r.DynamicGlobalIlluminationMethod') == 1
        bounce = cvar('r.Lumen.DiffuseIndirect.Allow')
        assert bounce == int(not BASELINE), bounce
        return dict(lumen_method=1, diffuse_bounce=bounce)
    if TOPIC == 'glass':
        assert cvar('r.ReflectionMethod') == 1
        front = cvar(CV)
        assert front == int(not BASELINE), front
        panes = unreal.load_asset('/Game/EchoProtocol/Mansion/Pilot/M_PilotClearGlass.M_PilotClearGlass')
        assert panes, 'The glazing material could not be loaded'
        translucency = str(panes.get_editor_property('blend_mode'))
        assert 'TRANSLUCENT' in translucency, translucency
        return dict(lumen_method=1, front_layer=front, pane_blend='Translucent')
    material, target = detail_material()
    strength = EDIT.get_material_instance_scalar_parameter_value(material, 'FinishNormalContrast')
    assert abs(strength-target) > .005 if BASELINE else abs(strength-target) < .005, strength
    used = set()
    for actor in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor):
        component = actor.static_mesh_component
        if component and material in component.get_materials():
            used.add(actor.get_actor_label())
    assert used, material.get_path_name()
    return dict(normal_detail=round(strength, 3), material=material.get_name(), actors=len(used), example=sorted(used)[0])


def tick(_delta):
    global RESTART
    try:
        world = EDITOR.get_game_world()
        if RESTART:
            if not world:
                STATE.clear()
                RESTART = False
                LEVEL.editor_request_begin_play()
            return
        if not world:
            return
        elapsed = unreal.GameplayStatics.get_time_seconds(world)
        if elapsed < .8:
            return
        pawn = unreal.GameplayStatics.get_player_character(world, 0)
        assert pawn and pawn.get_class().get_name() == 'EchoTraversalCharacter'
        controller = unreal.GameplayStatics.get_player_controller(world, 0)
        if not STATE:
            location, (pitch, yaw) = POSES[TOPIC]
            assert pawn.set_actor_location(V(*location), False, True)
            controller.set_control_rotation(unreal.Rotator(pitch=pitch, yaw=yaw))
            if TOPIC == 'bounce':
                unreal.SystemLibrary.execute_console_command(world, f'r.Lumen.DiffuseIndirect.Allow {int(not BASELINE)}', controller)
            STATE['start'] = elapsed
        assert elapsed - STATE['start'] < 30, STATE
        if elapsed - STATE['start'] < (2.5 if RENDER and not RUNS else .35):
            return
        if RENDER and not RUNS:
            if 'shot' not in STATE:
                path = FOLDER / f'{PHASE}_player.png'
                path.unlink(missing_ok=True)
                unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, str(path), delay=.25)
                STATE['shot'] = path
                return
            if not STATE['shot'].is_file():
                return
        record(verify(world))
    except Exception:
        finish(traceback.format_exc())


if PHASE == 'install':
    install()
else:
    TOKEN = unreal.register_slate_post_tick_callback(tick)
    LEVEL.editor_request_begin_play()
