"""Measure editor assets and export their placement metadata without importing files."""
import json
from pathlib import Path

import unreal


def export_manifest():
    root = Path(unreal.Paths.project_dir()).resolve()
    output = root / "AI/asset_manifest.json"
    library = unreal.EditorAssetLibrary
    existing = json.loads(output.read_text(encoding="utf-8-sig")) if output.exists() else {"assets": []}
    existing_rows = {row["path"]: row for row in existing["assets"]}
    records = {}
    folders = ("/Game/Assets", "/Game/Blockout", "/Game/Environment/PolyHaven", "/Game/Materials/Scanned", "/Game/EchoProtocol/Mansion/Pilot", "/Game/EchoProtocol/Mansion/Basement", "/Game/EchoProtocol/Mansion/FrontHall", "/Game/EchoProtocol/Mansion/GuestGallery")
    for folder in folders:
        if not library.does_directory_exist(folder):
            continue
        for path in library.list_assets(folder, recursive=True, include_folder=False):
            data = library.find_asset_data(path)
            if not data.is_valid() or str(data.asset_class_path.asset_name) == "ObjectRedirector":
                continue
            asset = library.load_asset(path)
            if not isinstance(asset, (unreal.StaticMesh, unreal.SkeletalMesh, unreal.MaterialInterface, unreal.Texture)):
                continue
            path = asset.get_path_name()
            old = existing_rows.get(path, {})
            name = asset.get_name()

            def metadata(tag):
                return library.get_metadata_tag(asset, tag)

            size = None
            if isinstance(asset, unreal.StaticMesh):
                bounds = asset.get_bounding_box()
                delta = bounds.max - bounds.min
                size = [round(delta.x, 2), round(delta.y, 2), round(delta.z, 2)]
            if isinstance(asset, unreal.SkeletalMesh) and metadata("AI_SizeCm"):
                size = json.loads(metadata("AI_SizeCm"))
            tags = metadata("AI_Tags")
            records[path] = dict(
                id=metadata("AI_OriginalId") or old.get("id", name),
                path=path,
                tags=[tag.strip() for tag in tags.split(",") if tag.strip()] if tags else old.get("tags", []),
                desc=metadata("AI_Desc") or old.get("desc", name),
                original_name=metadata("AI_OriginalName") or old.get("original_name", name),
                size_cm=size,
                source=metadata("AI_Source") or old.get("source"),
                license=metadata("AI_License") or old.get("license"),
            )

    manifest = dict(units="1 uu = 1 cm", count=len(records),
                    assets=sorted(records.values(), key=lambda row: (row["id"], row["path"])))
    temporary = output.with_suffix(".tmp")
    temporary.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(output)
    unreal.log(f"Exported {len(records)} asset records to {output}")


if __name__ == "__main__":
    export_manifest()

