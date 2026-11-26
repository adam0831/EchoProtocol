"""Keep the rejected fall clip with project tests after checking package references."""
import traceback
import unreal

try:
    lib = unreal.EditorAssetLibrary
    source = '/Game/Assets/Sketchfab/EstateGuard/Response/AN_EstateGuard_Fall'
    target = '/Game/_AutoTest/GuardFallStudy/AN_EstateGuard_Fall'
    if not lib.does_asset_exist(target):
        refs = lib.find_package_referencers_for_asset(source, load_assets_to_confirm=True)
        assert not refs, refs
        assert lib.rename_asset(source,target)
    unreal.log('[EchoGuard] Kept the unused fall prototype with the tests.')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
