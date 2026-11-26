"""Apply the reviewed AI/asset_rename_plan.json from Unreal Editor."""
import argparse
import json
from pathlib import Path
import runpy

import unreal


def organize(apply, repair):
    root = Path(unreal.Paths.project_dir()).resolve()
    plan = json.loads((root / "AI/asset_rename_plan.json").read_text(encoding="utf-8"))
    library = unreal.EditorAssetLibrary
    expected_classes = {
        "SM_": unreal.StaticMesh, "M_": unreal.Material,
        "MI_": unreal.MaterialInstanceConstant, "T_": unreal.Texture,
    }
    seen = set()
    pending = []
    for row in plan:
        old, new = row["old"], row["new"]
        if new in seen or not new.startswith("/Game/Assets/"):
            raise ValueError(f"Duplicate or invalid destination: {new}")
        seen.add(new)
        old_data = library.find_asset_data(old)
        is_redirector = (old_data.is_valid() and
                         str(old_data.asset_class_path.asset_name) == "ObjectRedirector")
        # A resumed run can encounter an asset already moved by an earlier run.
        current = new if is_redirector or not old_data.is_valid() else old
        asset = library.load_asset(current)
        if not isinstance(asset, expected_classes[row["prefix"]]):
            raise RuntimeError(f"Unexpected asset type or missing package: {current}")
        duplicate = None
        if current == old and library.does_asset_exist(new):
            duplicate = library.load_asset(new)
            if (not repair or not isinstance(duplicate, expected_classes[row["prefix"]])
                    or library.get_metadata_tag(duplicate, "AI_OriginalId") != row["original_id"]):
                raise RuntimeError(f"Destination already exists: {new}")
        if asset.get_path_name().split(".")[0] != current:
            raise RuntimeError(f"Unexpected redirector target: {current}")
        pending.append((row, asset, current, duplicate))
        unreal.log(f"{current} -> {new}")

    if not apply:
        unreal.log(f"Previewed {len(pending)} assets. Add --apply after plan approval.")
        return

    with unreal.ScopedEditorTransaction("Organize Faultline assets"):
        for row, asset, current, duplicate in pending:
            new = row["new"]
            if duplicate:
                if not library.consolidate_assets(duplicate, [asset]):
                    raise RuntimeError(f"Could not restore reference redirector for {current}")
                asset = duplicate
            elif current != new and not library.rename_asset(current, new):
                raise RuntimeError(f"Rename failed: {current}. Correct the error before resuming.")
            for key, value in {
                "AI_Tags": ", ".join(row["tags"]), "AI_Desc": row["desc"],
                "AI_Source": row["source"], "AI_License": row["license"],
                "AI_OriginalId": row["original_id"], "AI_OriginalName": row["original_name"],
            }.items():
                library.set_metadata_tag(asset, key, value)
            if not library.save_loaded_asset(asset, only_if_is_dirty=False):
                raise RuntimeError(f"Could not save {new}")
    runpy.run_path(str(root / "AI/export_asset_manifest.py"), run_name="__main__")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--repair", action="store_true")
    args = parser.parse_args()
    organize(args.apply, args.repair)
