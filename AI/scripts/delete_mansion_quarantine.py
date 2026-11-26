"""Delete verified, unreferenced Phase 1 quarantine packages."""
import json
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT / 'AI'
REGISTRY = unreal.AssetRegistryHelpers.get_asset_registry()
LIB = unreal.EditorAssetLibrary
OPTIONS = unreal.AssetRegistryDependencyOptions(
    include_soft_package_references=True, include_hard_package_references=True,
    include_searchable_names=False, include_soft_management_references=True, include_hard_management_references=True,
)


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def get_class(package):
    asset = REGISTRY.get_asset_by_object_path(f"{package}.{package.rsplit('/', 1)[-1]}")
    return str(asset.asset_class_path.asset_name) if asset.is_valid() else ''


def references(package):
    registry = REGISTRY.get_referencers(package, OPTIONS) or []
    confirmed = LIB.find_package_referencers_for_asset(package, load_assets_to_confirm=False)
    return {str(item) for item in registry} | set(confirmed)


def run():
    assert (AI / 'mansion_phase1_backup.json').is_file()
    stage = AI / 'mansion_cleanup_stage.json'
    for number in range(1, 6):
        path = AI / 'test_runs' / f'mansion_cleanup_staged_{number:02}.json'
        result = read(path)
        assert result['passed'] and result['run'] == number and result['stage'] == 'staged'
        assert path.stat().st_mtime >= stage.stat().st_mtime, 'Staged checks must be newer than the quarantine.'
    assert "Game class is 'EchoTraversalMode'" in (ROOT / 'Saved/Logs/MansionCleanup-Quarantine-Windows.log').read_text(encoding='utf-8')
    REGISTRY.wait_for_completion()
    records = read(stage)
    deleted, held = [], []
    for record in records['staged'] + records['already_quarantined']:
        old, new = record['old'], record['new']
        assert new.startswith('/Game/_ToDelete/') and record['asset_type'] not in ('World','ObjectRedirector')
        if get_class(new) != record['asset_type']:
            held.append(dict(record, reason='Unexpected quarantine package class'))
            continue
        old_class = get_class(old) if old else ''
        if old_class not in ('', 'ObjectRedirector'):
            held.append(dict(record, reason='Old path still contains an asset', old_class=old_class))
            continue
        used = (references(new) | (references(old) if old_class else set())) - {old, new}
        if used:
            held.append(dict(record, reason='New package references found', references=sorted(used)))
            continue
        if old_class and not LIB.delete_asset(old):
            held.append(dict(record, reason='Unreal could not delete unreferenced redirector'))
            continue
        if not LIB.delete_asset(new):
            held.append(dict(record, reason='Unreal left package in quarantine'))
            continue
        deleted.append(record)
    (AI / 'mansion_cleanup_deleted.json').write_text(
        json.dumps(dict(deleted=deleted, held=held), indent=2) + '\n', encoding='utf-8')
    unreal.log(f'[MansionCleanupDelete] Deleted {len(deleted)} verified packages, held {len(held)}')


try:
    run()
finally:
    unreal.SystemLibrary.quit_editor()
