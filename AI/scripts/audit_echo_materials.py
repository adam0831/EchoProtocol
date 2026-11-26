"""Report resolved mesh slots and texture provenance in the editor and Play in Editor."""
import json
from pathlib import Path
import unreal

ROOT = Path(unreal.Paths.project_dir())
MASTER = "/Game/Assets/Surfaces/M_Surface_Master.M_Surface_Master"
SKY = "/Game/Assets/Surfaces/urban_courtyard_02/M_EchoSky.M_EchoSky"
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def source(texture):
    if not texture:
        return ""
    url = provenance.get(texture.get_path_name(), "")
    return url if url.startswith("https://polyhaven.com/a/") else ""


def inspect_material(material):
    if not material:
        return "fail", "Unassigned slot resolves to an engine default", []
    path = material.get_path_name()
    base = material
    while isinstance(base, unreal.MaterialInstance):
        base = base.get_editor_property("parent")
    if path == SKY:
        textures = EDIT.get_used_textures(material)
        valid = bool(textures) and all(source(texture) for texture in textures)
        return ("pass" if valid else "fail"), "HDRI sky", textures
    if not base or base.get_path_name() != MASTER or material == base:
        return "fail", "Expected a material instance of M_Surface_Master", []
    textures = [EDIT.get_material_instance_texture_parameter_value(material, name)
                for name in EDIT.get_texture_parameter_names(material)]
    valid = bool(textures) and all(source(texture) for texture in textures)
    return ("pass" if valid else "fail"), "Surface texture parameters", textures


def report(world, filename, runtime=False):
    rows, cache = [], {}
    actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor) if runtime else ACTORS.get_all_level_actors()
    for actor in actors:
        if actor.get_editor_property("hidden"):
            continue
        for comp in actor.get_components_by_class(unreal.MeshComponent):
            if not comp.get_editor_property("visible") or comp.get_editor_property("hidden_in_game"):
                continue
            if isinstance(comp, unreal.StaticMeshComponent):
                mesh = comp.get_editor_property("static_mesh")
            elif isinstance(comp, unreal.SkinnedMeshComponent):
                mesh = comp.get_skinned_asset()
            else:
                mesh = None
            slots = comp.get_num_materials()
            if not mesh and not slots:
                continue
            for index in range(max(1, slots)):
                material = comp.get_material(index) if slots else None
                path = material.get_path_name() if material else None
                if path not in cache:
                    cache[path] = inspect_material(material)
                status, reason, textures = cache[path]
                if status == "pass" and isinstance(comp, unreal.SkinnedMeshComponent):
                    if not skeletal_usage:
                        status, reason = "fail", "Master lacks skeletal usage; Unreal can substitute its default material"
                rows.append(dict(actor=actor.get_actor_label(), actor_path=actor.get_path_name(), component=comp.get_name(),
                                 mesh=mesh.get_path_name() if mesh else comp.get_class().get_name(),
                                 slot=index, material=path, status=status, reason=reason,
                                 textures=[dict(path=t.get_path_name(), source=source(t)) for t in textures if t]))
    data = dict(world=world.get_path_name(), meshes=len({(r["actor_path"], r["component"]) for r in rows}),
                slots=len(rows), flagged=sum(r["status"] == "fail" for r in rows), exceptions=[dict(material=SKY, reason="Unlit sky shell samples the Poly Haven HDRI directly")],
                items=rows)
    (ROOT / "AI" / filename).write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
    unreal.log(f"[EchoMaterialAudit] {filename}: {data['meshes']} meshes, {data['slots']} slots, {data['flagged']} flagged")


provenance = {}

def run():
    global skeletal_usage
    master = LIB.load_asset(MASTER)
    skeletal_usage = bool(master and master.get_editor_property("used_with_skeletal_mesh"))
    assert LEVELS.load_level("/Game/Maps/L_EchoProtocol_Facility")
    for path in LIB.list_assets("/Game/Assets/Surfaces", recursive=True):
        texture = LIB.load_asset(path)
        if isinstance(texture, unreal.Texture):
            provenance[texture.get_path_name()] = LIB.get_metadata_tag(texture, "AI_Source")
    report(EDITOR.get_editor_world(), "echo_material_audit_editor.json")
    LEVELS.editor_request_begin_play()
    elapsed = 0.0

    def tick(dt):
        nonlocal elapsed
        world = EDITOR.get_game_world()
        if not world:
            return
        elapsed += dt
        if elapsed < 3.0:
            return
        unreal.unregister_slate_post_tick_callback(handle)
        try:
            report(world, "echo_material_audit_play.json", runtime=True)
        finally:
            LEVELS.editor_request_end_play()

    handle = unreal.register_slate_post_tick_callback(tick)


if __name__ == "__main__":
    run()



