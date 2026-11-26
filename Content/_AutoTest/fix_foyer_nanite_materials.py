"""Persist the Nanite usage of the materials named by the standalone renderer."""
import json
import re
import shutil
import traceback
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
BACKUP = ROOT / 'AI/backups/foyer-visual-pass/materials'
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary


def find_warnings():
    pattern = re.compile(r'LogMaterial: Warning: Material (/Game/\S+) missing usage flag Nanite!')
    log_dir = ROOT / 'Saved/Logs'
    logs = (log_dir / 'foyer_visual_baseline.log', log_dir / 'mansion-map-playtest.log')
    return sorted({path for log in logs for path in pattern.findall(log.read_text(encoding='utf-8', errors='replace'))})


def backup(asset_path):
    relative = Path(asset_path.removeprefix('/Game/').split('.', 1)[0] + '.uasset')
    source = ROOT / 'Content' / relative
    target = BACKUP / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        shutil.copy2(source, target)
        assert source.read_bytes() == target.read_bytes(), asset_path


def install():
    usage = unreal.MaterialUsage.MATUSAGE_NANITE
    paths = find_warnings()
    assert len(paths) >= 70, f'Expected at least the 70 reported materials. Found {len(paths)}.'
    materials = [(path, LIB.load_asset(path)) for path in paths]
    for path, material in materials:
        assert isinstance(material, (unreal.Material, unreal.MaterialInstanceConstant)), path
        backup(path)
    result = []
    for path, material in materials:
        if isinstance(material, unreal.MaterialInstanceConstant):
            EDIT.set_material_usage_override(material, usage, True, True)
        else:
            EDIT.set_base_material_usage(material, usage, True)
        assert EDIT.has_material_usage(material, usage), path
        assert LIB.save_loaded_asset(material, only_if_is_dirty=False), path
        result.append(dict(material=path, shader_usage='Nanite', type=material.get_class().get_name()))
    (ROOT / 'AI/test_runs/foyer_nanite_material_repair.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')
    unreal.log(f'[FoyerNanite] Saved {len(result)} material assets.')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
