"""Reduce overlapping fixture shadows and move large opaque architecture into Nanite."""
import json
import re
import shutil
import traceback
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
BACKUP = ROOT / 'AI/backups/foyer-visual-pass/shadows'
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
USAGE = unreal.MaterialUsage.MATUSAGE_NANITE


def backup(path):
    folder = ROOT / 'Content'
    source = folder / path
    destination = BACKUP / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        shutil.copy2(source, destination)
        assert source.read_bytes() == destination.read_bytes(), str(path)


def asset_file(asset):
    return asset.get_path_name().removeprefix('/Game/').split('.', 1)[0] + '.uasset'


def make_nanite_compatible(material):
    if EDIT.has_material_usage(material, USAGE):
        return
    backup(asset_file(material))
    if isinstance(material, unreal.MaterialInstanceConstant):
        EDIT.set_material_usage_override(material, USAGE, True, True)
    else:
        EDIT.set_base_material_usage(material, USAGE, True)
    assert EDIT.has_material_usage(material, USAGE)
    assert LIB.save_loaded_asset(material, only_if_is_dirty=False), material.get_path_name()


def opaque_architecture(row):
    if not row['mesh'].startswith('/Game/EchoProtocol/Mansion/'):
        return False
    if max(row['extent'][:2]) < 410:
        return False
    mesh = LIB.load_asset(row['mesh'])
    materials = [slot.get_editor_property('material_interface') for slot in mesh.get_editor_property('static_materials')]
    for material in materials:
        if not isinstance(material, (unreal.Material, unreal.MaterialInstanceConstant)):
            return False
        while isinstance(material, unreal.MaterialInstanceConstant):
            overrides = material.get_editor_property('base_property_overrides')
            if overrides.get_editor_property('override_blend_mode'):
                if overrides.get_editor_property('blend_mode') != unreal.BlendMode.BLEND_OPAQUE:
                    return False
            material = material.get_editor_property('parent')
        if not isinstance(material, unreal.Material) or material.get_editor_property('blend_mode') != unreal.BlendMode.BLEND_OPAQUE:
            return False
    return True


def install():
    backup('Maps/L_EchoProtocol_Mansion_Landscape.umap')
    survey = json.loads((ROOT / 'AI/test_runs/foyer_rendering_survey.json').read_text(encoding='utf-8'))
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    limit_lights = []
    adjusted = []
    for actor in actors:
        label = actor.get_actor_label()
        rect = actor.get_component_by_class(unreal.RectLightComponent)
        if not rect:
            continue
        radius = rect.get_editor_property('attenuation_radius')
        if re.fullmatch(r'RectLight\d*', label):
            rect.set_editor_property('cast_shadows', False)
            adjusted.append(dict(actor=label, effect='Existing fill no longer draws a separate shadow map'))
            continue
        limit = 760 if label in ('Front hall source 3', 'Front hall source 4') else 500
        if radius > limit:
            limit_lights.append((rect, radius, limit))
            adjusted.append(dict(actor=label, before_cm=radius, after_cm=limit))
    for light, _, limit in limit_lights:
        light.set_editor_property('attenuation_radius', float(limit))

    converted = []
    tried = set()
    for row in survey['non_nanite_casters']:
        path = row['mesh']
        if path in tried:
            continue
        tried.add(path)
        if not opaque_architecture(row):
            continue
        mesh = LIB.load_asset(path)
        settings = editor.get_nanite_settings(mesh)
        if settings.get_editor_property('enabled'):
            continue
        backup(asset_file(mesh))
        for slot in mesh.get_editor_property('static_materials'):
            make_nanite_compatible(slot.get_editor_property('material_interface'))
        collision = mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')
        settings.set_editor_property('enabled', True)
        settings.set_editor_property('fallback_target', unreal.NaniteFallbackTarget.PERCENT_TRIANGLES)
        settings.set_editor_property('fallback_percent_triangles', 1.0)
        settings.set_editor_property('fallback_relative_error', 0.0)
        editor.set_nanite_settings(mesh, settings)
        assert editor.get_nanite_settings(mesh).get_editor_property('enabled'), path
        assert collision == mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag'), path
        assert LIB.save_loaded_asset(mesh, only_if_is_dirty=False), path
        converted.append(path)

    assert converted and adjusted
    assert unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)
    result = dict(lights=adjusted, nanite_architecture=converted)
    (ROOT / 'AI/test_runs/foyer_shadow_repair.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    unreal.log(f'[FoyerShadows] Saved {len(adjusted)} light changes and {len(converted)} opaque meshes.')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
