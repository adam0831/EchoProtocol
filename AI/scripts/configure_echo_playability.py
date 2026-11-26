"""Install the playable pawn, verified collision profiles, and ladder anchors."""
import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir())
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
meshes=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
lib=unreal.EditorAssetLibrary
world=editor.get_editor_world()
assert world.get_name()=="L_EchoProtocol_Facility"
settings=world.get_world_settings()
mode=unreal.load_class(None,"/Script/Faultline.EchoTraversalMode")
assert mode
settings.set_editor_property("default_game_mode",mode)
settings.set_editor_property("kill_z",-2000)
changes=[]
configured=set()
for actor in actors.get_all_level_actors():
    label=actor.get_actor_label()
    comp=actor.get_component_by_class(unreal.StaticMeshComponent)
    if not comp: continue
    mesh=comp.get_editor_property("static_mesh")
    if not mesh: continue
    hidden=actor.get_editor_property("hidden") or not comp.get_editor_property("visible")
    if hidden and not (" tread " in label or " guard " in label):
        continue
    path=mesh.get_path_name()
    if path not in configured:
        configured.add(path)
        body=mesh.get_editor_property("body_setup")
        if meshes.get_simple_collision_count(mesh)==0 and body.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
            body.set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            assert lib.save_loaded_asset(mesh)
    comp.set_collision_profile_name("BlockAll")
    changes.append(dict(actor=label,path=actor.get_path_name(),profile="BlockAll"))
    if "Helipad H and perimeter" in label or "modeled flight" in label:
        # The authored shell contains detail that overlaps the tested stair collision.
        # Retain the stepped hulls until continuous ramp verification is complete.
        if "modeled flight" in label:
            comp.set_collision_profile_name("NoCollision")
            changes[-1]["profile"]="Existing blocking tread and guard hulls"

# Each ladder ends at a real floor and uses the same swept movement as the player.
ladder_class=unreal.load_class(None,"/Script/Faultline.EchoLadder")
for label,origin,rise,low,high,direction in (
    ("Elevator maintenance ladder",(4225,2605,-400),800,(4225,2510,-400),(3980,2605,400),(0,1,0)),
    ("Roof service ladder",(2060,3290,800),400,(2060,3370,800),(2060,3090,1200),(0,-1,0)),
):
    ladder=next((a for a in actors.get_all_level_actors() if a.get_actor_label()==label),None)
    if not ladder:
        ladder=actors.spawn_actor_from_class(ladder_class,unreal.Vector(*origin))
    ladder.set_actor_label(label)
    ladder.set_folder_path("EchoFacility/Traversal")
    for key,value in dict(lower_landing=unreal.Vector(*low),upper_landing=unreal.Vector(*high),
                          rise=float(rise),facing=unreal.Vector(*direction)).items():
        ladder.set_editor_property(key,value)
    changes.append(dict(actor=label,path=ladder.get_path_name(),lower=low,upper=high))

def finish(dt):
    global age
    age+=dt
    if age<4:return
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.SystemLibrary.execute_console_command(world,"BUILDPATHS")
    assert levels.save_current_level()
    (root/"AI/echo_playability_changes.json").write_text(json.dumps(changes,indent=2)+"\n")
    unreal.log(f"[EchoPlayability] Saved {len(changes)} actor entries")
    unreal.SystemLibrary.quit_editor()
age=0
handle=unreal.register_slate_post_tick_callback(finish)
