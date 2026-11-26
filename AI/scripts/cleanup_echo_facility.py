"""Apply the Echo facility cleanup and write an actor-level change log."""
import json
from pathlib import Path
import runpy
import unreal

root = Path(unreal.Paths.project_dir())
lib = unreal.EditorAssetLibrary
edit = unreal.MaterialEditingLibrary
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
tools = unreal.AssetToolsHelpers.get_asset_tools()
helper = runpy.run_path(str(root / "Tools/ApplyShopStreetSurfaces.py"))
get_or_create = helper["get_or_create"]
master = lib.load_asset("/Game/Assets/Surfaces/M_Surface_Master")
map_path = "/Game/Maps/L_EchoProtocol_Facility"
world = editor.get_editor_world()
if world.get_path_name().split(".")[0] != map_path:
    assert levels.load_level(map_path)
rows = []


def record(actor, problem, change):
    name = actor.get_actor_label() if isinstance(actor, unreal.Actor) else str(actor)
    rows.append(dict(actor=name, path=actor.get_path_name() if isinstance(actor, unreal.Actor) else name,
                     problem=problem, change=change))


def texture(scan, channel):
    folder = f"/Game/Assets/Surfaces/{scan}"
    name = f"T_{scan}_{channel}"
    asset = lib.load_asset(f"{folder}/{name}") if lib.does_asset_exist(f"{folder}/{name}") else None
    if not asset:
        filename = next((root / f"SourceArt/PolyHaven/{scan}").glob(f"{scan}_{channel}_2k.*"))
        task = unreal.AssetImportTask()
        task.filename = str(filename)
        task.destination_name = name
        task.destination_path = folder
        task.automated = True
        tools.import_asset_tasks([task])
        asset = lib.load_asset(f"{folder}/{name}")
    assert isinstance(asset, unreal.Texture2D), (scan, channel)
    asset.set_editor_property("srgb", channel == "diff")
    if channel == "nor_dx":
        asset.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
    elif channel != "diff":
        asset.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
    lib.set_metadata_tag(asset, "AI_Source", f"https://polyhaven.com/a/{scan}")
    lib.set_metadata_tag(asset, "AI_License", "CC0-1.0")
    assert lib.save_loaded_asset(asset)
    return asset


def instance(name, maps, size):
    asset = get_or_create("/Game/Assets/Surfaces/EchoFacility", "MI_Echo" + name,
                          unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew)
    edit.set_material_instance_parent(asset, master)
    for key, value in maps.items():
        edit.set_material_instance_texture_parameter_value(asset, key, value)
    for key, value in dict(RealSizeMeters=size, UseWorldXY=0, SecondaryBlend=0.12,
                           DirtMaskStrength=0.35).items():
        edit.set_material_instance_scalar_parameter_value(asset, key, value)
    edit.update_material_instance(asset)
    assert lib.save_loaded_asset(asset)
    return asset


steel_d = texture("metal_plate_02", "diff")
steel_n = texture("metal_plate_02", "nor_dx")
steel_r = texture("metal_plate_02", "rough")

fabric_d = texture("terlenka", "diff")
fabric_n = texture("terlenka", "nor_dx")
fabric_r = texture("terlenka", "rough")

def base_maps(diff, normal, rough):
    return dict(BaseColor=diff, NormalMap=normal, RoughnessMap=rough, SecondaryColor=diff)


steel = instance("Steel", base_maps(steel_d, steel_n, steel_r), 2)
fabric = instance("Fabric", base_maps(fabric_d, fabric_n, fabric_r), 3)
concrete_maps = {key: lib.load_asset(f"/Game/Assets/Surfaces/ConcreteFloor/T_ConcreteFloor_2K_{suffix}")
                 for key, suffix in (("BaseColor", "D"), ("NormalMap", "N"), ("RoughnessMap", "R"), ("SecondaryColor", "D"))}
concrete = instance("Concrete", concrete_maps, 2.1)

world = editor.get_editor_world()
for actor in actors.get_all_level_actors():
    if unreal.Name("EchoFacilityGenerated") not in actor.tags:
        continue
    label = actor.get_actor_label()
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    if component:
        if any(token in label.lower() for token in ("vent ", "guard", "ladder rung", "server rack", "cabinet", "fire escape", "raised deck")):
            component.set_material(0, steel)
            record(actor, "Concrete or plaster on a metal service assembly", "Applied Poly Haven Metal Plate 02")
        elif component.get_material(0) and component.get_material(0).get_name() == "MI_ConcreteFloor":
            component.set_material(0, concrete)
            record(actor, "World XY projection streaked vertical faces",
                   "Used the module’s metre-scaled face UVs for Poly Haven concrete")
    lamp = actor.get_component_by_class(unreal.PointLightComponent)
    if lamp and "Utility tunnel" not in label:
        lamp.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        lamp.set_editor_property("cast_shadows", True)
        lamp.set_editor_property("intensity", 340.0 if "fixture" in label and "Helipad" not in label else 180.0)
        lamp.set_editor_property("attenuation_radius", 780.0)
        record(actor, "Long-range unshadowed lights illuminated adjacent rooms through walls",
               "Enabled shadowing and reduced the light’s range and output")

hdri = lib.load_asset("/Game/Assets/Surfaces/urban_courtyard_02/T_UrbanCourtyard02_HDR")
assert isinstance(hdri, unreal.TextureCube)
sky_material = get_or_create("/Game/Assets/Surfaces/urban_courtyard_02", "M_EchoSky",
                             unreal.Material, unreal.MaterialFactoryNew)
edit.delete_all_material_expressions(sky_material)
sky_material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
sky_material.set_editor_property("two_sided", True)
sky_material.set_editor_property("is_sky", True)
ray = edit.create_material_expression(sky_material, unreal.MaterialExpressionCameraVectorWS, -500, 0)
reverse = edit.create_material_expression(sky_material, unreal.MaterialExpressionMultiply, -320, 0)
reverse.set_editor_property("const_b", -1.0)
cube = edit.create_material_expression(sky_material, unreal.MaterialExpressionTextureSample, -120, 0)
cube.set_editor_property("texture", hdri)
cube.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
assert edit.connect_material_expressions(ray, "", reverse, "A")
assert edit.connect_material_expressions(reverse, "", cube, "UVs")
assert edit.connect_material_property(cube, "RGB", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
edit.recompile_material(sky_material)
assert lib.save_loaded_asset(sky_material)

for actor in actors.get_all_level_actors():
    if isinstance(actor, unreal.SkyAtmosphere) and actor.get_actor_label() == "Sky atmosphere":
        record(actor, "Procedural sky had no Poly Haven HDRI", "Replaced with a photographic HDRI sky dome")
        assert actors.destroy_actor(actor)
    if actor.get_actor_label() == "Exterior ambient light":
        sky = actor.get_component_by_class(unreal.SkyLightComponent)
        sky.set_editor_property("real_time_capture", False)
        sky.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
        sky.set_cubemap(hdri)
        sky.set_editor_property("intensity", 0.6)
        record(actor, "Sky light was sampling the procedural sky", "Set the Poly Haven Urban Courtyard 02 cubemap")
    if actor.get_actor_label() == "Exterior daylight":
        sun = actor.get_component_by_class(unreal.DirectionalLightComponent)
        sun.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        sun.set_editor_property("intensity", 3.2)
        sun.set_editor_property("light_source_angle", 2.0)
        record(actor, "Overbright direct lighting made roof materials hard to read", "Set movable daylight to 3.2 lux")

dome = next((a for a in actors.get_all_level_actors() if a.get_actor_label() == "Echo HDRI sky"), None)
if not dome:
    dome = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(2400,1600,0))
    dome.set_actor_label("Echo HDRI sky")
    dome.set_folder_path("EchoFacility/Services")
dome.set_actor_scale3d(unreal.Vector(80,80,80))
mesh = dome.get_component_by_class(unreal.StaticMeshComponent)
mesh.set_static_mesh(lib.load_asset("/Engine/EngineSky/SM_SkySphere"))
mesh.set_material(0, sky_material)
mesh.set_collision_profile_name("NoCollision")
mesh.set_editor_property("cast_shadow", False)
record(dome, "Map needed a photographic background visible from the roof",
       "Used an unlit Poly Haven HDRI sky shell at scale 80 so it encloses the facility")

# Use the existing first-person body geometry, preserving its mesh, animation and controls.
pawn_source = "/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"
mode_source = "/Game/FirstPerson/Blueprints/BP_FirstPersonGameMode"
echo_folder = "/Game/EchoProtocol"
pawn_path = echo_folder + "/BP_EchoFacilityCharacter"
mode_path = echo_folder + "/BP_EchoFacilityGameMode"
blueprint = lib.load_asset(pawn_path) if lib.does_asset_exist(pawn_path) else lib.duplicate_asset(pawn_source, pawn_path)
mode = lib.load_asset(mode_path) if lib.does_asset_exist(mode_path) else lib.duplicate_asset(mode_source, mode_path)
subobjects = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
functions = unreal.SubobjectDataBlueprintFunctionLibrary
changed = []
for handle in subobjects.k2_gather_subobject_data_for_blueprint(blueprint):
    data = functions.get_data(handle)
    component = functions.get_object_for_blueprint(data, blueprint)
    if isinstance(component, unreal.SkeletalMeshComponent):
        for index in range(component.get_num_materials()):
            component.set_material(index, fabric if index == 0 else steel)
        changed.append(component.get_name())
        record(component.get_path_name(), "First-person template body used Manny materials",
               "Overrode the body slots with Poly Haven woven fabric and steel")
assert changed, "No first-person body component templates updated"
unreal.BlueprintEditorLibrary.compile_blueprint(blueprint)
assert lib.save_loaded_asset(blueprint)
pawn_class = lib.load_blueprint_class(pawn_path)
mode_class = lib.load_blueprint_class(mode_path)
unreal.get_default_object(mode_class).set_editor_property("default_pawn_class", pawn_class)
assert lib.save_loaded_asset(mode)
world.get_world_settings().set_editor_property("default_game_mode", mode_class)
record("Facility game mode", "Body materials are shared with other maps", "Assigned facility-only character and game mode copies")
def save_after_load(dt):
    global save_elapsed
    save_elapsed += dt
    if save_elapsed < 3:
        return
    unreal.unregister_slate_post_tick_callback(save_handle)
    unreal.SystemLibrary.execute_console_command(world, "BUILDPATHS")
    assert levels.save_current_level()
    (root / "AI/echo_cleanup_fixes.json").write_text(json.dumps(rows, indent=2)+"\n", encoding="utf-8")
    unreal.log(f"[EchoCleanup] Saved {len(rows)} actor/asset fixes")
    unreal.SystemLibrary.quit_editor()

save_elapsed = 0
save_handle = unreal.register_slate_post_tick_callback(save_after_load)

