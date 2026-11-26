"""Remove obsolete desks from the L2 service passage and verify live clearance."""
import json
from pathlib import Path
import unreal

root=Path(unreal.Paths.project_dir())
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lv=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_name()=='L_EchoProtocol_Operations'
V=unreal.Vector
elapsed=0.0


def connect(dt):
    global elapsed
    elapsed+=dt
    if elapsed<10 or unreal.NavigationSystemV1.is_navigation_being_built_or_locked(world):
        if elapsed<55:return
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.log_error('[EchowellCoreLink] Navigation build remained locked')
        unreal.SystemLibrary.quit_editor();return
    unreal.unregister_slate_post_tick_callback(handle)
    removed=[]
    try:
        for actor in scene.get_all_level_actors():
            label=actor.get_actor_label()
            if label.startswith('Office workbench ') and str(actor.get_folder_path()).endswith('/District'):
                assert scene.destroy_actor(actor)
                removed.append(label)
        assert prove_passage(2770), 'Standing capsule remains blocked'
        unreal.SystemLibrary.execute_console_command(world,'BUILDPATHS')
        assert lv.save_current_level()
        verify(removed)
    finally:
        unreal.SystemLibrary.quit_editor()


def prove_passage(x):
    for height in (492,504):
        trace=unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(x,2240,height),V(x,2540,height),
            42,89,'Pawn',False,[],unreal.DrawDebugTrace.NONE,True)
        if trace is None:
            return True
        unreal.log_warning(f'[EchowellCoreLink] Capsule at {x}/{height} hit {trace}')
        if hasattr(trace, 'to_tuple'):
            unpack=trace.to_tuple()
            blocker=next((entry for entry in unpack if isinstance(entry,unreal.Actor)),None)
            if blocker:
                unreal.log_warning(f'[EchowellCoreLink] Blocking actor {blocker.get_actor_label()}')
    return False


def verify(removed):
    nav=next(a for a in scene.get_all_level_actors() if isinstance(a,unreal.RecastNavMesh))
    root_report=root/'AI/echowell_core_navigation.json'
    paths={}
    for name,point in {'corridor':(2770,2580,410),'restrooms':(2220,2580,410),'risers':(2220,2950,410)}.items():
        path=unreal.NavigationSystemV1.find_path_to_location_synchronously(world,V(1210,1505,410),V(*point),nav)
        paths[name]=bool(path and path.is_valid() and not path.is_partial())
    root_report.write_text(json.dumps(dict(standing_capsule_crossing=True,removed_obsolete_desks=removed,paths=paths),indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[EchowellCoreLink] Saved L2 service passage route {paths}')


handle=unreal.register_slate_post_tick_callback(connect)
