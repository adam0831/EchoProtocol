"""Import and measure the public provider meshes selected for Echowell."""
import json
from pathlib import Path

import unreal

root=Path(unreal.Paths.project_dir())
source=root/'SourceArt/PolyHaven/AssetRecovery'
library=unreal.EditorAssetLibrary
tools=unreal.AssetToolsHelpers.get_asset_tools()
sources=json.loads((source/'sources.json').read_text(encoding='utf-8'))
result=[]
for row in sources:
    key=row['key']
    folder='/Game/Assets/PolyHaven/Props/'+key
    assert row['license']=='CC0-1.0' and row['url']==f'https://polyhaven.com/a/{key}'
    input_file=source/row['filename']
    try:
        if not library.does_directory_exist(folder) or not library.list_assets(folder,recursive=True):
            task=unreal.AssetImportTask()
            task.filename=str(input_file)
            task.destination_path=folder
            task.automated=True
            task.save=True
            tools.import_asset_tasks([task])
        meshes=[]
        for path in library.list_assets(folder,recursive=True):
            asset=library.load_asset(path)
            if not isinstance(asset,(unreal.StaticMesh,unreal.MaterialInterface,unreal.Texture)):
                continue
            library.set_metadata_tag(asset,'AI_Source',row['url'])
            library.set_metadata_tag(asset,'AI_License',row['license'])
            if not library.save_loaded_asset(asset):
                raise RuntimeError(f'Could not save provenance for {path}')
            if isinstance(asset,unreal.StaticMesh):
                b=asset.get_bounding_box()
                meshes.append(dict(path=asset.get_path_name(),name=asset.get_name(),
                    minimum=[b.min.x,b.min.y,b.min.z],maximum=[b.max.x,b.max.y,b.max.z],
                    triangles_lod0=asset.get_num_triangles(0)))
        if not meshes:
            raise ValueError('The imported package has no Static Mesh')
        result.append(dict(row,meshes=meshes))
    except Exception as error:
        result.append(dict(row,issue=str(error)))
        unreal.log_warning(f'[RecoveryStage] {key}: {error}')
    else:
        unreal.log(f'[RecoveryStage] Measured {key}: {len(meshes)} native mesh variants')

(root/'AI/asset_recovery_measurements.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
unreal.log(f"[RecoveryStage] Finished measuring {sum('meshes' in row for row in result)} source groups")
unreal.SystemLibrary.quit_editor()
