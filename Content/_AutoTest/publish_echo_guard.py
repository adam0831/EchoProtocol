"""Make the last verified guard behavior available in the normal Windows game."""
import json
import re
import runpy
import traceback
from pathlib import Path
import unreal

ROOT = Path(unreal.Paths.project_dir())
topic = re.search(r'-EchoPublishGuard=(\w+)', unreal.SystemLibrary.get_command_line())[1]
target = ROOT/'AI/test_runs'/f'published_guard_{topic}.json'

try:
    required = ROOT/'AI/test_runs'/f'echo_game_guard_{topic}_compare.json'
    check = json.loads(required.read_text(encoding='utf8'))
    assert check['passed'] and len(check['runs']) == 5, f'Missing five verified {topic} runs'
    module = runpy.run_path(str(ROOT/'Content/_AutoTest/set_echo_guard.py'))
    module['setup'](topic, published=True)
    asset, license_url, creator = module['SOURCE'], module['LICENSE'], module['AUTHOR']
    row = (
        f'\n- **Realistic Male Police Officer** by {creator}, CC BY 4.0. '
        'Kept the published geometry and texture. Converted the source centimetres to metres, '
        'then added an original skeleton, walking loop and idle motion for the estate guard. '
        f'[Original listing]({asset}) · [License]({license_url})\n'
    )
    credits = ROOT/'CREDITS.md'
    original = credits.read_text(encoding='utf-8-sig')
    if asset not in original:
        with credits.open('a', encoding='utf8') as doc:
            doc.write('\n## Estate guard\n'+row)

    manifest_path = ROOT/'AI/asset_manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8-sig'))
    preserved = {record['path']: record for record in manifest['assets']
                 if not record['path'].startswith(module['MODEL_FOLDER']+'/')}
    for path in unreal.EditorAssetLibrary.list_assets(module['MODEL_FOLDER'], recursive=True):
        data = unreal.EditorAssetLibrary.find_asset_data(path)
        if not data.is_valid() or str(data.asset_class_path.asset_name)=='ObjectRedirector':
            continue
        item = unreal.EditorAssetLibrary.load_asset(path)
        name = item.get_name()
        bounds = item.get_bounds().box_extent if isinstance(item,unreal.SkeletalMesh) else None
        size = [round(2*bounds.x,2),round(2*bounds.y,2),round(2*bounds.z,2)] if bounds else None
        preserved[path] = dict(id=name, path=path, tags=['guard','character','estate','rigged'],
             desc='宅邸警衛（衣服、材質、骨架或動作）',original_name='Realistic Male Police Officer',
             size_cm=size,source=asset,license=license_url,credit=creator)
    manifest['assets'] = sorted(preserved.values(),key=lambda record:(record['id'],record['path']))
    manifest['count'] = len(manifest['assets'])
    temporary = manifest_path.with_suffix('.tmp')
    temporary.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    temporary.replace(manifest_path)
    target.write_text(json.dumps(dict(published=topic, verified_runs=5),indent=2)+'\n',encoding='utf8')
    unreal.log(f'[EchoGuard] Published {topic} to the playable map')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
