"""Create an allied uniform variant without changing the guard's licensed atlas."""
import traceback
import unreal

lib = unreal.EditorAssetLibrary
edit = unreal.MaterialEditingLibrary
folder = '/Game/Assets/Sketchfab/EstateGuard'
path = f'{folder}/MI_EstateTeammate'

try:
    base = lib.load_asset(f'{folder}/M_EstateGuardMasked')
    uniform_path = f'{folder}/M_EstateTeammate'
    uniform = lib.load_asset(uniform_path) if lib.does_asset_exist(uniform_path) else lib.duplicate_asset(base.get_path_name(), uniform_path)
    atlas = edit.get_material_property_input_node(uniform, unreal.MaterialProperty.MP_OPACITY_MASK)
    assert isinstance(atlas, unreal.MaterialExpressionTextureSampleParameter2D)
    color = edit.get_material_property_input_node(uniform, unreal.MaterialProperty.MP_BASE_COLOR)
    if color == atlas:
        # Keep the source atlas detail and darken it to a cooler shade.
        shade = edit.create_material_expression(uniform, unreal.MaterialExpressionMultiply, -35, 0)
        tint = edit.create_material_expression(uniform, unreal.MaterialExpressionVectorParameter, -455, -210)
        tint.set_editor_property('parameter_name', 'UniformTint')
        tint.set_editor_property('default_value', unreal.LinearColor(.54, .78, 1.14, 1.0))
        assert edit.connect_material_expressions(atlas, 'RGB', shade, 'A')
        assert edit.connect_material_expressions(tint, '', shade, 'B')
        assert edit.connect_material_property(shade, '', unreal.MaterialProperty.MP_BASE_COLOR)
        edit.recompile_material(uniform)
    material = lib.load_asset(path) if lib.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        'MI_EstateTeammate', folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    edit.set_material_instance_parent(material, uniform)
    edit.update_material_instance(material)
    for asset in (uniform, material):
        for key in ('AI_Source', 'AI_License', 'AI_Creator'):
            value = lib.get_metadata_tag(base, key)
            if value:
                lib.set_metadata_tag(asset, key, value)
        lib.set_metadata_tag(asset, 'AI_Desc', '隊友制服配色，沿用已授權的角色貼圖')
        assert lib.save_loaded_asset(asset, False)
    unreal.log('[EchoSquad] Saved teammate uniform')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
