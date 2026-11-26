"""Verify approved destinations and retained aliases in a fresh editor process."""
import json
from pathlib import Path
import unreal

root = Path(unreal.Paths.project_dir())
plan = json.loads((root / "AI/asset_rename_plan.json").read_text(encoding="utf-8"))
library = unreal.EditorAssetLibrary
registry = unreal.AssetRegistryHelpers.get_asset_registry()
retained = []
redirects = 0
removed = 0
for row in plan:
    new = library.load_asset(row["new"])
    assert new and new.get_path_name().split(".")[0] == row["new"], row["new"]
    assert library.get_metadata_tag(new, "AI_OriginalId") == row["original_id"], row["new"]
    old_path = row["old"]
    old = registry.get_asset_by_object_path(unreal.Name(old_path + "." + old_path.rsplit("/", 1)[-1]))
    if not old.is_valid():
        removed += 1
    elif str(old.asset_class_path.asset_name) == "ObjectRedirector":
        destination = old.get_tag_value("DestinationObject")
        assert destination and new.get_path_name() in destination, (row["old"], destination)
        redirects += 1
    else:
        retained.append(row["old"])
unreal.log(f"[ShopVerify] {len(plan)} destinations, {redirects} valid redirects, {removed} old packages removed, {len(retained)} duplicate packages")
for path in retained:
    unreal.log_warning(f"[ShopVerify] Duplicate: {path}")
assert not retained, retained
