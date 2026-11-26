"""Quarantine only legacy packages that have no live references."""
import json
from pathlib import Path

import unreal

AI = Path(unreal.Paths.project_dir()) / 'AI'
REGISTRY = unreal.AssetRegistryHelpers.get_asset_registry()
ASSETS = unreal.AssetToolsHelpers.get_asset_tools()
QUARANTINE = '/Game/_ToDelete/MansionPhase1'
OPTIONS = unreal.AssetRegistryDependencyOptions(
    include_soft_package_references=True, include_hard_package_references=True,
    include_searchable_names=False, include_soft_management_references=True,
    include_hard_management_references=True,
)


def data_at(package):
    return REGISTRY.get_asset_by_object_path(f"{package}.{package.rsplit('/', 1)[-1]}")


def referencers(package):
    return sorted(str(ref) for ref in REGISTRY.get_referencers(package, OPTIONS) or [] if str(ref) != package)


def run():
    assert (AI / 'mansion_phase1_backup.json').is_file()
    report_path = AI / 'mansion_cleanup_stage.json'
    previous = json.loads(report_path.read_text(encoding='utf-8')) if report_path.is_file() else {}
    staged = previous.get('staged', [])
    staged_paths = {record['old'] for record in staged}
    include_worlds = '-MansionStageWorlds' in unreal.SystemLibrary.get_command_line()
    records = json.loads((AI / 'mansion_cleanup_inventory.json').read_text(encoding='utf-8'))['assets']
    REGISTRY.wait_for_completion()
    requests, candidates, held = [], [], []
    for record in records:
        old = record['path']
        if record['staging'] != 'Eligible for independent quarantine' or old in staged_paths:
            continue
        if record['asset_type'] == 'World' and not include_worlds:
            held.append(dict(old=old, reason='World rename requires Unreal’s interactive confirmation for text references'))
            continue
        refs = referencers(old)
        if refs or record['runtime_refs']:
            held.append(dict(old=old, reason='Reference discovered after inventory', references=refs))
            continue
        assert old != '/Game/Maps/L_EchoProtocol_Operations' and old.startswith('/Game/')
        new = QUARANTINE + old.removeprefix('/Game')
        if data_at(new).is_valid():
            held.append(dict(old=old, reason='Quarantine destination already in use'))
            continue
        source_asset = data_at(old).get_asset()
        if not source_asset:
            held.append(dict(old=old, reason='Unreal could not load the source package'))
            continue
        folder, name = new.rsplit('/', 1)
        requests.append(unreal.AssetRenameData(asset=source_asset, new_package_path=folder, new_name=name))
        candidates.append(dict(old=old, new=new, asset_type=record['asset_type']))
    if requests:
        ASSETS.rename_assets(requests)
    for record in candidates:
        new = data_at(record['new'])
        old = data_at(record['old'])
        old_type = str(old.asset_class_path.asset_name) if old.is_valid() else ''
        if new.is_valid() and str(new.asset_class_path.asset_name) == record['asset_type'] and old_type in ('', 'ObjectRedirector'):
            staged.append(record)
        else:
            held.append(dict(old=record['old'], reason='Unreal rename did not verify', old_type=old_type))
    already_quarantined = [
        dict(old=None, new=record['path'], asset_type=record['asset_type'])
        for record in records if record['staging'] == 'Already quarantined, pending verification' and not referencers(record['path'])
    ]
    report_path.write_text(
        json.dumps(dict(staged=staged, already_quarantined=already_quarantined, held=held), indent=2) + '\n', encoding='utf-8')
    unreal.log(f'[MansionCleanup] Staged {len(staged)} packages, found {len(already_quarantined)} older quarantine packages, held {len(held)}')


try:
    run()
finally:
    unreal.SystemLibrary.quit_editor()
