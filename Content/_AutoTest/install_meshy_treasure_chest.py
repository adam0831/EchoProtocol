"""Import the supplied Meshy chest and place it at a supported library location."""
import json
from pathlib import Path
import runpy
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
SOURCE = ROOT / "SourceArt/Meshy/TreasureChest"
FOLDER = "/Game/Assets/Meshy/Props/TreasureChest"
NAME = "SM_Meshy_TreasureChest"
TAG = "MansionLibraryMeshyChest"
ORIGINAL = "Meshy_AI_One_original_low_poly_treasure_chest_as_20261126_texture_fbx.zip"
LICENSE = "Meshy generated model; attribution recorded; account-specific license unconfirmed"
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector


def imported(name, extension, options=None):
    path = f"{FOLDER}/{name}"
    if not LIB.does_asset_exist(path):
        task = unreal.AssetImportTask()
        task.filename = str(SOURCE / (name + extension))
        task.destination_path = FOLDER
        task.destination_name = name
        task.automated = True
        task.replace_existing = False
        task.save = False
        if options:
            task.options = options
        TOOLS.import_asset_tasks([task])
    asset = LIB.load_asset(path)
    assert asset, path
    return asset


def provenance(asset, description):
    for key,value in (
            ("AI_Source", "Meshy AI, user-provided FBX export, 2026-11-26"),
            ("AI_OriginalName", ORIGINAL), ("AI_License", LICENSE), ("AI_Creator", "Meshy"),
            ("AI_OriginalId", "meshy/treasure_chest_20261126"), ("AI_Tags", "mansion, library, treasure chest, antique, wood, metal"),
            ("AI_Desc", description)):
        LIB.set_metadata_tag(asset, key, value)
    assert LIB.save_loaded_asset(asset, False)


def build_material():
    definitions = [
        ("D", "BaseColorMap", unreal.MaterialProperty.MP_BASE_COLOR, "RGB", True,
         unreal.TextureCompressionSettings.TC_DEFAULT, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
        ("N", "NormalMap", unreal.MaterialProperty.MP_NORMAL, "RGB", False,
         unreal.TextureCompressionSettings.TC_NORMALMAP, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),
        ("R", "RoughnessMap", unreal.MaterialProperty.MP_ROUGHNESS, "R", False,
         unreal.TextureCompressionSettings.TC_MASKS, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS),
        ("M", "MetallicMap", unreal.MaterialProperty.MP_METALLIC, "R", False,
         unreal.TextureCompressionSettings.TC_MASKS, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS),
    ]
    material_path = FOLDER + "/M_Meshy_TreasureChest"
    material = LIB.load_asset(material_path) if LIB.does_asset_exist(material_path) else TOOLS.create_asset(
        "M_Meshy_TreasureChest", FOLDER, unreal.Material, unreal.MaterialFactoryNew())
    EDIT.delete_all_material_expressions(material)
    maps = []
    for index,(suffix, param, channel, output, srgb,compression,sampler) in enumerate(definitions):
        name = f"T_Meshy_TreasureChest_{suffix}"
        texture = imported(name, ".png")
        assert isinstance(texture, unreal.Texture2D)
        texture.set_editor_property("srgb", srgb)
        texture.set_editor_property("compression_settings", compression)
        if suffix == "N":
            texture.set_editor_property("flip_green_channel", True)
        provenance(texture, f"Meshy 寶箱原始 {param} 貼圖")
        sample = EDIT.create_material_expression(material, unreal.MaterialExpressionTextureSampleParameter2D,-520,index*220)
        sample.set_editor_property("parameter_name",param)
        sample.set_editor_property("texture",texture)
        sample.set_editor_property("sampler_type",sampler)
        assert EDIT.connect_material_property(sample,output,channel), param
        maps.append(dict(path=texture.get_path_name(),parameter=param, srgb=srgb))
    EDIT.recompile_material(material)
    provenance(material,"Meshy 寶箱 PBR 貼圖材質")
    instance_path=FOLDER+"/MI_Meshy_TreasureChest"
    instance=LIB.load_asset(instance_path) if LIB.does_asset_exist(instance_path) else TOOLS.create_asset(
        "MI_Meshy_TreasureChest",FOLDER,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    EDIT.set_material_instance_parent(instance,material)
    EDIT.update_material_instance(instance)
    provenance(instance,"木材及金屬寶箱材質實例")
    return instance,maps


def install():
    world = EDITOR.get_editor_world()
    assert world.get_name() == "L_EchoProtocol_Mansion_Landscape",world.get_name()
    material,maps = build_material()
    options=unreal.FbxImportUI()
    options.set_editor_property("automated_import_should_detect_type",False)
    options.set_editor_property("mesh_type_to_import",unreal.FBXImportType.FBXIT_STATIC_MESH)
    options.set_editor_property("import_mesh",True)
    options.set_editor_property("import_materials",False)
    options.set_editor_property("import_textures",False)
    data=options.static_mesh_import_data
    data.set_editor_property("combine_meshes",True)
    data.set_editor_property("generate_lightmap_u_vs",True)
    data.set_editor_property("auto_generate_collision",False)
    mesh=imported(NAME,".fbx",options)
    assert isinstance(mesh,unreal.StaticMesh)
    assert mesh.get_num_triangles(0) == 976, mesh.get_num_triangles(0)
    bounds=mesh.get_bounding_box()
    extent=bounds.max-bounds.min
    assert abs(extent.z-100) < 1.0 and min(extent.x,extent.y)>95 and max(extent.x,extent.y)<105,extent
    assert abs(bounds.min.z)<.3,bounds.min
    for idx,_ in enumerate(mesh.get_editor_property("static_materials")):
        mesh.set_material(idx,material)
    mesh.get_editor_property("body_setup").set_editor_property("collision_trace_flag",unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    provenance(mesh,"原始 Meshy 收藏寶箱，底部中心原點，保持原尺寸和 UV")
    current=[actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag(TAG)]
    assert len(current)<=1,current
    if current:
        actor=current[0]
    else:
        chosen=None
        for x,y in ((1680,560),(1680,690),(1740,600),(1680,810),(1780,800)):
            supports=[]
            for dx,dy in ((0,0),(-38,-38),(-38,38),(38,-38),(38,38)):
                hit=unreal.SystemLibrary.line_trace_single_by_profile(world,V(x+dx,y+dy,35),V(x+dx,y+dy,-12),
                    "Pawn",True,[],unreal.DrawDebugTrace.NONE,True)
                if not hit:
                    break
                t=hit.to_tuple()
                supports.append((t[5].z,t[9].get_actor_label()))
            if len(supports)!=5 or max(p[0] for p in supports)-min(p[0] for p in supports)>.5 or abs(supports[0][0])>6:
                continue
            z=supports[0][0]
            half=V(extent.x/2+9,extent.y/2+9,extent.z/2-2)
            center=V(x,y,z+extent.z/2+2)
            hit=unreal.SystemLibrary.box_trace_single_by_profile(world,center,center+V(0,0,.4),half,unreal.Rotator(),
                "Pawn",True,[],unreal.DrawDebugTrace.NONE,True)
            if not hit:
                chosen=(x,y,z)
                break
        assert chosen,"No free, floor-supported chest spot in the library"
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*chosen),unreal.Rotator())
        actor.set_actor_label("Library treasure chest - Meshy")
        actor.set_folder_path("Mansion/Library")
        actor.tags=[TAG,"MeshyUserAsset"]
    component=actor.static_mesh_component
    component.set_static_mesh(mesh)
    component.set_collision_profile_name("BlockAll")
    actor.set_actor_scale3d(V(1,1,1))
    # Save the map only after all the asset and placement assertions passed.
    LEVELS.save_current_level()
    runpy.run_path(str(ROOT/"AI/export_asset_manifest.py"))["export_manifest"]()
    location=actor.get_actor_location()
    result=dict(actor=actor.get_actor_label(),mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),
                size_cm=[round(extent.x,2),round(extent.y,2),round(extent.z,2)],
                location_cm=[location.x,location.y,location.z],scale=[1,1,1],
                material=material.get_path_name(),textures=maps,license=LICENSE,
                reason="An antique storage chest displayed beside the library wall, off the central walking aisle.")
    (ROOT/"AI/test_runs/meshy_chest_install.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    unreal.log("[MeshyChest] Imported PBR chest, saved library placement and manifest.")


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
