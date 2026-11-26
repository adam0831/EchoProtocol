"""Preview or replace tagged StaticMeshActors in the currently open level."""
import argparse
import itertools
import json
from pathlib import Path

import unreal


def world_bounds(mesh, transform):
    local = mesh.get_bounding_box()
    points = [
        unreal.MathLibrary.transform_location(transform, unreal.Vector(x, y, z))
        for x, y, z in itertools.product(
            (local.min.x, local.max.x), (local.min.y, local.max.y), (local.min.z, local.max.z)
        )
    ]
    return tuple(
        unreal.Vector(*(operation(getattr(point, axis) for point in points) for axis in "xyz"))
        for operation in (min, max)
    )


def anchor(bounds):
    lower, upper = bounds
    return unreal.Vector((lower.x + upper.x) / 2, (lower.y + upper.y) / 2, lower.z)


def replace(apply):
    root = Path(unreal.Paths.project_dir()).resolve()
    mapping = json.loads((root / "AI/replace_map.json").read_text(encoding="utf-8"))
    manifest = json.loads((root / "AI/asset_manifest.json").read_text(encoding="utf-8-sig"))
    known_paths = {row["path"] for row in manifest["assets"]}
    if not isinstance(mapping, dict):
        raise ValueError("Expected a JSON object mapping TODO: tags to mesh object paths.")
    meshes = {}
    for tag, path in mapping.items():
        if not tag.startswith("TODO:") or path not in known_paths:
            raise ValueError(f"Invalid tag or unlisted mesh: {tag} -> {path}")
        mesh = unreal.EditorAssetLibrary.load_asset(path)
        if not isinstance(mesh, unreal.StaticMesh) or mesh.get_path_name() != path:
            raise ValueError(f"Expected a current static mesh object path: {path}")
        meshes[tag] = mesh

    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    pending = []
    skipped = 0
    for actor in actors.get_all_level_actors():
        matches = {str(tag) for tag in actor.tags} & meshes.keys()
        if not matches:
            continue
        label = actor.get_actor_label()
        if len(matches) != 1 or not isinstance(actor, unreal.StaticMeshActor):
            unreal.log_warning(f"Skipped {label}: ambiguous TODO tag or unsupported actor type.")
            skipped += 1
            continue
        component = actor.get_component_by_class(unreal.StaticMeshComponent)
        old = component.get_editor_property("static_mesh")
        new = meshes[matches.pop()]
        if old == new:
            continue
        if old is None:
            unreal.log_warning(f"Skipped {label}: no existing static mesh.")
            skipped += 1
            continue
        old_box, new_box = old.get_bounding_box(), new.get_bounding_box()
        old_size, new_size = old_box.max - old_box.min, new_box.max - new_box.min
        axes = [(getattr(old_size, axis), getattr(new_size, axis)) for axis in "xyz"]
        if any(before <= 0 or abs(after - before) > before * 0.15 for before, after in axes):
            unreal.log_warning(f"Skipped {label}: XYZ dimensions differ by over 15% or are degenerate "
                               f"(old {old_size}, new {new_size}).")
            skipped += 1
            continue
        transform = component.get_world_transform()
        offset = anchor(world_bounds(old, transform)) - anchor(world_bounds(new, transform))
        pending.append((actor, component, new, actor.get_actor_location() + offset))
        unreal.log(f"{label}: {old.get_name()} -> {new.get_name()}, offset {offset}")

    if apply and pending:
        with unreal.ScopedEditorTransaction("Replace tagged static meshes"):
            try:
                for actor, component, mesh, location in pending:
                    actor.modify()
                    component.modify()
                    if not component.set_static_mesh(mesh):
                        raise RuntimeError(f"Mesh change failed: {actor.get_actor_label()}")
                    if ((actor.get_actor_location() - location).length() > 0.01 and
                        not actor.set_actor_location(location, False, False)):
                        raise RuntimeError(f"Location change failed: {actor.get_actor_label()}")
            except Exception:
                unreal.log_error("Replacement interrupted. Undo the transaction once to revert the batch.")
                raise
    unreal.log(f"{'Applied' if apply else 'Previewed'} {len(pending)} replacements, skipped {skipped}.")
    if apply and pending:
        unreal.log("Level is unsaved. Check player and projectile collision before saving.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    replace(parser.parse_args().apply)
