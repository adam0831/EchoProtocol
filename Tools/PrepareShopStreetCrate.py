"""Import and register the single shop-street crate, then place its graybox."""
import json
from pathlib import Path
import runpy
import tempfile

import unreal

root = Path(unreal.Paths.project_dir()).resolve()
source = root / "SourceArt/OpenGameArt/Crate1"
folder = "/Game/Assets/Props/WoodenCrate01"
source_url = "https://opengameart.org/content/cc0-crates-wooden-pallet"
library = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
edit = unreal.MaterialEditingLibrary
mesh_path = folder + "/SM_WoodenCrate01"
tag = "TODO:木箱試換"


def import_asset(filename, name, options=None):
    path = f"{folder}/{name}"
    if not library.does_asset_exist(path):
        task = unreal.AssetImportTask()
        task.filename = str(filename)
        task.destination_path = folder
        task.destination_name = name
        task.automated = True
        if options:
            task.options = options
        tools.import_asset_tasks([task])
    asset = library.load_asset(path)
    assert asset, path
    return asset


def register(asset, desc):
    for key, value in {
        "AI_Tags": "木箱, 掩體, 商店街", "AI_Desc": desc,
        "AI_Source": source_url, "AI_License": "CC0-1.0",
    }.items():
        library.set_metadata_tag(asset, key, value)
    assert library.save_loaded_asset(asset, only_if_is_dirty=False), asset.get_path_name()


if library.does_asset_exist(mesh_path):
    mesh = library.load_asset(mesh_path)
else:
    # The source OBJ is authored in metres. The legacy OBJ importer reads centimetres.
    with tempfile.TemporaryDirectory() as temp:
        obj = Path(temp) / "SM_WoodenCrate01.obj"
        lines = (source / "Crate1.obj").read_text(encoding="utf-8").splitlines()
        obj.write_text("\n".join(
            "v " + " ".join(str(float(value) * 100) for value in line.split()[1:]) if line.startswith("v ") else line
            for line in lines
        ) + "\n", encoding="utf-8")
        options = unreal.FbxImportUI()
        options.import_materials = False
        options.import_textures = False
        options.import_as_skeletal = False
        mesh = import_asset(obj, "SM_WoodenCrate01", options)
assert isinstance(mesh, unreal.StaticMesh)
bounds = mesh.get_bounding_box()
size = bounds.max - bounds.min
assert all(85 <= getattr(size, axis) <= 115 for axis in "xyz"), size

base = import_asset(source / "Crate01.png", "T_WoodenCrate01_D")
normal = import_asset(source / "Crate01_NRM.png", "T_WoodenCrate01_N")
normal.set_editor_property("srgb", False)
normal.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
normal.set_editor_property("flip_green_channel", True)
register(base, "舊木箱基色")
register(normal, "舊木箱法線")
material_name = "M_WoodenCrate01"
material_path = folder + "/" + material_name
if library.does_asset_exist(material_path):
    material = library.load_asset(material_path)
else:
    material = tools.create_asset(material_name, folder, unreal.Material, unreal.MaterialFactoryNew())
edit.delete_all_material_expressions(material)
material.set_editor_property("used_with_nanite", True)
for y, texture, sampler, prop in (
    (0, base, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, unreal.MaterialProperty.MP_BASE_COLOR),
    (260, normal, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, unreal.MaterialProperty.MP_NORMAL),
):
    sample = edit.create_material_expression(material, unreal.MaterialExpressionTextureSample, -350, y)
    sample.set_editor_property("texture", texture)
    sample.set_editor_property("sampler_type", sampler)
    assert edit.connect_material_property(sample, "", prop)
rough = edit.create_material_expression(material, unreal.MaterialExpressionConstant, -350, 520)
rough.set_editor_property("r", 0.78)
assert edit.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
edit.recompile_material(material)
register(material, "舊木箱不透明材質")
mesh.set_material(0, material)
mesh_editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
mesh_editor.remove_collisions(mesh)
assert mesh_editor.add_simple_collisions(mesh, unreal.ScriptCollisionShapeType.BOX) >= 0
register(mesh, "商店街試換用舊木箱")

runpy.run_path(str(root / "AI/export_asset_manifest.py"), run_name="__main__")
(root / "AI/replace_map.json").write_text(
    json.dumps({tag: mesh.get_path_name()}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert levels.load_level("/Game/Maps/L_Xinyi_ShopStreet")
matches = [actor for actor in actors.get_all_level_actors() if unreal.Name(tag) in actor.tags]
assert len(matches) <= 1, matches
if not matches:
    graybox = library.load_asset("/Game/Blockout/SM_BO_Crate_100/StaticMeshes/SM_BO_Crate_100")
    assert graybox
    actor = actors.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(1290, 3130, 0), unreal.Rotator())
    actor.set_actor_label("Shop Street | Wooden crate trial")
    actor.set_folder_path("ShopStreet/PropTrial")
    actor.tags = [unreal.Name(tag)]
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(graybox)
    component.set_collision_profile_name("BlockAll")
    assert levels.save_current_level()
unreal.log(f"[CrateTrial] Prepared 1 placeholder and source mesh {size}")
