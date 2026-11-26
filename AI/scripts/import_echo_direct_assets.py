"""Import sourced facility models, then record their LOD0 dimensions and provenance."""
import json
import runpy
from pathlib import Path
import unreal

root = Path(unreal.Paths.project_dir())
lib = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
dest = "/Game/Assets/PolyHaven"
sources = {
    "classic_laptop": "Arrangemonk",
    "drawer_cabinet": "Ulan Cabanilla",
    "small_lpg_tank": "Ulan Cabanilla",
    "metal_office_desk": "Ulan Cabanilla",
    "mounted_fluorescent_lights": "Ulan Cabanilla",
    "portable_generator": "James Ray Cock",
    "exterior_aircon_unit": "Monsta3D",
    "security_camera_01": "Alexander Otterbeck and Yann Kervran",
}
records = []
for source, author in sources.items():
    folder = f"{dest}/Props/{source}"
    orig = root / "SourceArt/PolyHaven/Models" / source / f"{source}_1k.gltf"
    if not orig.is_file():
        continue
    if not lib.does_directory_exist(folder) or not lib.list_assets(folder, recursive=True):
        task = unreal.AssetImportTask()
        task.filename = str(orig)
        task.destination_path = folder
        task.automated = True
        task.replace_existing = False
        task.save = True
        tools.import_asset_tasks([task])
    for path in lib.list_assets(folder, recursive=True):
        asset = lib.load_asset(path)
        lib.set_metadata_tag(asset, "AI_Source", f"https://polyhaven.com/a/{source}")
        lib.set_metadata_tag(asset, "AI_License", "CC0-1.0")
        lib.set_metadata_tag(asset, "AI_Desc", f"{source} by {author}")
        if asset.get_name() and not lib.save_loaded_asset(asset):
            unreal.log_warning(f"[EchoDirect] Existing asset metadata could not be resaved: {path}")
        if isinstance(asset, unreal.StaticMesh):
            bounds = asset.get_bounding_box()
            size = bounds.max-bounds.min
            records.append(dict(id=source, path=asset.get_path_name(), credit=author, license="CC0-1.0",
                                dimensions_cm=[size.x,size.y,size.z], triangles=asset.get_num_triangles(0)))
(root / "AI/echo_direct_assets.json").write_text(json.dumps(records, indent=2)+"\n", encoding="utf-8")
runpy.run_path(str(root / "AI/export_asset_manifest.py"), run_name="__main__")
unreal.log(f"[EchoDirect] Imported and measured {len(records)} meshes")
unreal.SystemLibrary.quit_editor()


