"""Audit the saved shop street and correct the two bearing joints per side wall."""
from collections import Counter
from pathlib import Path
import argparse
import unreal

parser = argparse.ArgumentParser()
parser.add_argument("--apply", action="store_true")
args = parser.parse_args()
root = Path(unreal.Paths.project_dir())
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert levels.load_level("/Game/Maps/L_Xinyi_ShopStreet")
actors = editor.get_all_level_actors()
fixes = []
pending = []
for actor in actors:
    folder = str(actor.get_folder_path()).rsplit("/", 1)[-1]
    if not folder.startswith(("North_Shop_", "South_Shop_")):
        continue
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    if not component or "TODO:店屋側牆" not in {str(tag) for tag in actor.tags}:
        continue
    pos = actor.get_actor_location()
    side = 1 if folder.startswith("North") else -1
    face = 3400 if side == 1 else 2600
    depth = round((pos.y - face) * side, 1)
    scale = actor.get_actor_scale3d()
    if depth not in (200, 1800) or abs(scale.x - 1) > 0.001:
        continue
    mesh = component.get_editor_property("static_mesh")
    size = mesh.get_bounding_box().max - mesh.get_bounding_box().min
    assert abs(size.x - 400) < 0.1 and abs(size.y - 20) < 0.1, mesh
    y = pos.y + side * (5 if depth == 200 else -5)
    pending.append((actor, unreal.Vector(pos.x, y, pos.z)))
    fixes.append(f"| {actor.get_actor_label()} | 10 cm side-wall overlap at facade/rear wall | "
                 f"Y {pos.y:.1f} → {y:.1f}; local X scale 1 → 0.975 (400 → 390 cm) | "
                 "The side wall terminates against the inside face of the cross wall. Its other end stays at the original module joint. |")
if args.apply:
    assert len(pending) == 48, len(pending)
    with unreal.ScopedEditorTransaction("Fit Shop Street wall corner joints"):
        for actor, location in pending:
            actor.modify()
            actor.set_actor_scale3d(unreal.Vector(0.975, 1, 1))
            assert actor.set_actor_location(location, False, False), actor.get_actor_label()
    assert levels.save_current_level()


def meaning(actor, group, mesh):
    name = actor.get_actor_label()
    point = actor.get_actor_location()
    if group.startswith(("North_Shop_", "South_Shop_")):
        if "Stairs" in mesh:
            return "Serves the occupied upper floor; the stair is indoors in this map."
        if "Floor" in mesh:
            return "Weather deck bearing on the shop walls." if point.z >= 600 else "Intermediate slab for the upper floor."
        if "Door" in mesh:
            return "Ground-level entry or service exit. A real frame and threshold are still needed."
        if "Window" in mesh:
            return "Provides daylight at the upper facade; alignment with the applied facade needs checking."
        return "Encloses and supports the shop; sits on the slab or wall below."
    if group == "Street":
        return "Carries foot or vehicle traffic and supports the building bases; curb separation is missing."
    if group in {"Street_Cover", "Rear_Street", "Rear_Exits", "Spawn_Screen"}:
        return "OPEN. Freestanding cover has no established street function. Keep its position and height pending a fitting replacement."
    if name.startswith("Street fixture | concrete barrier"):
        return "Could protect a work zone; the current placement has no defined work zone or closure. OPEN."
    if "Wooden crate trial" in name:
        return "OPEN. A delivery crate is plausible beside a loading entrance; its current street location lacks that context."
    if name.startswith(("Shopfront |", "Upper facade |")):
        return "Shop glazing, sill, surround or weather trim. Bearing and opening alignment need visual review."
    if name.startswith("Shop sign |"):
        return "Identifies the existing shop to pedestrians."
    if name.startswith("Street fixture | wall lamp"):
        return "Provides light by the storefront entrance."
    if name.startswith(("Street fixture | seat", "Street fixture | seat support")):
        return "Pedestrian seating by the side of a shop. Support contact and collision still require review."
    if name.startswith("Interior |"):
        return "Provides light for the interior circulation; represents fixture bounce."
    if isinstance(actor, unreal.PlayerStart):
        return "Editor/game spawn marker with no visible street object."
    if isinstance(actor, unreal.CameraActor):
        return "Reference camera for repeatable visual checks; no street object."
    if isinstance(actor, (unreal.DirectionalLight, unreal.SkyLight, unreal.SkyAtmosphere, unreal.PostProcessVolume,
                          unreal.ExponentialHeightFog, unreal.ReflectionCapture)):
        return "Lighting or image simulation actor with no physical street object."
    if "Alley" in name:
        return "Alley connection marker for checking pedestrian routes."
    if not mesh:
        return f"Editor actor ({actor.get_class().get_name()}); no static mesh. Verify its role if it renders."
    return "OPEN. This visible mesh requires an explicit location rationale."

rows = []
counts = Counter()
for actor in sorted(actors, key=lambda a: a.get_actor_label()):
    group = str(actor.get_folder_path()).rsplit("/", 1)[-1]
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    asset = component.get_editor_property("static_mesh") if component else None
    mesh = asset.get_name() if asset else ""
    pos = actor.get_actor_location()
    scale = actor.get_actor_scale3d()
    reason = meaning(actor, group, mesh)
    counts["open" if "OPEN" in reason else "classified"] += 1
    label = actor.get_actor_label().replace("|", "／")
    rows.append(f"| {label} | {group} | {mesh} | {pos.x:.1f}, {pos.y:.1f}, {pos.z:.1f} | "
                f"{scale.x:.3f}, {scale.y:.3f}, {scale.z:.3f} | {reason} |")
path = root / "AI/graphics_log.md"
marker = "\n## Shop Street structural and actor audit\n"
previous = path.read_text(encoding="utf-8-sig").split(marker)[0].rstrip()
lines = [previous, marker, f"Actor inventory: {len(rows)} rows. {counts['open']} explicitly open location rationales.",
         "", "### Corrections applied" if args.apply else "### Proposed corrections", "",
         "| Actor | Problem | Change | Real-world reason |", "| --- | --- | --- | --- |",
         *fixes, "", "### Every level actor", "",
         "| Actor | Folder | Mesh | Position in cm | Scale | Why it exists here |",
         "| --- | --- | --- | --- | --- | --- |", *rows]
path.write_text("\n".join(lines) + "\n", encoding="utf-8")
unreal.log(f"[ShopVerify] {len(rows)} actors audited, {len(fixes)} wall joints, {counts['open']} open rationales")
