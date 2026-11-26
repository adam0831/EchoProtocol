"""Save the guard material's shader usage for standalone Windows play."""
import traceback

import unreal


ASSET = "/Game/Assets/Sketchfab/EstateGuard/M_EstateGuardMasked"
USAGE = "used_with_skeletal_mesh"

try:
    material = unreal.EditorAssetLibrary.load_asset(ASSET)
    if not isinstance(material, unreal.Material):
        raise RuntimeError(f"Guard material is missing at {ASSET}")
    if not material.get_editor_property(USAGE):
        material.set_editor_property(USAGE, True)
        unreal.MaterialEditingLibrary.recompile_material(material)
        if not unreal.EditorAssetLibrary.save_loaded_asset(material, only_if_is_dirty=False):
            raise RuntimeError("Could not save the guard material.")
    unreal.log("[WindowsGuardMaterial] Skeletal mesh usage saved.")
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
