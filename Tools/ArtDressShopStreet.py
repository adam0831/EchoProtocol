"""Dress the playable shop street using the approved environment catalog."""
from pathlib import Path
import json
import runpy

import unreal

root = Path(unreal.Paths.project_dir())
catalog = {row.get("original_name"): row for row in json.loads(
    (root / "AI/asset_manifest.json").read_text(encoding="utf-8"))["assets"] if row.get("size_cm")}
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert levels.load_level("/Game/Maps/L_Xinyi_ShopStreet")
tag = unreal.Name("ShopStreetArt")
existing = editor.get_all_level_actors()
for actor in existing:
    if tag in actor.tags:
        editor.destroy_actor(actor)
existing = editor.get_all_level_actors()
count = 0

library = unreal.EditorAssetLibrary
hdri_folder = "/Game/Assets/Surfaces/urban_courtyard_02"
hdri_path = hdri_folder + "/T_UrbanCourtyard02_HDR"
if not library.does_asset_exist(hdri_path):
    task = unreal.AssetImportTask()
    task.filename = str(root / "SourceArt/PolyHaven/urban_courtyard_02/urban_courtyard_02_2k.hdr")
    task.destination_path = hdri_folder
    task.destination_name = "T_UrbanCourtyard02_HDR"
    task.automated = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
hdri = library.load_asset(hdri_path)
assert isinstance(hdri, unreal.TextureCube), hdri
for key, value in {
    "AI_Tags": "HDRI, 商店街, 天光", "AI_Desc": "陰天都市廣場環境光",
    "AI_Source": "https://polyhaven.com/a/urban_courtyard_02", "AI_License": "CC0-1.0",
}.items():
    library.set_metadata_tag(hdri, key, value)
assert library.save_loaded_asset(hdri)

paving = library.load_asset("/Game/Assets/Surfaces/BrickPavement02/M_BrickPavement02")
assert isinstance(paving, unreal.MaterialInterface)
paving_count = 0
for actor in existing:
    pos = actor.get_actor_location()
    if (not isinstance(actor, unreal.StaticMeshActor) or unreal.Name("Blockout") not in actor.tags
            or pos.z >= 0 or pos.y not in (2600, 3400)):
        continue
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    mesh = component.get_editor_property("static_mesh")
    if mesh and mesh.get_name() == "SM_BO_Floor_400x400":
        component.set_material(0, paving)
        paving_count += 1
assert paving_count == 40, paving_count


def spawn(cls, label, position, pitch=0, yaw=0):
    global count
    actor = editor.spawn_actor_from_class(cls, unreal.Vector(*position), unreal.Rotator(pitch=pitch, yaw=yaw))
    assert actor, label
    actor.set_actor_label(label)
    actor.set_folder_path("ShopStreet/EnvironmentArt")
    actor.tags = [tag]
    count += 1
    return actor


def prop(key, label, x, y, z, yaw=0, solid=False):
    mesh = unreal.EditorAssetLibrary.load_asset(catalog[key]["path"])
    bounds = mesh.get_bounding_box()
    anchor = unreal.Vector((bounds.min.x+bounds.max.x)/2, (bounds.min.y+bounds.max.y)/2, bounds.min.z)
    offset = unreal.MathLibrary.rotate_angle_axis(anchor, yaw, unreal.Vector(0, 0, 1))
    position = unreal.Vector(x, y, z) - offset
    actor = spawn(unreal.StaticMeshActor, label, (position.x, position.y, position.z), yaw=yaw)
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(mesh), key
    component.set_collision_profile_name("BlockAll" if solid else "NoCollision")
    return actor


for side, front, yaw, signs in (
    (1, 3400, 0, ("MARKET", "COFFEE", "PHARMACY")),
    (-1, 2600, 180, ("BAKERY", "BOOKS", "TEA ROOM")),
):
    for block, left in enumerate((400, 3200, 6000)):
        for bay in range(5):
            x = left + 200 + bay*300
            if bay > 0:
                prop("wall_window_centered_large_01", "Shopfront | plaster surround", x, front-side*11, 0, yaw)
                prop("window_centered_large_01", "Shopfront | framed glass", x, front-side*22, 45, yaw)
            prop("wall_window_centered_double_02", "Upper facade | window surround", x, front-side*11, 300, yaw)
            prop("window_centered_double_02", "Upper facade | framed window", x, front-side*23, 348, yaw)
            prop("cornice_standard_standard_01", "Upper facade | cornice", x, front-side*12, 582, yaw)
            prop("cornice_standard_standard_01", "Shopfront | sill band", x, front-side*12, 273, yaw)
        sign_yaw = -90 if side > 0 else 90
        sign = spawn(unreal.TextRenderActor, "Shop sign | " + signs[block],
                     (left+200, front-side*24, 255), yaw=sign_yaw)
        text = sign.get_component_by_class(unreal.TextRenderComponent)
        text.set_text(signs[block])
        text.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
        text.set_editor_property("world_size", 29)
        text.set_text_render_color(unreal.Color(237, 230, 208, 255))
        # Recess the framed panels into the wall and keep the open doorway bay clear.
        for depth in (250, 1450):
            fill = spawn(unreal.PointLight, "Interior | ceiling bounce",
                         (left+460, front+side*depth, 258))
            lighting = fill.get_component_by_class(unreal.PointLightComponent)
            lighting.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
            lighting.set_editor_property("intensity", 780.0)
            lighting.set_editor_property("attenuation_radius", 510.0)
            lighting.set_editor_property("light_color", unreal.Color(255, 224, 183, 255))
            lighting.set_editor_property("cast_shadows", False)
        lamp_x = left + 1710
        prop("street_lamp_02_1k", "Street fixture | wall lamp", left+343, front-side*33, 164, yaw)
        prop("seat_bench", "Street fixture | seat", lamp_x, front+side*260, 45, 90)
        for leg in (-74, 74):
            prop("legs_single", "Street fixture | seat support", lamp_x, front+side*(260+leg), 0, 90)

for x, y, yaw in ((780, 2750, 90), (1480, 3260, 90), (2880, 3240, 90),
                  (4280, 3220, 90), (5680, 3190, 90), (7080, 3180, 90)):
    prop("concrete_road_barrier_02_1k", "Street fixture | concrete barrier", x+34, y, 0, yaw, solid=True)

for actor in existing:
    light = actor.get_component_by_class(unreal.DirectionalLightComponent)
    if light:
        actor.set_actor_rotation(unreal.Rotator(pitch=-35, yaw=146), False)
        light.set_editor_property("intensity", 3.2)
        light.set_editor_property("use_temperature", True)
        light.set_editor_property("temperature", 5650.0)
        light.set_editor_property("light_source_angle", 3.0)
    sky = actor.get_component_by_class(unreal.SkyLightComponent)
    if sky:
        sky.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        sky.set_editor_property("real_time_capture", False)
        sky.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
        sky.set_cubemap(hdri)
        sky.set_editor_property("intensity", 1.35)

post = spawn(unreal.PostProcessVolume, "Daylight | fixed exposure", (0, 0, 0))
post.set_editor_property("unbound", True)
post.set_editor_property("priority", 20.0)
settings = post.get_editor_property("settings")
for key, value in {
    "auto_exposure_min_brightness": 0.5,
    "auto_exposure_max_brightness": 0.5,
    "bloom_intensity": 0.18,
    "ambient_occlusion_intensity": 0.72,
    "ambient_occlusion_radius": 85.0,
    "vignette_intensity": 0.14,
}.items():
    settings.set_editor_property("override_" + key, True)
    settings.set_editor_property(key, value)
post.set_editor_property("settings", settings)
assert levels.save_current_level()
unreal.log(f"[ShopVerify] Saved {count} art and lighting actors and {paving_count} pavement tiles")
runpy.run_path(str(root / "AI/export_asset_manifest.py"), run_name="__main__")
