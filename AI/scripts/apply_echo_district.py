"""Place authored business-industrial infrastructure and attach the Echo camera treatment."""
import json
from pathlib import Path
import runpy
import unreal

root=Path(unreal.Paths.project_dir())
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
lib=unreal.EditorAssetLibrary
edit=unreal.MaterialEditingLibrary
tools=unreal.AssetToolsHelpers.get_asset_tools()
mesh_editor=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
world=editor.get_editor_world()
assert world.get_name()=="L_EchoProtocol_Facility"
arch="/Game/EchoProtocol/Architecture/District"
poly="/Game/Assets/PolyHaven/Surfaces/EchoFacility"
tag=unreal.Name("EchoDistrict")
changes=[]
mesh_cache={}
materials={key:lib.load_asset(f"{poly}/{name}") for key,name in
           (("Concrete","MI_EchoConcrete"),("Steel","MI_EchoSteel"),("Plaster","MI_GreyPlaster"),
            ("Asphalt","MI_Asphalt02"),("Marking","MI_EchoConcrete"),("Window","MI_EchoSteel"))}
assert all(materials.values())

def record(actor, purpose):
    changes.append(dict(actor=actor.get_actor_label(),path=actor.get_path_name(),purpose=purpose))

def mesh(name):
    if name in mesh_cache: return mesh_cache[name]
    package=f"{arch}/{name}"
    result=lib.load_asset(package) if lib.does_asset_exist(package) else None
    if not result:
        task=unreal.AssetImportTask()
        task.filename=str(root/f"SourceArt/EchoProtocol/District/{name}.fbx")
        task.destination_path=arch
        task.destination_name=name
        task.automated=True
        options=unreal.FbxImportUI()
        options.import_materials=False
        options.import_textures=False
        options.import_mesh=True
        options.import_as_skeletal=False
        task.options=options
        tools.import_asset_tasks([task])
        result=next(lib.load_asset(path) for path in task.imported_object_paths
                    if isinstance(lib.load_asset(path),unreal.StaticMesh))
    assert result.get_num_triangles(0)>12
    for index,slot in enumerate(result.get_editor_property("static_materials")):
        slot_name=str(slot.get_editor_property("imported_material_slot_name"))
        result.set_material(index,materials.get(slot_name,materials["Concrete"]))
    result.get_editor_property("body_setup").set_editor_property("collision_trace_flag",
            unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    lib.set_metadata_tag(result,"AI_Source","Echo Protocol, locally authored in Blender")
    lib.set_metadata_tag(result,"AI_Desc","Measured district module with approved Poly Haven surfaces")
    assert lib.save_loaded_asset(result,only_if_is_dirty=False)
    mesh_cache[name]=result
    return result

def position(label, model, point, purpose, yaw=0, collision=True):
    actor=actors.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*point),unreal.Rotator(yaw=yaw))
    actor.tags=[tag]
    actor.set_actor_label(label)
    actor.set_folder_path("EchoFacility/District")
    comp=actor.get_component_by_class(unreal.StaticMeshComponent)
    comp.set_static_mesh(mesh(model) if isinstance(model,str) else model)
    comp.set_collision_profile_name("BlockAll" if collision else "NoCollision")
    record(actor,purpose)
    return actor

for actor in actors.get_all_level_actors():
    if tag in actor.tags:
        assert actors.destroy_actor(actor)
    elif actor.get_actor_label()=="Helipad deck marking zone":
        actor.set_actor_hidden_in_game(True)
        actor.get_component_by_class(unreal.StaticMeshComponent).set_editor_property("visible",False)
        record(actor,"Hid the former square marker; the modeled H and eight recessed fixtures use the extraction deck.")

position("Helipad H and perimeter fixtures","SM_Echo_HelipadMarkings",(1685,1500,1200),
         "Marks the existing extraction point; shallow marking geometry leaves the collision deck clear.",collision=False)
for dx,dy in ((-410,-410),(-410,410),(410,-410),(410,410)):
    lamp=actors.spawn_actor_from_class(unreal.PointLight,unreal.Vector(1685+dx,1500+dy,1215))
    lamp.tags=[tag,unreal.Name("Circuit:Roof")]
    lamp.set_actor_label("Helipad perimeter marker light")
    comp=lamp.get_component_by_class(unreal.PointLightComponent)
    comp.set_editor_property("mobility",unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property("intensity",12.0)
    comp.set_editor_property("attenuation_radius",140.0)
    comp.set_editor_property("cast_shadows",True)
    record(lamp,"Low-output approach lighting identifies pad corners.")
position("Roof access edge guard","SM_Echo_RoofServiceGuard",(660,194,1186),
         "Guards the outer edge of the rooftop service landing.",collision=False)

for area,model,x,y,yaw in (
    ("West utility company","SM_Echo_UtilityBuilding",-4700,3250,0),
    ("South commercial offices","SM_Echo_OfficeTower",800,-4600,0),
    ("East logistics warehouse","SM_Echo_LogisticsWarehouse",8950,1510,90),
    ("North switching services","SM_Echo_UtilityBuilding",2700,6800,0),
    ("North-east office block","SM_Echo_OfficeTower",6900,7250,20),
    ("South-east warehouse","SM_Echo_LogisticsWarehouse",6300,-4300,0),
    ("South-west offices","SM_Echo_OfficeTower",-4400,-5800,-10),
    ("North-west office park","SM_Echo_OfficeTower",-3600,7600,0),
    ("Distant offices east","SM_Echo_OfficeTower",14300,7700,0),
    ("Distant offices north","SM_Echo_OfficeTower",1000,12000,0),
    ("Distant warehouse west","SM_Echo_LogisticsWarehouse",-9900,4600,90),
):
    position(area,model,(x,y,-15),"Gives the roof a modeled district skyline and defines a believable adjoining parcel.",yaw)
for label,centres,yaw,purpose in (
    ("Public approach",[(x,-1640) for x in (-1500,-100,1300,2700,4100,5500)],0,
        "Public street and curb connect visitor approach to the front lobby."),
    ("Rear extraction alley",[(x,4040) for x in (900,2300,3700,5100)],0,
        "Alley catches the fire-escape discharge and offers a street route away."),
    ("Loading service road",[(6300,y) for y in (-1280,120,1520,2920,4320)],90,
        "Freight road feeds the existing dock shutter and gives the east approach lateral movement."),
):
    for i,(x,y) in enumerate(centres,1):
        position(f"{label} {i}","SM_Echo_DistrictRoadBay",(x,y,-12),purpose,yaw)
for i,x in enumerate((-5750,-5050,-4350,-3650),1):
    position(f"Storm channel {i}","SM_Echo_DrainChannelBay",(x,1500,-196),
             "Open concrete runoff channel continues the basement route past the tunnel mouth.")
position("Open drain security grate","SM_Echo_SecurityGrate",(-3594,1444,-400),
         "Open outward service gate leaves the storm tunnel clear for infiltration and extraction.",yaw=90)
for i,(x,y,yaw) in enumerate(
      [(x,-970,0) for x in (-750,-450,-150,150,450,750,1050,1350,1650,3150,3450,3750,4050,4350,4650,4950)]
    + [(x,3690,0) for x in (-450,-150,150,450,750,1050,1350,1650,2550,2850,3150,3450,3750,4050,4350,4650)]
    + [(-890,y,90) for y in (-820,-520,-220,80,380,680,980,2180,2480,2780,3080,3380)]
    + [(5080,y,90) for y in (-820,-520,-220,80,380,680,2180,2480,2780,3080,3380)],1):
    position(f"Perimeter fence bay {i:02}","SM_Echo_SecurityFenceBay",(x,y,0),
             "Restricts access while preserving the visitor gate, freight entry and storm escape gap.",yaw)
for x,y in ((2240,-450),(2620,-450),(4890,1220),(4890,1680),(2000,3700),(2160,3700)):
    position(f"Protective bollard {x}/{y}","SM_Echo_Bollard",(x,y,0),
             "Protects a door or circulation edge from vehicle impact without blocking the main approach.")
for x,y in ((2060,-765),(2790,-765),(4650,1590)):
    position(f"Surface drain {x}/{y}","SM_Echo_StormInlet",(x,y,-14),
             "Collects plaza or loading-bay runoff; modeled grate is flush to the walkway.",collision=False)

desk_path="/Game/Assets/PolyHaven/Props/metal_office_desk/metal_office_desk_1k/StaticMeshes/metal_office_desk"
desk=lib.load_asset(desk_path)
reception=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=="Lobby reception desk")
source=reception.get_component_by_class(unreal.StaticMeshComponent)
for x,y in ((2100,2380),(2760,2380),(2110,2790),(2780,2790)):
    placed=position(f"Office workbench {x}/{y}",desk,(x,y,400),
                    "Workstation in open-plan office; preserves the corridor and objective route.")
    comp=placed.get_component_by_class(unreal.StaticMeshComponent)
    comp.set_editor_property("disallow_nanite",True)
    for index in range(source.get_num_materials()):
        comp.set_material(index,source.get_material(index))
    b=desk.get_bounding_box()
    placed.set_actor_location(unreal.Vector(x-(b.min.x+b.max.x)/2,y-(b.min.y+b.max.y)/2,400-b.min.z),False,True)

# Broad ground infill keeps the neighboring parcels seated in a continuous 3D district.
for x,y in ((-2900,-900),(-2900,3400),(2300,-4000),(2300,6250),(7600,-1800),
            (8500,3950),(-5200,5250),(6300,7550),(-5200,-3750),(11000,2000)):
    position(f"District paved parcel {x}/{y}","SM_Echo_ServiceYardBay",(x,y,-30),
             "Connects the visible yard surface to the warehouse and office foundations.")
position("Visitor gatehouse and raised barrier","SM_Echo_GuardKiosk",(1840,-675,0),
         "Checks vehicles and provides cover beside the open lobby approach.")
for x in (-3600,-2400,-1200):
    position(f"Storm tunnel cable and pipe run {x}","SM_Echo_TunnelServices",(x,1500,-220),
             "Supports cable trays, service pipes and masonry skirting outside the walking capsule.")
for actor in actors.get_all_level_actors():
    label=actor.get_actor_label()
    if label=="Exterior daylight":
        sun=actor.get_component_by_class(unreal.DirectionalLightComponent)
        sun.set_atmosphere_sun_light(True)
        sun.set_editor_property("intensity",3.3)
        sun.set_editor_property("light_source_angle",14.0)
        record(actor,"Linked the overcast sun to atmospheric scattering and softened its shadows.")
    elif label=="Echo manual exposure":
        post=actor.get_editor_property("settings")
        post.set_editor_property("auto_exposure_bias",-1.55)
        post.set_editor_property("override_white_temp",True)
        post.set_editor_property("white_temp",5900.0)
        actor.set_editor_property("settings",post)
        record(actor,"Reduced exposure and corrected excessive warmth from the first capture.")
    elif label=="Utility tunnel service light":
        lamp=actor.get_component_by_class(unreal.PointLightComponent)
        lamp.set_editor_property("intensity",43.0)
        lamp.set_editor_property("temperature",3500.0)
        record(actor,"Lowered close-range tunnel hotspots and set the warmer fixture to 3500 K.")

camera_asset=lib.load_asset("/Game/EchoProtocol/BP_EchoFacilityCharacter")
pp=lib.load_asset("/Game/Assets/Surfaces/MI_PP_Bodycam")
changed=False
if pp and camera_asset:
    subsystem=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    api=unreal.SubobjectDataBlueprintFunctionLibrary
    for handle in subsystem.k2_gather_subobject_data_for_blueprint(camera_asset):
        camera=api.get_object_for_blueprint(api.get_data(handle),camera_asset)
        if isinstance(camera,unreal.SkeletalMeshComponent):
            for index in range(camera.get_num_materials()):
                camera.set_material(index,lib.load_asset(poly+"/MI_EchoFabric") if index==0 else materials["Steel"])
        if isinstance(camera,unreal.CameraComponent):
            camera.add_or_update_blendable(pp,1.0)
            changes.append(dict(actor=camera.get_name(),path=camera.get_path_name(),
                                purpose="Applied the existing bodycam post-process only to this player camera."))
            changed=True
    if changed:
        unreal.BlueprintEditorLibrary.compile_blueprint(camera_asset)
        assert lib.save_loaded_asset(camera_asset)

def commit(dt):
    global age
    age+=dt
    if age<4: return
    unreal.unregister_slate_post_tick_callback(callback)
    unreal.SystemLibrary.execute_console_command(world,"BUILDPATHS")
    assert levels.save_current_level()
    (root/"AI/echo_district_fixes.json").write_text(json.dumps(changes,indent=2)+"\n",encoding="utf-8")
    unreal.log(f"[EchoDistrict] Saved {len(changes)} changes, camera={changed}")
    runpy.run_path(str(root/"AI/export_asset_manifest.py"),run_name="__main__")
    runpy.run_path(str(root/"AI/scripts/audit_echo_asset_sources.py"),run_name="__main__")
age=0
callback=unreal.register_slate_post_tick_callback(commit)



