"""Enable the verified estate guard behavior in its shipping settings."""
import traceback
import re
import unreal

try:
    lib = unreal.EditorAssetLibrary
    data = lib.load_asset('/Game/EchoProtocol/Game/DA_EchoGuardSettings')
    flags = [str(flag) for flag in data.get_editor_property('features')]
    match = re.search(r'-EchoGuardInstall=(fight|defeat)', unreal.SystemLibrary.get_command_line())
    feature = match[1] if match else 'fight'
    if feature not in flags:
        data.set_editor_property('features', flags+[feature])
    assert lib.save_loaded_asset(data, False)
    unreal.log(f'[EchoGuard] Saved the {feature} setting.')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
