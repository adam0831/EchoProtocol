"""Refresh the project asset manifest after fitting the two new frames."""
from pathlib import Path
import runpy
import shutil
import traceback

import unreal


try:
    root = Path(unreal.Paths.project_dir())
    backup = root / 'AI/backups/foyer-visual-pass/asset_manifest.json'
    if not backup.exists():
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / 'AI/asset_manifest.json', backup)
    runpy.run_path(str(root / 'AI/export_asset_manifest.py'), run_name='__main__')
    unreal.log('[FoyerManifest] Saved the updated manifest.')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
