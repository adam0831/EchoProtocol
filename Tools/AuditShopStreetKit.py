import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir()).resolve()
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert levels.load_level('/Game/Maps/L_Xinyi_ShopStreet')
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
manifest_path=root/'AI'/'asset_manifest.json'
manifest=json.loads(manifest_path.read_text(encoding='utf-8-sig'))
rows={row['path']:row for row in manifest['assets']}
for path in unreal.EditorAssetLibrary.list_assets('/Game/Blockout',True,False):
    mesh=unreal.load_asset(path)
    if isinstance(mesh,unreal.StaticMesh) and mesh.get_name().startswith('SM_BO_'):
        b=mesh.get_bounding_box()
        size=b.max-b.min
        unreal.log(f'[ShopBounds] {mesh.get_name()} {b.min} {b.max}')
        rows[mesh.get_path_name()]=dict(id=mesh.get_name(),path=mesh.get_path_name(),
            tags=['blockout'],desc=mesh.get_name(),size_cm=[round(size.x,2),round(size.y,2),round(size.z,2)],
            source='BlockoutStarterKit')
manifest['assets']=list(rows.values())
manifest['count']=len(rows)
manifest_path.write_text(json.dumps(manifest,indent=2),encoding='utf-8')
