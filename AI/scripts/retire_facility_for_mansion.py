"""Clear the active old facility maps after the new mansion start has passed."""
import json
import hashlib
import re
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT / 'AI'
MAP = '/Game/Maps/L_EchoProtocol_Mansion'
NAMES = ('L_EchoProtocol_Operations','L_EchoProtocol_Facility')
QUARANTINE = '/Game/_ToDelete/FacilityRetirement'
RECEIPT = AI/'mansion_retired_facility.json'
LIB = unreal.EditorAssetLibrary
REGISTRY = unreal.AssetRegistryHelpers.get_asset_registry()
TOOL = unreal.AssetToolsHelpers.get_asset_tools()
OPTIONS = unreal.AssetRegistryDependencyOptions(
    include_soft_package_references=True,include_hard_package_references=True,include_searchable_names=False,
    include_soft_management_references=True,include_hard_management_references=True,
)


def save(data):
    RECEIPT.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')


def class_at(path):
    data = REGISTRY.get_asset_by_object_path(path+'.'+path.rsplit('/',1)[-1])
    return str(data.asset_class_path.asset_name) if data.is_valid() else ''


def asset_at(path):
    return REGISTRY.get_asset_by_object_path(path+'.'+path.rsplit('/',1)[-1]).get_asset()


def references(path):
    return {str(row) for row in REGISTRY.get_referencers(path,OPTIONS) or []}-{path}


def map_file(path):
    return ROOT/'Content'/(path.removeprefix('/Game/') + '.umap')


def check_runs(state):
    for n in range(1,6):
        check = json.loads((AI/'test_runs'/f'mansion_fresh_{state}_{n:02}.json').read_text(encoding='utf-8'))
        assert check['passed'] and check['run']==n and check['stage']==state
    config = (ROOT/'Config/DefaultEngine.ini').read_text(encoding='utf-8')
    for key in ('EditorStartupMap','GameDefaultMap'):
        assert f'{key}={MAP}.L_EchoProtocol_Mansion' in config
    assert map_file(MAP).is_file() and (AI/'mansion_phase3_backup.json').is_file()
    for file in [*list((ROOT/'Config').rglob('*.ini')),*list((ROOT/'Source').rglob('*.cpp')),*list((ROOT/'Source').rglob('*.h'))]:
        body = file.read_text(encoding='utf-8-sig',errors='replace')
        for name in NAMES:
            assert not re.search(r'/Game/Maps/'+name+r'(?:[.\s"\x27]|$)',body),file


def quarantine():
    check_runs('start')
    entries = []
    renames = []
    for name in NAMES:
        old = '/Game/Maps/'+name
        new = QUARANTINE+'/'+name
        if map_file(new).is_file() and not map_file(old).is_file():
            entries.append(dict(old=old,new=new,action='QUARANTINED'))
            continue
        refs = references(old)
        if refs or class_at(old) != 'World' or map_file(new).exists():
            entries.append(dict(old=old,new=new,action='HELD',references=sorted(refs),reason='Package reference or unexpected path'))
            continue
        world = asset_at(old)
        assert isinstance(world,unreal.World)
        entries.append(dict(old=old,new=new,action='MOVE'))
        renames.append(unreal.AssetRenameData(asset=world,new_package_path=QUARANTINE,new_name=name))
    if renames:
        TOOL.rename_assets(renames)
    for row in entries:
        if row['action'] != 'MOVE':
            continue
        row['action'] = 'QUARANTINED' if map_file(row['new']).is_file() and not map_file(row['old']).is_file() else 'HELD'
        if row['action']=='HELD':
            row['reason']='Unreal did not confirm the rename'
    save(dict(entries=entries))
    unreal.log(f"[FacilityRetirement] Quarantined {sum(row['action']=='QUARANTINED' for row in entries)}/{len(entries)} maps.")


def delete():
    check_runs('retired')
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8'))
    for row in receipt['entries']:
        if row['action'] != 'QUARANTINED':
            continue
        old,new = row['old'],row['new']
        assert new.startswith(QUARANTINE+'/') and not map_file(old).exists()
        refs = references(new) | (references(old) if class_at(old) else set())
        unexpected = refs-{old,new}
        if unexpected:
            row.update(action='QUARANTINED',reason='Unreal found remaining references',references=sorted(unexpected))
            continue
        if class_at(old) == 'ObjectRedirector' and not LIB.delete_asset(old):
            row['reason']='Unreal could not delete the obsolete redirector'
            continue
        if LIB.delete_asset(new) and not map_file(new).exists():
            row['action']='DELETED'
        else:
            row['reason']='Unreal kept the world package in quarantine'
    save(receipt)
    unreal.log(f"[FacilityRetirement] Deleted {sum(row['action']=='DELETED' for row in receipt['entries'])}/{len(receipt['entries'])} maps.")


def verify_retired_files():
    check_runs('retired')
    receipt = json.loads(RECEIPT.read_text(encoding='utf-8'))
    checks = []
    for row in receipt['entries']:
        old,new = row['old'],row['new']
        assert row['action'] == 'QUARANTINED' and new.startswith(QUARANTINE+'/')
        assert class_at(old) == '' and class_at(new) == 'World', (old, new, class_at(old), class_at(new))
        assert not references(old) and not references(new), (old, new)
        assert not map_file(old).exists()
        file = map_file(new).resolve(strict=True)
        checks.append(dict(old=old,new=new,file=str(file),sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                           asset_references=[],runtime_references=[]))
    assert len(checks) == 2
    (AI/'mansion_removal_preflight.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[FacilityRetirement] Verified {len(checks)} reference-free quarantined maps for final removal.')


try:
    REGISTRY.wait_for_completion()
    command = unreal.SystemLibrary.get_command_line()
    operation = quarantine
    if '-MansionDeleteQuarantine' in command:
        operation = delete
    if '-MansionVerifyRetiredFiles' in command:
        operation = verify_retired_files
    operation()
finally:
    unreal.SystemLibrary.quit_editor()
