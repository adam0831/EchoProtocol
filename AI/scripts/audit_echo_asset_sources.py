"""Audit approved-source assets and graybox silhouettes in the Echo facility."""
from collections import Counter
import json
from pathlib import Path
import unreal

ROOT = Path(unreal.Paths.project_dir())
APPROVED = tuple(f"/Game/Assets/{name}/" for name in
                 ("Megascans", "CitySample", "PolyHaven", "AmbientCG", "Sketchfab"))
AUTHORED = "/Game/EchoProtocol/Architecture/"
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def path(asset):
    return asset.get_path_name() if asset else ""


def inspect_material(material):
    location = path(material)
    reasons = []
    if not location.startswith(APPROVED + (AUTHORED,)):
        reasons.append("material outside approved folders")
    base = material
    while isinstance(base, unreal.MaterialInstance):
        base = base.get_editor_property("parent")
    if base and not path(base).startswith(APPROVED + (AUTHORED,)):
        reasons.append("parent material outside approved folders")
    if isinstance(material, unreal.MaterialInstance):
        textures = [EDIT.get_material_instance_texture_parameter_value(material, key)
                    for key in EDIT.get_texture_parameter_names(material)]
    elif isinstance(material, unreal.Material):
        textures = EDIT.get_used_textures(material)
    else:
        textures = []
    if not textures:
        reasons.append("no sourced texture")
    if any(not path(texture).startswith(APPROVED) for texture in textures):
        reasons.append("texture missing or outside approved folders")
    return [path(t) for t in textures], reasons


def report(world, name, runtime=False):
    rows, materials = [], {}
    pool = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor) if runtime else ACTORS.get_all_level_actors()
    for actor in pool:
        if actor.get_editor_property("hidden"):
            continue
        for comp in actor.get_components_by_class(unreal.MeshComponent):
            if not comp.get_editor_property("visible") or comp.get_editor_property("hidden_in_game"):
                continue
            mesh, tris = None, None
            if isinstance(comp, unreal.StaticMeshComponent):
                mesh = comp.get_editor_property("static_mesh")
                if not mesh:
                    continue
                tris = mesh.get_num_triangles(0)
            elif isinstance(comp, unreal.SkinnedMeshComponent):
                mesh = comp.get_skinned_asset()
                if not mesh:
                    continue
            location = path(mesh)
            mesh_flags = []
            if location.startswith("/Engine/BasicShapes/"):
                mesh_flags.append("Engine BasicShapes")
            if mesh and mesh.get_name().startswith("SM_BO_"):
                mesh_flags.append("SM_BO blockout")
            if tris is not None and tris <= 12:
                mesh_flags.append("12 or fewer triangles")
            if not location.startswith(APPROVED + (AUTHORED,)):
                mesh_flags.append("mesh outside approved folders")
            slots = []
            for index in range(max(comp.get_num_materials(), 1)):
                material = comp.get_material(index)
                key = path(material)
                if key not in materials:
                    materials[key] = inspect_material(material)
                textures, reasons = materials[key]
                slots.append(dict(index=index, material=key, textures=textures, flags=reasons))
            rows.append(dict(actor=actor.get_actor_label(), actor_path=actor.get_path_name(),
                             component=comp.get_name(), mesh=location, triangles_lod0=tris, flags=mesh_flags, slots=slots))
    flags = Counter(flag for row in rows for flag in row["flags"])
    flags.update(flag for row in rows for slot in row["slots"] for flag in slot["flags"])
    data = dict(map=world.get_path_name(), meshes=len(rows), flagged_meshes=sum(bool(r["flags"] or any(s["flags"] for s in r["slots"])) for r in rows),
                flags=sum(flags.values()), counts=dict(flags), items=rows)
    output = ROOT / "AI" / name
    output.write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
    unreal.log(f"[EchoSourceAudit] {name}: {data['meshes']} meshes, {data['flagged_meshes']} flagged meshes, {data['flags']} flags ({dict(flags)})")


def run():
    report(EDITOR.get_editor_world(), "echo_source_audit_editor.json")
    LEVELS.editor_request_begin_play()
    age = 0.0

    def tick(dt):
        nonlocal age
        world = EDITOR.get_game_world()
        if not world:
            return
        age += dt
        if age < 3:
            return
        unreal.unregister_slate_post_tick_callback(handle)
        try:
            report(world, "echo_source_audit_play.json", runtime=True)
        finally:
            LEVELS.editor_request_end_play()
            unreal.SystemLibrary.quit_editor()

    handle = unreal.register_slate_post_tick_callback(tick)


if __name__ == "__main__":
    run()
