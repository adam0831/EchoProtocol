"""Connect the physically open study threshold to the hall navigation."""
import json
from pathlib import Path
import time
import traceback

import unreal

V=unreal.Vector
ROOT=Path(unreal.Paths.project_dir())
MAP='/Game/Maps/L_EchoProtocol_Mansion_Landscape'
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world=editor.get_editor_world()
tag='EchoStudyThresholdNavigation'

try:
    doorway=V(608,400,5)
    start,end=V(530,400,92),V(686,400,92)
    obstruction=unreal.SystemLibrary.capsule_trace_single(world,start,end,32,86,
                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],unreal.DrawDebugTrace.NONE,True)
    assert not obstruction, ('Capsule blocked through the existing study doorway',obstruction)
    last=next((a for a in actors.get_all_level_actors() if a.actor_has_tag(tag)),None)
    if not last:
        last=actors.spawn_actor_from_class(unreal.NavLinkProxy,doorway)
        assert last
        last.tags=[tag]
        last.set_actor_label('Study doorway navigation connection')
        last.set_folder_path('Mansion/Gameplay')
    part=unreal.NavigationLink()
    part.set_editor_property('left',V(-78,0,0))
    part.set_editor_property('right',V(78,0,0))
    part.set_editor_property('snap_radius',32.0)
    last.set_editor_property('point_links',[part])
    last.set_actor_hidden_in_game(True)
    unreal.SystemLibrary.execute_console_command(world,'BUILDPATHS')
    called=time.monotonic()

    def finish(_delta):
        if time.monotonic()-called<5:
            return
        unreal.unregister_slate_post_tick_callback(handle)
        try:
            assert unreal.EditorLoadingAndSavingUtils.save_map(world,MAP)
            path=ROOT/'AI/test_runs/echo_study_nav_connection.json'
            path.write_text(json.dumps(dict(sweep_clear=True, actor=last.get_actor_label(),
                 doorway_cm=[608,400,5], links=[[530,400,5],[686,400,5]]),indent=2)+'\n',encoding='utf8')
            unreal.log('[EchoGuard] Study doorway navigation connection saved')
        except Exception:
            unreal.log_error(traceback.format_exc())
        finally:
            unreal.SystemLibrary.quit_editor()
    handle=unreal.register_slate_post_tick_callback(finish)
except Exception:
    unreal.log_error(traceback.format_exc())
    unreal.SystemLibrary.quit_editor()
