"""Keep the existing finish textures and limit mirror-like highlights on the sidearm."""
from pathlib import Path
import shutil
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
RELATIVE = 'Assets/Sketchfab/KestrelSidearm/KestrelSidearm/Materials/talon'
PROP = unreal.MaterialProperty.MP_ROUGHNESS


try:
    finish = LIB.load_asset(f'/Game/{RELATIVE}')
    assert isinstance(finish, (unreal.Material, unreal.MaterialInstanceConstant)), finish
    original = ROOT / 'Content' / (RELATIVE + '.uasset')
    backup = ROOT / 'AI/backups/foyer-visual-pass/glare/talon.uasset'
    backup.parent.mkdir(parents=True, exist_ok=True)
    if not backup.exists():
        shutil.copy2(original, backup)
        assert original.read_bytes() == backup.read_bytes()
    inherited = []
    source = finish
    while isinstance(source, unreal.MaterialInstanceConstant):
        source = source.get_editor_property('parent')
        if isinstance(source, unreal.MaterialInstanceConstant):
            inherited.append(source)
    assert isinstance(source, unreal.Material), source
    folder = '/Game/Assets/Sketchfab/KestrelSidearm/KestrelSidearm/Materials'
    if source != finish:
        package = f'{folder}/M_KestrelFinish'
        base = LIB.load_asset(package) if LIB.does_asset_exist(package) else LIB.duplicate_asset(source.get_path_name(), package)
        assert isinstance(base, unreal.Material), base
    else:
        base = source
    if 'ViewmodelRoughnessFloor' not in {str(name) for name in EDIT.get_scalar_parameter_names(base)}:
        original_roughness = EDIT.get_material_property_input_node(base, PROP)
        channel = EDIT.get_material_property_input_node_output_name(base, PROP)
        assert original_roughness, 'The original material has no connected roughness input.'
        parameter = EDIT.create_material_expression(base, unreal.MaterialExpressionScalarParameter, -370, 500)
        parameter.set_editor_property('parameter_name', 'ViewmodelRoughnessFloor')
        parameter.set_editor_property('default_value', .48)
        limit = EDIT.create_material_expression(base, unreal.MaterialExpressionMax, -110, 470)
        assert EDIT.connect_material_expressions(original_roughness, channel, limit, 'A')
        assert EDIT.connect_material_expressions(parameter, '', limit, 'B')
        assert EDIT.connect_material_property(limit, '', PROP)
        EDIT.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH, True)
        LIB.set_metadata_tag(base, 'AI_Desc', 'Local copy of the imported PBR parent with a minimum roughness. Source maps kept.')
        EDIT.recompile_material(base)
        assert LIB.save_loaded_asset(base, only_if_is_dirty=False)
    if base != finish:
        textures = {str(name): EDIT.get_material_instance_texture_parameter_value(finish, str(name))
                    for name in EDIT.get_texture_parameter_names(finish)}
        parent = base
        for i, imported_defaults in enumerate(reversed(inherited), 1):
            package = f'{folder}/MI_KestrelFinishDefaults_{i}'
            defaults = LIB.load_asset(package) if LIB.does_asset_exist(package) else LIB.duplicate_asset(
                imported_defaults.get_path_name(), package)
            assert isinstance(defaults, unreal.MaterialInstanceConstant), defaults
            EDIT.set_material_instance_parent(defaults, parent)
            EDIT.update_material_instance(defaults)
            assert LIB.save_loaded_asset(defaults, only_if_is_dirty=False)
            parent = defaults
        EDIT.set_material_instance_parent(finish, parent)
        EDIT.update_material_instance(finish)
        assert all(EDIT.get_material_instance_texture_parameter_value(finish, name) == texture
                   for name, texture in textures.items()), 'The material lost an imported texture.'
        assert LIB.save_loaded_asset(finish, only_if_is_dirty=False)
    unreal.log('[FoyerGlare] Saved the new roughness floor on the sidearm.')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
