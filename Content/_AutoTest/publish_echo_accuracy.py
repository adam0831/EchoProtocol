import traceback

import unreal


try:
    asset = unreal.EditorAssetLibrary.load_asset('/Game/EchoProtocol/Game/DA_EchoOperation')
    assert isinstance(asset, unreal.EchoOperationData)
    features = [str(value) for value in asset.get_editor_property('features')]
    if 'accuracy' not in features:
        asset.set_editor_property('features', features + ['accuracy'])
        assert unreal.EditorAssetLibrary.save_loaded_asset(asset, only_if_is_dirty=False)
    unreal.log('[EchoAccuracy] Saved the mission accuracy setting.')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
