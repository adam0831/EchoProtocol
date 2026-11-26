"""Install the first sourced prop and authored architectural pass on the Echo facility."""
from collections import defaultdict
import json
from pathlib import Path
import runpy
import unreal

root = Path(unreal.Paths.project_dir())
lib = unreal.EditorAssetLibrary
edit = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
mesh_editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
world = editor.get_editor_world()
assert world.get_name() == "L_EchoProtocol_Facility"
arch = "/Game/EchoProtocol/Architecture"
poly = "/Game/Assets/PolyHaven"
ambient = "/Game/Assets/AmbientCG/Leaking001"
original = actors.get_all_level_actors()
changes = []
tag = unreal.Name("EchoApprovedPass")
for actor in original:
    if tag in actor.tags:
        assert actors.destroy_actor(actor)
original = actors.get_all_level_actors()


def copy_asset(asset, folder):
    old = asset.get_path_name().split(".")[0]
    new = f"{folder}/{asset.get_name()}"
    return lib.load_asset(new) if lib.does_asset_exist(new) else lib.duplicate_asset(old,new)


def approved_surface(name):
    lookup = {"MI_EchoSteel": "EchoFacility", "MI_EchoConcrete": "EchoFacility",
              "MI_EchoFabric": "EchoFacility", "MI_GreyPlaster": "GreyPlaster", "MI_Asphalt02": "Asphalt02"}
    old = lib.load_asset(f"/Game/Assets/Surfaces/{lookup[name]}/{name}")
    material = copy_asset(old, f"{poly}/Surfaces/EchoFacility")
    master = copy_asset(old.get_editor_property("parent"), f"{arch}/Materials")
    assert lib.save_loaded_asset(master, only_if_is_dirty=False)
    edit.set_material_instance_parent(material, master)
    for key in edit.get_texture_parameter_names(old):
        tex = edit.get_material_instance_texture_parameter_value(old,key)
        if tex:
            source = lib.get_metadata_tag(tex,"AI_Source")
            assert source.startswith("https://polyhaven.com/a/"), tex
            approved = copy_asset(tex, f"{poly}/Surfaces/{source.rsplit('/',1)[-1]}")
            lib.set_metadata_tag(approved,"AI_Source",source)
            lib.set_metadata_tag(approved,"AI_License","CC0-1.0")
            assert lib.save_loaded_asset(approved)
            edit.set_material_instance_texture_parameter_value(material,key,approved)
    edit.update_material_instance(material)
    assert lib.save_loaded_asset(material)
    return material


surfaces = {name: approved_surface(name) for name in ("MI_EchoSteel", "MI_EchoConcrete", "MI_EchoFabric",
                                                       "MI_GreyPlaster", "MI_Asphalt02")}
steel = surfaces["MI_EchoSteel"]
concrete = surfaces["MI_EchoConcrete"]


def log(actor, change):
    changes.append(dict(actor=actor.get_actor_label(), path=actor.get_path_name(), change=change))


def place(label, folder, mesh, point, yaw=0, collision="NoCollision", anchor=None):
    pos = unreal.Vector(*point)
    if anchor:
        pos -= unreal.MathLibrary.rotate_angle_axis(anchor,yaw,unreal.Vector(0,0,1))
    actor = actors.spawn_actor_from_class(unreal.StaticMeshActor,pos,unreal.Rotator(yaw=yaw))
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    actor.tags = [tag]
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert comp.set_static_mesh(mesh)
    comp.set_collision_profile_name(collision)
    return actor,comp


def fbx(name):
    package = f"{arch}/{name}/{name}"
    if not lib.does_asset_exist(package):
        task = unreal.AssetImportTask()
        task.filename = str(root / f"SourceArt/EchoProtocol/Architecture/{name}.fbx")
        task.destination_path = f"{arch}/{name}"
        task.destination_name = name
        task.automated = True
        # Legacy FBX path avoids producing temporary artist materials.
        options = unreal.FbxImportUI()
        options.import_materials = False
        options.import_textures = False
        options.import_mesh = True
        options.import_as_skeletal = False
        task.options = options
        tools.import_asset_tasks([task])
        matches = [lib.load_asset(path) for path in task.imported_object_paths]
        mesh = next(item for item in matches if isinstance(item,unreal.StaticMesh))
    else:
        mesh = lib.load_asset(package)
    assert mesh.get_num_triangles(0) > 12
    settings = mesh_editor.get_nanite_settings(mesh)
    settings.enabled = True
    mesh_editor.set_nanite_settings(mesh, settings)
    slots = mesh.get_editor_property("static_materials")
    for index, slot in enumerate(slots):
        name = str(slot.get_editor_property("imported_material_slot_name"))
        mesh.set_material(index, concrete if "Concrete" in name else steel)
    lib.set_metadata_tag(mesh,"AI_Source","Echo Protocol, locally authored in Blender")
    lib.set_metadata_tag(mesh,"AI_Desc","Measured modular building assembly")
    assert lib.save_loaded_asset(mesh)
    return mesh


for actor in original:
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    if not comp:
        continue
    for index in range(comp.get_num_materials()):
        current = comp.get_material(index)
        if current and current.get_name() in surfaces and current != surfaces[current.get_name()]:
            comp.set_material(index,surfaces[current.get_name()])
            log(actor,"Assigned source-separated Poly Haven finish")

pawn = lib.load_asset("/Game/EchoProtocol/BP_EchoFacilityCharacter")
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
api = unreal.SubobjectDataBlueprintFunctionLibrary
for handle in sub.k2_gather_subobject_data_for_blueprint(pawn):
    component = api.get_object_for_blueprint(api.get_data(handle),pawn)
    if isinstance(component,unreal.SkeletalMeshComponent):
        for index in range(component.get_num_materials()):
            component.set_material(index,surfaces["MI_EchoFabric"] if index == 0 else steel)
unreal.BlueprintEditorLibrary.compile_blueprint(pawn)
assert lib.save_loaded_asset(pawn)

floor_z = {"Basement":-400,"Ground":0,"L2":400,"L3":800}
for floor, z in floor_z.items():
    reverse = floor in ("Ground","L3")
    suffix = "DescendingX" if reverse else "AscendingX"
    folder = f"EchoFacility/{floor}"
    for prefix, x, y in (("Main stair",300,310),("Emergency stair",300,2570),("External fire escape",1752,3290)):
        if prefix == "External fire escape" and floor == "Basement":
            continue
        matching = [a for a in original if str(a.get_folder_path()) == folder and
                    a.get_actor_label().startswith((prefix+" tread",prefix+" guard"))]
        assert len(matching)==66, (floor,prefix,len(matching))
        model = fbx("SM_Echo_" + ("Escape" if prefix.startswith("External") else "Stair") + suffix)
        actor,_ = place(f"{prefix} | modeled flight",folder,model,(x,y+(174 if reverse else 0)+130,z))
        for old in matching:
            old.set_actor_hidden_in_game(True)
            comp = old.get_component_by_class(unreal.StaticMeshComponent)
            comp.set_editor_property("visible",False)
            comp.set_editor_property("cast_shadow",False)
        log(actor,"Installed detailed nosings, treads, posts, rails and stringers; original geometry serves as hidden collision")

frame, _ = place("Recessed lobby door surround","EchoFacility/Ground",fbx("SM_Echo_LobbyDoubleDoorFrame"),(2430,10,0))
log(frame,"Framed the 180 cm double opening with steel jamb, head, architraves and threshold")

models = json.loads((root/"AI/echo_direct_assets.json").read_text())
def prop(id, name, label, folder, point, mount="floor", collision="NoCollision"):
    row = next(r for r in models if r["id"]==id and r["path"].endswith("."+name))
    mesh = lib.load_asset(row["path"])
    if collision == "BlockAll" and mesh_editor.get_simple_collision_count(mesh)==0:
        assert mesh_editor.add_simple_collisions(mesh,unreal.ScriptCollisionShapeType.BOX)>=0
        assert lib.save_loaded_asset(mesh)
    b = mesh.get_bounding_box()
    anchor = unreal.Vector((b.min.x+b.max.x)/2,(b.min.y+b.max.y)/2,b.max.z if mount=="ceiling" else b.min.z)
    actor,comp = place(label,folder,mesh,point,collision=collision,anchor=anchor)
    log(actor,"Placed verified full-scale Poly Haven model: "+id)
    return actor


prop("metal_office_desk","metal_office_desk","Lobby reception desk","EchoFacility/Ground",(2765,764,0),collision="BlockAll")
prop("portable_generator","portable_generator","Plant room portable generator","EchoFacility/Basement",(2440,2800,-400),collision="BlockAll")
prop("security_camera_01","security_camera_01_1k","Lobby security camera","EchoFacility/Ground",(3040,25,263))
for x in (3855,4355):
    prop("exterior_aircon_unit","exterior_aircon_unit","Roof HVAC condenser","EchoFacility/Roof",(x,2700,1200),collision="BlockAll")
for actor in original:
    label = actor.get_actor_label()
    if label in ("Lobby security desk","Roof HVAC cabinet"):
        log(actor,"Removed superseded proxy")
        actor.set_actor_hidden_in_game(True)
        old_comp = actor.get_component_by_class(unreal.StaticMeshComponent)
        old_comp.set_editor_property("visible", False)
        old_comp.set_collision_profile_name("NoCollision")
        continue
    light = actor.get_component_by_class(unreal.PointLightComponent)
    if not light or not ("room fixture" in label or label == "Utility tunnel service light"):
        continue
    p = actor.get_actor_location()
    folder = str(actor.get_folder_path())
    ceiling = -180 if label == "Utility tunnel service light" else floor_z[folder.rsplit("/",1)[-1]]+376
    if folder.endswith("/Ground") and 1550 < p.x < 3550 and p.y < 1380:
        ceiling += 400
    prop("mounted_fluorescent_lights","mounted_fluorescent_lights_a","Ceiling fluorescent fixture",
         folder,(p.x,p.y,ceiling),"ceiling")
    p.z = ceiling-12
    actor.set_actor_location(p,False,True)
    light.set_editor_property("intensity",130.0)
    log(actor,"Aligned light source to the fluorescent fixture and reduced the hotspot")

def imported_texture(suffix, srgb):
    name = "T_EchoLeaking_" + suffix
    path = f"{ambient}/{name}"
    if not lib.does_asset_exist(path):
        task = unreal.AssetImportTask()
        task.filename = str(root / f"SourceArt/AmbientCG/Leaking001/Leaking001_1K-JPG_{suffix}.jpg")
        task.destination_path = ambient
        task.destination_name = name
        task.automated = True
        tools.import_asset_tasks([task])
    texture = lib.load_asset(path)
    texture.set_editor_property("srgb",srgb)
    lib.set_metadata_tag(texture,"AI_Source","https://ambientcg.com/view?id=Leaking001")
    lib.set_metadata_tag(texture,"AI_License","CC0-1.0")
    assert lib.save_loaded_asset(texture)
    return texture


m_path = ambient + "/M_EchoLeaking"
decal = lib.load_asset(m_path) if lib.does_asset_exist(m_path) else tools.create_asset("M_EchoLeaking", ambient, unreal.Material,unreal.MaterialFactoryNew())
decal.set_editor_property("blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT)
decal.set_editor_property("material_domain",unreal.MaterialDomain.MD_DEFERRED_DECAL)
edit.delete_all_material_expressions(decal)
for suffix, srgb, point, output, channel in (
    ("Color",True,(0,0),"RGB",unreal.MaterialProperty.MP_BASE_COLOR),
    ("Opacity",False,(0,260),"R",unreal.MaterialProperty.MP_OPACITY),
):
    sample=edit.create_material_expression(decal,unreal.MaterialExpressionTextureSample,*point)
    sample.set_editor_property("texture",imported_texture(suffix,srgb))
    sample.set_editor_property("sampler_type",unreal.MaterialSamplerType.SAMPLERTYPE_COLOR if srgb else unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    assert edit.connect_material_property(sample,output,channel)
edit.recompile_material(decal)
assert lib.save_loaded_asset(decal)
for i, x in enumerate((-1600,-850,-240),1):
    stain = actors.spawn_actor_from_class(unreal.DecalActor,unreal.Vector(x,1588,-260),unreal.Rotator(yaw=90))
    stain.set_actor_label(f"Tunnel seepage stain {i}")
    stain.set_folder_path("EchoFacility/Basement")
    stain.tags=[tag]
    comp=stain.get_component_by_class(unreal.DecalComponent)
    comp.set_decal_material(decal)
    comp.set_editor_property("decal_size",unreal.Vector(22,66,67))
    log(stain,"Applied ambientCG Leaking 001 at plausible waterproofing seams")

def commit(dt):
    global elapsed
    elapsed+=dt
    if elapsed<3:
        return
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.SystemLibrary.execute_console_command(world,"BUILDPATHS")
    assert levels.save_current_level()
    (root/"AI/echo_approved_asset_changes.json").write_text(json.dumps(changes,indent=2)+"\n",encoding="utf-8")
    runpy.run_path(str(root/"AI/export_asset_manifest.py"),run_name="__main__")
    unreal.log(f"[EchoApproved] Saved {len(changes)} asset and actor changes")
    runpy.run_path(str(root/"AI/scripts/audit_echo_asset_sources.py"),run_name="__main__")

elapsed=0
handle=unreal.register_slate_post_tick_callback(commit)



