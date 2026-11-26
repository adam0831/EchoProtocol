"""Assign candidate materials to a temporary copy of Shop Street for comparison."""
from pathlib import Path
import unreal

source = "/Game/Maps/L_Xinyi_ShopStreet"
preview = "/Game/Maps/L_Xinyi_ShopStreet_ShaderPreview"
library = unreal.EditorAssetLibrary
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not library.does_asset_exist(preview):
    assert library.duplicate_asset(source, preview)
assert levels.load_level(preview)
actor_system = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
materials = {}
for name, slug in {"RedBrick":"red_brick", "GreyPlaster":"grey_plaster",
                   "ConcreteFloor":"concrete_floor", "ConcreteTrim":"concrete_floor",
                   "Asphalt02":"asphalt_02", "WoodPlanks":"wood_planks"}.items():
    materials[name] = library.load_asset(f"/Game/Assets/Surfaces/{slug}/MI_Surface_{name}")
    assert isinstance(materials[name], unreal.MaterialInstanceConstant), name

count = 0
for actor in actor_system.get_all_level_actors():
    if not isinstance(actor, unreal.StaticMeshActor):
        continue
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    mesh = component.get_editor_property("static_mesh")
    if mesh is None:
        continue
    component.set_editor_property("disallow_nanite", True)
    mesh_name = mesh.get_name()
    label = actor.get_actor_label()
    current = component.get_material(0)
    old = current.get_name() if current else ""
    if "Crate" in mesh_name:
        choice = "WoodPlanks"
        if mesh_name == "SM_WoodenCrate01":
            original = library.load_asset("/Game/Blockout/SM_BO_Crate_100/StaticMeshes/SM_BO_Crate_100")
            assert component.set_static_mesh(original), label
            actor.set_actor_location(unreal.Vector(1290, 3130, 0), False, False)
    elif mesh_name.startswith("SM_BO_Floor"):
        choice = "Asphalt02" if old in ("MI_Asphalt02", "MI_Surface_Asphalt02") else "ConcreteFloor"
    elif mesh_name.startswith("SM_BO_Wall"):
        choice = "RedBrick" if old in ("MI_RedBrick", "MI_Surface_RedBrick") else "GreyPlaster"
    elif "seat" in label or "support" in label:
        choice = "WoodPlanks"
    elif mesh_name.startswith("SM_BO_") or "concrete barrier" in label.lower() or "cornice" in label.lower():
        choice = "ConcreteTrim"
    else:
        # Preserve existing Poly Haven glass and painted metal during this comparison.
        continue
    for slot in range(component.get_num_materials()):
        component.set_material(slot, materials[choice])
    count += 1
assert count >= 783, count
assert levels.save_current_level()
unreal.log(f"[ShopVerify] Applied candidate to {count} preview actors")
