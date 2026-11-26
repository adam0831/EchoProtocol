"""Build the Windows shop-street material pass from measured Poly Haven scans."""
from collections import Counter
from pathlib import Path
import random
import runpy

import unreal


ROOT = Path(unreal.Paths.project_dir())
SURFACES = "/Game/Assets/Surfaces"
MAP = "/Game/Maps/L_Xinyi_ShopStreet"
LIBRARY = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
SCANS = {
    "RedBrick": ("red_brick", "紅磚牆", 1.4),
    "GreyPlaster": ("grey_plaster", "灰泥牆", 1.0),
    "ConcreteFloor": ("concrete_floor", "混凝土地面", 2.1),
    "Asphalt02": ("asphalt_02", "柏油路面", 3.0),
}
CHANNELS = {
    "D": ("diff", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
    "N": ("nor_dx", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),
    "R": ("rough", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS),
}


def save(asset, description, scan_id=None):
    LIBRARY.set_metadata_tag(asset, "AI_Tags", "表面, PBR, 商店街")
    LIBRARY.set_metadata_tag(asset, "AI_Desc", description)
    if scan_id:
        LIBRARY.set_metadata_tag(asset, "AI_Source", f"https://polyhaven.com/a/{scan_id}")
        LIBRARY.set_metadata_tag(asset, "AI_License", "CC0-1.0")
    if not LIBRARY.save_loaded_asset(asset, only_if_is_dirty=False):
        raise RuntimeError(f"Cannot save {asset.get_path_name()}")


def textures_for(name, scan_id, description):
    textures = {}
    folder = f"{SURFACES}/{name}"
    for channel, (original, _) in CHANNELS.items():
        package_name = f"T_{name}_2K_{channel}"
        path = f"{folder}/{package_name}"
        texture = LIBRARY.load_asset(path) if LIBRARY.does_asset_exist(path) else None
        if texture is None:
            filename = ROOT / "SourceArt" / "PolyHaven" / scan_id / f"{scan_id}_{original}_2k.jpg"
            if not filename.is_file():
                raise FileNotFoundError(filename)
            task = unreal.AssetImportTask()
            task.filename = str(filename)
            task.destination_path = folder
            task.destination_name = package_name
            task.automated = True
            TOOLS.import_asset_tasks([task])
            texture = LIBRARY.load_asset(path)
        if not isinstance(texture, unreal.Texture2D):
            raise RuntimeError(f"Expected texture at {path}")
        texture.set_editor_property("srgb", channel == "D")
        if channel == "N":
            texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        elif channel == "R":
            texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_MASKS)
        save(texture, f"{description} 2K・{dict(D='基色', N='法線', R='粗糙度')[channel]}", scan_id)
        textures[channel] = texture
    return textures


def get_or_create(folder, name, cls, factory):
    path = f"{folder}/{name}"
    asset = LIBRARY.load_asset(path) if LIBRARY.does_asset_exist(path) else TOOLS.create_asset(name, folder, cls, factory())
    if not isinstance(asset, cls):
        raise RuntimeError(f"Expected {cls.__name__} at {path}")
    return asset


def build_master(defaults, dirt):
    material = get_or_create(SURFACES, "M_Surface_Master", unreal.Material, unreal.MaterialFactoryNew)
    material.set_editor_property("used_with_nanite", True)
    EDIT.delete_all_material_expressions(material)

    def node(kind, x, y, **properties):
        cls = getattr(unreal, "MaterialExpression" + kind)
        expression = EDIT.create_material_expression(material, cls, x, y)
        for name, value in properties.items():
            expression.set_editor_property(name, value)
        return expression

    def link(source, target, slot, output=""):
        if not EDIT.connect_material_expressions(source, output, target, slot):
            raise RuntimeError(f"Cannot connect {source.get_name()}.{output} to {target.get_name()}.{slot}")

    def scalar(name, value, x, y):
        return node("ScalarParameter", x, y, parameter_name=name, default_value=value)

    local_uv = node("TextureCoordinate", -1100, 0)
    world = node("WorldPosition", -1300, 240)
    xy = node("ComponentMask", -1100, 240, r=True, g=True, b=False, a=False)
    link(world, xy, "")
    world_meters = node("Divide", -880, 240, const_b=100.0)
    link(xy, world_meters, "A")
    uv = node("LinearInterpolate", -650, 0)
    link(local_uv, uv, "A")
    link(world_meters, uv, "B")
    use_world_xy = scalar("UseWorldXY", 0, -880, 440)
    link(use_world_xy, uv, "Alpha")
    uv_scaled = node("Divide", -400, 0)
    link(uv, uv_scaled, "A")
    link(scalar("RealSizeMeters", 1, -650, 230), uv_scaled, "B")

    def sample(name, texture, sampler, coords, x, y):
        expression = node("TextureSampleParameter2D", x, y, parameter_name=name,
                          texture=texture, sampler_type=sampler)
        link(coords, expression, "")
        return expression

    base = sample("BaseColor", defaults["D"], CHANNELS["D"][1], uv_scaled, -140, 0)
    normal = sample("NormalMap", defaults["N"], CHANNELS["N"][1], uv_scaled, -140, 270)
    rough = sample("RoughnessMap", defaults["R"], CHANNELS["R"][1], uv_scaled, -140, 530)
    macro_uv = node("Divide", -430, 870, const_b=4.3)
    link(uv, macro_uv, "A")
    secondary = sample("SecondaryColor", dirt, CHANNELS["D"][1], macro_uv, -140, 850)
    mask = node("Multiply", 170, 820)
    link(secondary, mask, "A", "R")
    link(scalar("DirtMaskStrength", 0.28, -140, 1120), mask, "B")
    weight = node("Multiply", 380, 820)
    link(mask, weight, "A")
    link(scalar("SecondaryBlend", 0.20, 170, 1080), weight, "B")
    alpha = node("Saturate", 570, 820)
    link(weight, alpha, "")
    mix = node("LinearInterpolate", 800, 50)
    link(base, mix, "A")
    link(secondary, mix, "B")
    link(alpha, mix, "Alpha")
    for expression, output, prop in (
        (mix, "", unreal.MaterialProperty.MP_BASE_COLOR),
        (normal, "", unreal.MaterialProperty.MP_NORMAL),
        (rough, "R", unreal.MaterialProperty.MP_ROUGHNESS),
    ):
        if not EDIT.connect_material_property(expression, output, prop):
            raise RuntimeError(f"Cannot connect {prop}")
    EDIT.recompile_material(material)
    save(material, "實尺寸 PBR 主材質・法線、粗糙度與低頻髒污")
    return material


def build_instances():
    maps = {name: textures_for(name, scan_id, description)
            for name, (scan_id, description, _) in SCANS.items()}
    master = build_master(maps["GreyPlaster"], maps["GreyPlaster"]["D"])
    instances = {}
    for name, (scan_id, description, size) in SCANS.items():
        instance = get_or_create(f"{SURFACES}/{name}", f"MI_{name}", unreal.MaterialInstanceConstant,
                                 unreal.MaterialInstanceConstantFactoryNew)
        EDIT.set_material_instance_parent(instance, master)
        for parameter, value in {
            "BaseColor": maps[name]["D"],
            "NormalMap": maps[name]["N"],
            "RoughnessMap": maps[name]["R"],
            "SecondaryColor": maps["GreyPlaster" if name == "RedBrick" else name]["D"],
        }.items():
            EDIT.set_material_instance_texture_parameter_value(instance, parameter, value)
        for parameter, value in {
            "RealSizeMeters": size,
            "UseWorldXY": float(name in ("ConcreteFloor", "Asphalt02")),
            "DirtMaskStrength": 0.35,
            "SecondaryBlend": 0.18,
        }.items():
            EDIT.set_material_instance_scalar_parameter_value(instance, parameter, value)
        EDIT.update_material_instance(instance)
        save(instance, f"{description}・每次重複 {size:g} 公尺", scan_id)
        instances[name] = instance
    return instances


def apply_to_level(instances):
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not levels.load_level(MAP):
        raise RuntimeError(f"Cannot load {MAP}")
    actor_system = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    buildings = sorted(f"{side}_Shop_{number}" for side in ("North", "South") for number in range(1, 4))
    styles = ["RedBrick"] * 3 + ["GreyPlaster"] * 3
    random.Random(8).shuffle(styles)
    facade = dict(zip(buildings, styles))
    counts = Counter()
    cameras = {
        "Player-01": ((1120, 3000, 170), (0, 12, 0)),
        "Player-02": ((5750, 3060, 170), (0, -30, 0)),
        "Player-03": ((1000, 3620, 170), (5, 90, 0)),
    }
    for actor in actor_system.get_all_level_actors():
        if isinstance(actor, unreal.CameraActor) and actor.get_actor_label() in cameras:
            location, (pitch, yaw, roll) = cameras[actor.get_actor_label()]
            actor.set_actor_location(unreal.Vector(*location), False, False)
            actor.set_actor_rotation(unreal.Rotator(pitch=pitch, yaw=yaw, roll=roll), False)
        if not isinstance(actor, unreal.StaticMeshActor) or "Blockout" not in {str(tag) for tag in actor.tags}:
            continue
        mesh = actor.get_component_by_class(unreal.StaticMeshComponent)
        asset = mesh.get_editor_property("static_mesh")
        if asset is None:
            continue
        name = asset.get_name()
        folder = str(actor.get_folder_path()).rsplit("/", 1)[-1]
        location = actor.get_actor_location()
        if name.startswith("SM_BO_Floor"):
            style = "Asphalt02" if location.z < 0 and 2600 < location.y < 3400 else "ConcreteFloor"
        elif name.startswith("SM_BO_Stairs"):
            style = "ConcreteFloor"
        elif name.startswith("SM_BO_Wall"):
            style = facade.get(folder, "GreyPlaster")
        else:
            continue
        for slot in range(mesh.get_num_materials()):
            mesh.set_material(slot, instances[style])
        counts[style] += 1
    if sum(counts.values()) != 783 or not all(counts[name] for name in SCANS):
        raise RuntimeError(f"Unexpected shop-street assignments: {counts}")
    if not levels.save_current_level():
        raise RuntimeError("Could not save shop street")
    unreal.log(f"[ShopSurface] Saved {dict(counts)}; building finishes {facade}")


if __name__ == "__main__":
    apply_to_level(build_instances())
    runpy.run_path(str(ROOT / "AI/export_asset_manifest.py"), run_name="__main__")
