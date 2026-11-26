"""Import provider terrain candidates at native size and record their collision extents."""

import json
import runpy
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
SOURCE = ROOT/'SourceArt/PolyHaven/MansionGround'
KEYS = ('rock_face_01','rock_face_02','coast_line_02','coast_rocks_01','coastal_cliff_02')


def main():
    base = runpy.run_path(str(AI/'scripts/upgrade_mansion_drainside.py'))
    library = unreal.EditorAssetLibrary
    results = {}
    for row in json.loads((SOURCE/'sources.json').read_text(encoding='utf-8')):
        if row['key'] not in KEYS:
            continue
        imported = base['import_assets'](row, SOURCE, '/Game/Assets/PolyHaven/MansionGround')
        mesh, = [obj for obj in imported if isinstance(obj,unreal.StaticMesh)]
        original = mesh.get_name()
        if not original.startswith('SM_'):
            target = mesh.get_path_name().rsplit('/',1)[0]+'/SM_'+original
            assert library.rename_loaded_asset(mesh,target), target
        bounds = mesh.get_bounding_box()
        size = bounds.max-bounds.min
        body = mesh.get_editor_property('body_setup')
        body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assert mesh.get_num_triangles(0)>12 and library.save_loaded_asset(mesh)
        results[row['key']] = dict(path=mesh.get_path_name(),source=row['url'],license=row['license'],
                                   authors=row['authors'],size_cm=[round(n,2) for n in (size.x,size.y,size.z)],
                                   bounds_cm=[[x.x,x.y,x.z] for x in (bounds.min,bounds.max)])
    assert set(results)==set(KEYS)
    (AI/'mansion_ground_candidates.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    unreal.log('[MansionGround] Imported five untouched native scans.')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
