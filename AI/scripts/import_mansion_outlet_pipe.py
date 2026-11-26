"""Import the two approved, original-scale round outlet sections."""
import hashlib
import json
import math
import runpy
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
SOURCE = ROOT/'SourceArt/PolyHaven/MansionOutlet'
TARGET = '/Game/Assets/PolyHaven/MansionOutlet'
LIBRARY = unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
NAME_BY_SECTION = {
    'modular_airduct_circular_triple':'SM_MansionOutlet_Triple',
    'modular_airduct_circular_double':'SM_MansionOutlet_Double',
}


def main():
    folder = SOURCE/'modular_airduct_circular_01'
    spec = json.loads((folder/'outlet_source.json').read_text(encoding='utf-8'))
    assert spec['license']=='CC0-1.0' and 'Riley' in ' '.join(spec['authors'])
    for file in spec['files']:
        raw = SOURCE/file['file']
        with raw.open('rb') as content:
            assert hashlib.file_digest(content,'md5').hexdigest()==file['md5']
        assert raw.stat().st_size==file['size']
    if not LIBRARY.does_directory_exist(TARGET):
        task = unreal.AssetImportTask()
        task.filename = str(folder/spec['selection'])
        task.destination_path = TARGET
        task.automated = True
        task.save = True
        TOOLS.import_asset_tasks([task])
    native = json.loads((SOURCE/'pipe_measurements.json').read_text(encoding='utf-8'))
    pipe = {row['node']:row for row in native if row['key']==spec['key']}
    assets = [LIBRARY.load_asset(path) for path in LIBRARY.list_assets(TARGET,recursive=True)]
    parts = {}
    for asset in assets:
        if isinstance(asset,(unreal.StaticMesh,unreal.MaterialInterface,unreal.Texture)):
            name = asset.get_name()
            LIBRARY.set_metadata_tag(asset,'AI_Source',spec['url'])
            LIBRARY.set_metadata_tag(asset,'AI_License',spec['license'])
            LIBRARY.set_metadata_tag(asset,'AI_Tags','mansion, round galvanized steel, outlet liner')
            if isinstance(asset,unreal.StaticMesh):
                original = next(key for key,val in NAME_BY_SECTION.items() if name in (key,val))
                expected = pipe[original]
                box = asset.get_bounding_box()
                delta = box.max-box.min
                dims = [delta.x,delta.y,delta.z]
                assert max(dims)>90 and abs(max(dims)-expected['length_cm'])<.1, dims
                assert dims.index(max(dims))==1, dims
                body = asset.get_editor_property('body_setup')
                body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
                LIBRARY.set_metadata_tag(asset,'AI_OriginalName',original)
                if name!=NAME_BY_SECTION[original]:
                    target = asset.get_path_name().rsplit('/',1)[0]+'/'+NAME_BY_SECTION[original]
                    assert LIBRARY.rename_loaded_asset(asset,target)
                parts['Triple' if 'triple' in original else 'Double'] = dict(
                    path=asset.get_path_name(),length_cm=round(max(dims),4),open_bore_cm=expected['clear_bore_lower_bound_cm'],
                    triangles=asset.get_num_triangles(0),dimensions_cm=[round(n,4) for n in dims])
            assert LIBRARY.save_loaded_asset(asset)
    assert set(parts)=={'Triple','Double'}
    plan = json.loads((AI/'mansion_ditch_outlet.json').read_text(encoding='utf-8'))['pipe_crossing']
    order = ('Triple','Double','Triple')
    run = sum(parts[name]['length_cm'] for name in order)
    spread = math.hypot(plan['span_cm'],plan['bed_start']-plan['bed_end'])
    assert 378<=run<=380 and (run-spread)/2>14
    result = dict(source=spec['url'],authors=spec['authors'],license=spec['license'],parts=parts,
                  ordering=order,span_cm=plan['span_cm'],fall_cm=round(plan['bed_start']-plan['bed_end'],2),
                  length_cm=round(run,2),bearing_allowance_per_bank_cm=round((run-spread)/2,2),
                  role='Open galvanized liner for a supported water outlet. Place after both bank and joint supports fit.')
    (AI/'mansion_outlet_pipe_fit.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    unreal.log(f'[MansionOutletPipe] Imported two measured sections for a {run:.2f} cm assembly')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
