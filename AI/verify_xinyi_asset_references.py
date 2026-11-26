"""Check the relocated assets on the saved Xinyi levels."""
from collections import Counter
import unreal

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert levels.load_level("/Game/Maps/L_Xinyi_CivicPlaza")
plaza_assets = {
    "Road barrier 01": ("/Game/Assets/Props/ConcreteRoadBarrier02/", None),
    "Plaza | Street lamp 1": ("/Game/Assets/Props/StreetLamp02/", None),
    "Plaza | Bench 1 seat": ("/Game/Assets/Props/ModularStreetSeating/", None),
    "Mall Entrance | L0 bay 0 shell": ("/Game/Assets/Buildings/UrbanApartmentsFacade/", None),
    "Mall Entrance | L0 bay 0 glazing": ("/Game/Assets/Buildings/UrbanApartmentsFacade/", None),
    "Plaza | playable ground": (None, "/Game/Assets/Surfaces/BrickPavement02/M_BrickPavement02."),
    "West avenue": (None, "/Game/Assets/Surfaces/Asphalt02/M_Asphalt02."),
}
verified = set()
failures = []
for actor in actors.get_all_level_actors():
    label = actor.get_actor_label()
    if label not in plaza_assets:
        continue
    mesh_prefix, material_prefix = plaza_assets[label]
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    asset = component.get_editor_property("static_mesh") if mesh_prefix else component.get_material(0)
    if asset and asset.get_path_name().startswith(mesh_prefix or material_prefix):
        verified.add(label)
    else:
        failures.append((label, asset.get_path_name() if asset else None))
for label, path in failures:
    unreal.log_warning(f"[ShopVerify] Civic plaza unresolved: {label}: {path}")
missing = plaza_assets.keys() - verified - {label for label, _ in failures}
unreal.log(f"[ShopVerify] Civic plaza resolved {len(verified)} of {len(plaza_assets)} sample references")

assert levels.load_level("/Game/Maps/L_Xinyi_ShopStreet")
counts = Counter()
for actor in actors.get_all_level_actors():
    if not isinstance(actor, unreal.StaticMeshActor) or unreal.Name("Blockout") not in actor.tags:
        continue
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component, actor.get_actor_label()
    material = component.get_material(0)
    assert material and material.get_path_name().startswith("/Game/Assets/Surfaces/"), actor.get_actor_label()
    counts[material.get_name()] += 1
assert counts == {"MI_ConcreteFloor": 474, "M_BrickPavement02": 40, "MI_Asphalt02": 20, "MI_GreyPlaster": 141, "MI_RedBrick": 108}, counts
unreal.log(f"[ShopVerify] Shop street resolved all {sum(counts.values())} assigned materials")
assert not missing and not failures, (missing, failures)
