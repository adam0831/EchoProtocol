"""Find references to the ground scans replaced by the continuous Landscape."""

import json
from pathlib import Path
import traceback

import unreal


ROOT=Path(unreal.Paths.project_dir())
LIB=unreal.EditorAssetLibrary


def survey():
    registry=unreal.AssetRegistryHelpers.get_asset_registry()
    registry.wait_for_completion()
    former=json.loads((ROOT/'AI/landscape_staging_receipt.json').read_text(encoding='utf-8'))
    packages=sorted({row['path'].split('.')[0] for row in former['ground_meshes_replaced']})
    assert packages
    records=[]
    for path in packages:
        exists=LIB.does_asset_exist(path)
        references=sorted({str(name) for name in LIB.find_package_referencers_for_asset(path,True)}) if exists else []
        records.append({'path':path,'exists':exists,'references':references,
                        'decision':'KEEP' if references else 'QUARANTINE' if exists else 'ALREADY REMOVED'})
    (ROOT/'AI/test_runs/mansion_old_ground_reference_survey.json').write_text(
        json.dumps(records,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[GroundCleanup] Checked {len(records)} previous scans.')


try:
    survey()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
