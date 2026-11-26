"""Update static-mesh actors that still resolve to pre-move package names."""
import json
from pathlib import Path

import unreal

root = Path(unreal.Paths.project_dir())
plan = json.loads((root / "AI/asset_rename_plan.json").read_text(encoding="utf-8"))
paths = {row["old"]: row["new"] for row in plan}
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def replacement(asset, expected_class):
    if asset is None:
        return None
    target = paths.get(asset.get_path_name().split(".")[0])
    if target is None:
        return None
    new = unreal.EditorAssetLibrary.load_asset(target)
    assert isinstance(new, expected_class), target
    return new


for map_name in ("L_Xinyi_CivicPlaza", "L_Xinyi_6v6", "L_Xinyi_ShopStreet"):
    assert levels.load_level("/Game/Maps/" + map_name), map_name
    count = 0
    for actor in actors.get_all_level_actors():
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            new_mesh = replacement(component.get_editor_property("static_mesh"), unreal.StaticMesh)
            if new_mesh:
                component.modify()
                assert component.set_static_mesh(new_mesh), actor.get_actor_label()
                count += 1
            overrides = component.get_editor_property("override_materials")
            for slot, material in enumerate(overrides):
                new_material = replacement(material, unreal.MaterialInterface)
                if new_material:
                    component.modify()
                    component.set_material(slot, new_material)
                    count += 1
    if count:
        assert levels.save_current_level(), map_name
    unreal.log(f"[ShopVerify] {map_name}: updated {count} old asset references")
