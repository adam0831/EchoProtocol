"""Create the editable Windows movement defaults once the native class is compiled."""

import unreal


try:
    folder = '/Game/EchoProtocol/Game'
    name = 'DA_EchoMovement'
    library = unreal.EditorAssetLibrary
    if library.does_asset_exist(f'{folder}/{name}'):
        asset = library.load_asset(f'{folder}/{name}')
    else:
        factory = unreal.DataAssetFactory()
        factory.set_editor_property('data_asset_class', unreal.EchoMovementTuning)
        asset = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.EchoMovementTuning, factory)
        if not asset:
            raise RuntimeError('Could not create the movement data asset.')
        if not library.save_loaded_asset(asset):
            raise RuntimeError('Could not save the movement data asset.')
    assert isinstance(asset, unreal.EchoMovementTuning)
    unreal.log(f'[EchoMovement] Ready {asset.get_path_name()}')
finally:
    unreal.SystemLibrary.quit_editor()
