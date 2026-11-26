"""Unattended import for the requested inbox files."""
from pathlib import Path
import sys
import traceback
import unreal
try:
    root=Path(unreal.Paths.project_dir())
    sys.path.insert(0,str(root/'AI/scripts'))
    import meshypipeline_import
    only='Observer_Spy' if '-MeshySpyOnly' in unreal.SystemLibrary.get_command_line() else 'Anxious_Adventurer' if '-MeshyAdventurerOnly' in unreal.SystemLibrary.get_command_line() else 'EchoSquad' if '-MeshySquadOnly' in unreal.SystemLibrary.get_command_line() else None
    index=meshypipeline_import.scan(only)
    relevant=[v for k,v in index.items() if only is None or only in k]
    assert relevant and all(v['state']=='imported' for v in relevant), relevant
    unreal.log('[MeshyInbox] All requested files imported successfully.')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
