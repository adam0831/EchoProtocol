"""Repair approach connections and remove measured coincident geometry."""
import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir())
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world=editor.get_editor_world()
assert world.get_name()=="L_EchoProtocol_Facility"
lib=unreal.EditorAssetLibrary
mesh=lib.load_asset("/Game/EchoProtocol/Architecture/District/SM_Echo_ServiceYardBay")
assert mesh
changes=[]
tag=unreal.Name("EchoApproachGround")
V=unreal.Vector
for a in actors.get_all_level_actors():
    if tag in a.tags:
        assert actors.destroy_actor(a)

# Connect the open dock apron, front sidewalk and rear alley over a real support surface.
for label,x,y,z in (
    ("Loading apron and service-road connection",5750,1450,-24),
    ("Fire escape discharge and alley connection",2080,3650,-24),
    ("Front plaza sidewalk connection",2430,-990,-24),
    ("West service berm", -890,2610,-18),
):
    a=actors.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,z))
    a.tags=[tag]
    a.set_actor_label(label)
    a.set_folder_path("EchoFacility/District")
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    c.set_static_mesh(mesh)
    c.set_collision_profile_name("BlockAll")
    changes.append(dict(actor=label,fix="Connected the approach over a continuous blocking ground surface"))
seen=set()
for a in actors.get_all_level_actors():
    label=a.get_actor_label()
    if label=="Ceiling fluorescent fixture":
        p=a.get_actor_location()
        location=(round(p.x,2),round(p.y,2),round(p.z,2))
        if location in seen:
            changes.append(dict(actor=label,fix="Removed coincident fixture",location=location))
            assert actors.destroy_actor(a)
        else:
            seen.add(location)
    elif label=="Roof HVAC condenser":
        p=a.get_actor_location()
        comp=a.get_component_by_class(unreal.StaticMeshComponent)
        b=comp.get_editor_property("static_mesh").get_bounding_box()
        p.z=1200-b.min.z
        a.set_actor_location(p,False,True)
        changes.append(dict(actor=label,fix="Seated imported mesh bounds on roof z=1200 cm"))

# Snap the shared deck seam while preserving stair clearance and adjacent slab contact.
mesh_editor=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
assets=lib
asset_tools=unreal.AssetToolsHelpers.get_asset_tools()
meshes={}
ROOT=root
KIT="/Game/Blockout/EchoFacility"
builder=(root/"AI/scripts/build_echo_facility.py").read_text(encoding="utf-8")
exec(compile(builder[builder.index("def module(size):"):builder.index("def box(")],"build_echo_facility.py","exec"))
for actor in actors.get_all_level_actors():
    label=actor.get_actor_label()
    if " deck " not in label or not label.startswith(("Ground","L2","L3","Roof")):
        continue
    center,ext=actor.get_actor_bounds(False)
    low,high=center-ext,center+ext
    if abs(low.x-916)<.2: low.x=920
    elif abs(high.x-916)<.2: high.x=920
    else: continue
    comp=actor.get_component_by_class(unreal.StaticMeshComponent)
    old=comp.get_material(0)
    size=(round(high.x-low.x),round(high.y-low.y),round(high.z-low.z))
    asset=module(size)
    bounds=asset.get_bounding_box()
    position=V((low.x+high.x-bounds.min.x-bounds.max.x)/2,
               (low.y+high.y-bounds.min.y-bounds.max.y)/2,low.z-bounds.min.z)
    actor.set_actor_location(position,False,True)
    comp.set_static_mesh(asset)
    comp.set_material(0,old)
    comp.set_collision_profile_name("BlockAll")
    changes.append(dict(actor=label,fix="Rebuilt shared slab edges from 916 to 920 cm with adjoining faces flush"))

for actor in actors.get_all_level_actors():
    label=actor.get_actor_label()
    if label=="Roof service ladder":
        actor.set_actor_location(V(4930,2200,800),False,True)
        actor.set_editor_property("lower_landing",V(4930,2290,800))
        actor.set_editor_property("upper_landing",V(4670,2200,1320))
        actor.set_editor_property("rise",520.0)
        actor.set_editor_property("facing",V(-1,0,0))
        changes.append(dict(actor=label,fix="Moved climb lane clear of the fire-escape handrails and above the roof parapet"))
    if label=="Roof service ladder rungs and rails":
        actor.set_actor_location(V(4920,2200,800),False,True)
        actor.set_actor_rotation(unreal.Rotator(yaw=-90),False)
        actor.set_actor_scale3d(V(1,1,1.26))
        changes.append(dict(actor=label,fix="Aligned ladder to the east wall and extended rails above the parapet"))
    if label=="Recessed lobby door surround":
        comp=actor.get_component_by_class(unreal.StaticMeshComponent)
        body=comp.get_editor_property("static_mesh").get_editor_property("body_setup")
        body.set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assert lib.save_loaded_asset(comp.get_editor_property("static_mesh"))
        changes.append(dict(actor=label,fix="Use per-triangle collision to leave the opening clear"))

platform=next((a for a in actors.get_all_level_actors() if a.get_actor_label()=="Roof ladder lower service landing"),None)
asset=module((240,350,20))
bounds=asset.get_bounding_box()
loc=V(4920-(bounds.min.x+bounds.max.x)/2,2240-(bounds.min.y+bounds.max.y)/2,780-bounds.min.z)
if not platform:
    platform=actors.spawn_actor_from_class(unreal.StaticMeshActor,loc)
    platform.set_actor_label("Roof ladder lower service landing")
    platform.set_folder_path("EchoFacility/Traversal")
comp=platform.get_component_by_class(unreal.StaticMeshComponent)
comp.set_static_mesh(asset)
comp.set_material(0,lib.load_asset("/Game/Assets/PolyHaven/Commercial/concrete_floor/MI_concrete_floor"))
comp.set_collision_profile_name("BlockAll")
changes.append(dict(actor=platform.get_actor_label(),fix="Installed a 240 x 350 cm collision landing under the clear roof ladder lane"))

def save(dt):
    global age
    age+=dt
    if age<4:return
    unreal.unregister_slate_post_tick_callback(h)
    unreal.SystemLibrary.execute_console_command(world,"BUILDPATHS")
    assert levels.save_current_level()
    (root/"AI/echo_approach_geometry_fixes.json").write_text(json.dumps(changes,indent=2)+"\n")
    unreal.log(f"[EchoApproach] Saved {len(changes)} exterior and geometry fixes")
    unreal.SystemLibrary.quit_editor()
age=0
h=unreal.register_slate_post_tick_callback(save)
