"""Publish the verified first-person look and record its source."""
import json
from pathlib import Path
import re
import runpy
import traceback
import unreal

root=Path(unreal.Paths.project_dir())
try:
    topic=re.search(r'-EchoPublishEquipment=(hold|aim|feedback)',unreal.SystemLibrary.get_command_line())[1]
    report=json.loads((root/'AI/test_runs'/f'echo_game_arms_{topic}_compare.json').read_text(encoding='utf8'))
    assert report['passed'] and len(report['runs'])==5
    setup=runpy.run_path(str(root/'Content/_AutoTest/set_echo_arms.py'))
    setup['setup'](publish=True,aim=topic!='hold',feedback=topic=='feedback')
    source=setup['SOURCE']
    license_url=setup['LICENSE']
    doc=root/'CREDITS.md'
    if source not in doc.read_text(encoding='utf-8-sig'):
        with doc.open('a',encoding='utf8') as out:
            out.write('\n## First-person equipment\n\n- **heavy pistol animated** by DJMaesen, CC BY 4.0. '
                      'Used the artist’s textured arms and sidearm. Corrected source import units '
                      'and combined parts into one Unreal mesh using the artist’s ready pose. '
                      f'[Original listing]({source}) · [License]({license_url})\n')
    path=root/'AI/asset_manifest.json'
    manifest=json.loads(path.read_text(encoding='utf-8-sig'))
    entries={row['path']:row for row in manifest['assets']}
    for asset in setup['assets']():
        name=asset.get_name()
        bounds=asset.get_bounds().box_extent if isinstance(asset,unreal.SkeletalMesh) else None
        size=[round(2*bounds.x,2),round(2*bounds.y,2),round(2*bounds.z,2)] if bounds else None
        entries[asset.get_path_name()]=dict(id=name,path=asset.get_path_name(),size_cm=size,
                                         tags=['first-person','equipment','arms','sidearm'],
                                         desc='第一人稱雙手與遊戲用短槍',original_name='heavy pistol animated',
                                         source=source,license=license_url,credit='DJMaesen')
    manifest['assets']=sorted(entries.values(),key=lambda row:(row['id'],row['path']))
    manifest['count']=len(entries)
    output=path.with_suffix('.tmp')
    output.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    output.replace(path)
    unreal.log('[EchoArms] Published visible equipment')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
