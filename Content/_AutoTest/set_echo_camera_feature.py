"""Enable one previously tested-ready camera feature on the player tuning asset."""

import re

import unreal


try:
    feature = re.search(r'-EchoCameraFeature=(lens|sway|exposure|blur)', unreal.SystemLibrary.get_command_line())[1]
    library = unreal.EditorAssetLibrary
    asset = library.load_asset('/Game/EchoProtocol/Game/DA_EchoMovement')
    assert isinstance(asset, unreal.EchoMovementTuning)
    if feature == 'lens':
        parent = library.load_asset('/Game/Assets/Surfaces/M_PP_Bodycam')
        assert parent and parent.get_editor_property('material_domain') == unreal.MaterialDomain.MD_POST_PROCESS
        folder = '/Game/EchoProtocol/Game'
        name = 'MI_EchoBodycamLens'
        edit = unreal.MaterialEditingLibrary
        instance = library.load_asset(f'{folder}/{name}') if library.does_asset_exist(f'{folder}/{name}') else (
            unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.MaterialInstanceConstant,
                                                                  unreal.MaterialInstanceConstantFactoryNew()))
        assert instance
        edit.set_material_instance_parent(instance, parent)
        for key, value in {'Barrel':.036,'EdgeAberration':.0007,'Vignette':.10,'Noise':.006,'Sharpen':.10,'Softness':.17}.items():
            edit.set_material_instance_scalar_parameter_value(instance, key, value)
        edit.update_material_instance(instance)
        assert library.save_loaded_asset(instance, only_if_is_dirty=False)
        asset.set_editor_property('bodycam_lens', instance)
    else:
        prop = {'sway':'enable_walk_sway','exposure':'enable_exposure','blur':'enable_turn_blur'}[feature]
        asset.set_editor_property(prop, True)
    assert library.save_loaded_asset(asset, only_if_is_dirty=False)
    unreal.log(f'[EchoCamera] Saved {feature}')
finally:
    unreal.SystemLibrary.quit_editor()
