"""Balance window light, pendants and scanned finishes at the front entrance."""
import json
from pathlib import Path
import shutil
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
BACKUP = ROOT / 'AI/backups/foyer-visual-pass/lighting'
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
LIGHTS = {
    'Front hall source 1': (3250, 5100, .77),
    'Front hall source 2': (2200, 4950, .77),
    'Front hall source 3': (5400, 5350, .83),
    'Front hall source 4': (4450, 5100, .83),
    'Study pendant bulb 1': (3600, 4600, .86),
    'Study pendant bulb 2': (3600, 4600, .86),
    'Gallery fixture light 750': (3200, 4750, .9),
    'Gallery fixture light 1050': (3050, 4750, .9),
    'Gallery fixture light 1350': (3200, 4750, .9),
}


def backup(relative):
    original = ROOT / 'Content' / relative
    saved = BACKUP / relative
    saved.parent.mkdir(parents=True, exist_ok=True)
    if not saved.exists():
        shutil.copy2(original, saved)
        assert original.read_bytes() == saved.read_bytes(), relative


def set_surface(name, parameters):
    relative = f'Assets/PolyHaven/MansionRoomFinishes/FrontHall/{name}'
    material = LIB.load_asset(f'/Game/{relative}')
    assert isinstance(material, unreal.MaterialInstanceConstant), name
    available = {str(key) for key in EDIT.get_scalar_parameter_names(material)}
    parameters = {key: value for key, value in parameters.items() if key in available}
    if not parameters:
        return dict(material=name, saved={}, reason='The installed material does not expose these finish controls.')
    backup(f'{relative}.uasset')
    before = {}
    applied = {}
    for parameter, value in parameters.items():
        before[parameter] = EDIT.get_material_instance_scalar_parameter_value(material, parameter)
        EDIT.set_material_instance_scalar_parameter_value(material, parameter, value)
        if abs(EDIT.get_material_instance_scalar_parameter_value(material, parameter) - value) < .001:
            applied[parameter] = value
    if not applied:
        return dict(material=name, saved={}, reason='The inherited finish controls did not accept instance overrides.')
    EDIT.update_material_instance(material)
    assert LIB.save_loaded_asset(material, only_if_is_dirty=False), name
    return dict(material=name, previous=before, saved=applied)


def install():
    backup('Maps/L_EchoProtocol_Mansion_Landscape.umap')
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    lights = {actor.get_actor_label(): actor.get_component_by_class(unreal.RectLightComponent) for actor in actors
              if actor.get_actor_label() in (*LIGHTS, 'RectLight15', 'RectLight16')}
    assert len(lights) == len(LIGHTS) + 2 and all(lights.values()), sorted(lights)
    saved = []
    for label, (lumens, kelvin, specular) in LIGHTS.items():
        light = lights[label]
        before = {key: light.get_editor_property(key) for key in ('intensity', 'temperature', 'specular_scale')}
        values = dict(intensity=float(lumens), temperature=float(kelvin), specular_scale=specular)
        for key, value in values.items():
            light.set_editor_property(key, value)
        saved.append(dict(actor=label, previous=before, saved=values))

    for label in ('RectLight15', 'RectLight16'):
        light = lights[label]
        # Old preview fill, above the finished ceiling and separate from the actual pendants.
        light.set_editor_property('affects_world', False)
        saved.append(dict(actor=label, saved=dict(affects_world=False)))

    surfaces = [
        set_surface('MI_FrontHallFloor', dict(FinishRoughnessMean=.58, FinishRoughnessContrast=.34,
                                             FinishNormalContrast=.43, FinishColorContrast=.40)),
        set_surface('MI_FrontHallWall', dict(FinishRoughnessMean=.86, FinishRoughnessContrast=.22,
                                            FinishNormalContrast=.22, FinishColorContrast=.21)),
    ]
    assert unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)
    result = dict(lights=saved, materials=surfaces)
    (ROOT / 'AI/test_runs/foyer_lighting_repair.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    unreal.log('[FoyerLighting] Saved localized daylight, fixture levels and scanned finishes.')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
