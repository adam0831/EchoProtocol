"""Interactive Unreal Editor inbox watcher; excluded from packaged play."""
from pathlib import Path
import time
import sys
import unreal

command=unreal.SystemLibrary.get_command_line().lower()
if not any(flag in command for flag in ('-unattended','-game','-run=','-nullrhi','-commandlet')):
    root=Path(unreal.Paths.project_dir()).resolve()
    sys.path.insert(0,str(root/'AI/scripts'))
    import meshypipeline_import
    next_poll=time.monotonic()+15
    signature=None
    def tick(delta):
        global next_poll,signature
        now=time.monotonic()
        if now<next_poll or unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(): return
        next_poll=now+15
        folder=root/'AI/meshy'
        current=tuple(sorted((p.name,p.stat().st_size,p.stat().st_mtime_ns) for p in folder.iterdir() if p.is_file() and p.suffix.lower() in ('.zip','.fbx','.glb')))
        if current==signature: return
        # Wait for downloads to settle. A failed archive is recorded rather than retried every tick.
        if any(time.time()-p.stat().st_mtime<15 for p in folder.iterdir() if p.is_file() and p.suffix.lower() in ('.zip','.fbx','.glb')): return
        signature=current
        meshypipeline_import.scan()
    MESHY_INBOX_TICK=unreal.register_slate_post_tick_callback(tick)
    unreal.log('[MeshyInbox] Watching AI/meshy for completed exports.')
