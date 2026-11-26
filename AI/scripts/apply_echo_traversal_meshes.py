"""Install continuous stair hulls, physical ladder details, and route connections."""
import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir())
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
lib=unreal.EditorAssetLibrary
tools=unreal.AssetToolsHelpers.get_asset_tools()
world=editor.get_editor_world()
assert world.get_name()=="L_EchoProtocol_Facility"
tag=unreal.Name("EchoWalkable")
changes=[]
kit="/Game/EchoProtocol/Architecture/Traversal"
steel=lib.load_asset("/Game/Assets/PolyHaven/Commercial/metal_plate_02/MI_metal_plate_02")
concrete=lib.load_asset("/Game/Assets/PolyHaven/Commercial/concrete_floor/MI_concrete_floor")
assert steel and concrete

def import_mesh(name):
    path=f"{kit}/{name}"
    if not lib.does_asset_exist(path):
        task=unreal.AssetImportTask()
        task.filename=str(root/f"SourceArt/EchoProtocol/Traversal/{name}.fbx")
        task.destination_path=kit
        task.destination_name=name
        task.automated=True
        options=unreal.FbxImportUI()
        options.import_materials=False
        options.import_textures=False
        options.import_as_skeletal=False
        task.options=options
        tools.import_asset_tasks([task])
    mesh=lib.load_asset(path)
    assert mesh
    mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag",
        unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    assert lib.save_loaded_asset(mesh,only_if_is_dirty=False)
    return mesh

def record(actor,change):
    changes.append(dict(actor=actor.get_actor_label(),path=actor.get_path_name(),change=change))

def place(label,mesh,point,material=None,yaw=0,hidden=False):
    actor=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*point),unreal.Rotator(yaw=yaw))
    actor.set_actor_label(label)
    actor.set_folder_path("EchoFacility/Traversal")
    actor.tags=[tag]
    comp=actor.get_component_by_class(unreal.StaticMeshComponent)
    comp.set_static_mesh(mesh)
    comp.set_collision_profile_name("BlockAll")
    if material:
        comp.set_material(0,material)
    if hidden:
        actor.set_actor_hidden_in_game(True)
        comp.set_editor_property("visible",False)
        comp.set_editor_property("cast_shadow",False)
    return actor

for actor in actors.get_all_level_actors():
    if tag in actor.tags:
        assert actors.destroy_actor(actor)

ramp={key:import_mesh("SM_Echo_CollisionRamp_"+key) for key in ("Forward","Reverse")}
for actor in actors.get_all_level_actors():
    label=actor.get_actor_label()
    if label.endswith("| modeled flight"):
        p=actor.get_actor_location()
        floor=str(actor.get_folder_path()).rsplit("/",1)[-1]
        direction="Reverse" if floor in ("Ground","L3") else "Forward"
        hull=place(f"{floor} {label.split('|')[0]} ramp",ramp[direction],(p.x,p.y-130,p.z),hidden=True)
        record(hull,"Continuous 33° ramp provides swept walking collision while the original guard hulls remain.")
    elif " stair tread " in label or label.startswith("External fire escape tread "):
        comp=actor.get_component_by_class(unreal.StaticMeshComponent)
        comp.set_collision_profile_name("NoCollision")
        record(actor,"Retired the hidden individual tread collision in favor of the continuous ramp.")

ladder=import_mesh("SM_Echo_RoofServiceLadder")
p=place("Roof service ladder rungs and rails",ladder,(2060,3230,800),steel,yaw=180)
record(p,"Physical roof ladder fixed to the rear parapet and aligned to the climb anchor.")

def finish(dt):
    global age
    age+=dt
    if age<4:return
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.SystemLibrary.execute_console_command(world,"BUILDPATHS")
    assert levels.save_current_level()
    (root/"AI/echo_stair_collision_fixes.json").write_text(json.dumps(changes,indent=2)+"\n",encoding="utf-8")
    unreal.log(f"[EchoRamp] Saved {len(changes)} stair and ladder changes")
    unreal.SystemLibrary.quit_editor()
age=0
handle=unreal.register_slate_post_tick_callback(finish)
