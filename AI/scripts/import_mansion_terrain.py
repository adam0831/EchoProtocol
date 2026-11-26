"""Import the original provider GLTF studies and export their actual Unreal bounds."""
import json
import runpy
from pathlib import Path

import unreal

PROJECT = Path(unreal.Paths.project_dir())
SOURCE = PROJECT / 'SourceArt/PolyHaven/MansionTerrain'
AI = PROJECT / 'AI'
LIB = unreal.EditorAssetLibrary
TOOL = unreal.AssetToolsHelpers.get_asset_tools()


def run():
    source_rows = json.loads((SOURCE/'sources.json').read_text(encoding='utf-8'))
    report = []
    for item in source_rows:
        folder = '/Game/Assets/PolyHaven/MansionTerrain/' + item['key']
        assets = LIB.list_assets(folder,recursive=True) if LIB.does_directory_exist(folder) else []
        if not assets:
            task = unreal.AssetImportTask()
            task.filename = str(SOURCE/item['filename'])
            task.destination_path = folder
            task.automated = True
            task.save = True
            TOOL.import_asset_tasks([task])
            assets = LIB.list_assets(folder,recursive=True)
        meshes = []
        for path in assets:
            asset = LIB.load_asset(path)
            if not isinstance(asset,(unreal.StaticMesh,unreal.MaterialInterface,unreal.Texture)):
                continue
            LIB.set_metadata_tag(asset,'AI_Source',item['url'])
            LIB.set_metadata_tag(asset,'AI_License',item['license'])
            LIB.set_metadata_tag(asset,'AI_Tags','mansion site, terrain, rock bank')
            assert LIB.save_loaded_asset(asset)
            if isinstance(asset,unreal.StaticMesh):
                bounds = asset.get_bounding_box()
                meshes.append(dict(path=asset.get_path_name(),name=asset.get_name(),
                                   min_cm=[bounds.min.x,bounds.min.y,bounds.min.z],
                                   max_cm=[bounds.max.x,bounds.max.y,bounds.max.z],
                                   triangles=asset.get_num_triangles(0)))
        assert meshes, f"No static mesh in {item['key']}"
        report.append(dict(item,meshes=meshes))
    (AI/'mansion_terrain_measurements.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    unreal.log(f'[MansionTerrain] Imported and measured {len(report)} original scans.')


try:
    run()
finally:
    unreal.SystemLibrary.quit_editor()
