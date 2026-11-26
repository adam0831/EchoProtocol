"""Measure the repaired joints, slab bearing, and public entrance clearance."""
import unreal

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world_editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert levels.load_level("/Game/Maps/L_Xinyi_ShopStreet")
world = world_editor.get_editor_world()
actors = editor.get_all_level_actors()
joints = 0
roofs = 0
doors = 0
for actor in actors:
    folder = str(actor.get_folder_path()).rsplit("/", 1)[-1]
    if not folder.startswith(("North_Shop_", "South_Shop_")):
        continue
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    if not component:
        continue
    mesh = component.get_editor_property("static_mesh")
    tags = {str(tag) for tag in actor.tags}
    pos = actor.get_actor_location()
    side = 1 if folder.startswith("North") else -1
    front = 3400 if side == 1 else 2600
    depth = (pos.y - front) * side
    center, extent = actor.get_actor_bounds(True)
    if "TODO:店屋側牆" in tags and round(depth) in (205, 1795):
        ends = sorted(((center.y - extent.y - front)*side, (center.y + extent.y - front)*side))
        expected = (10, 400) if depth < 1000 else (1600, 1990)
        assert all(abs(actual - target) < 0.15 for actual, target in zip(ends, expected)), (actor.get_actor_label(), ends)
        joints += 1
    if "TODO:平屋頂" in tags:
        assert abs(center.z - extent.z - 600) < 0.15 and abs(extent.z*2 - 20) < 0.15, actor.get_actor_label()
        roofs += 1
    if mesh and mesh.get_name() == "SM_BO_Wall_Door_400x300":
        for z in (94, 115):
            a = unreal.Vector(pos.x, pos.y - 72, z)
            b = unreal.Vector(pos.x, pos.y + 72, z)
            assert not unreal.SystemLibrary.capsule_trace_single_by_profile(
                world, a, b, 42, 90, unreal.Name("Pawn"), False, [],
                unreal.DrawDebugTrace.NONE, False), (actor.get_actor_label(), z)
        doors += 1

assert (joints, roofs, doors) == (48, 120, 8), (joints, roofs, doors)
unreal.log(f"[ShopVerify] {joints} wall joints fit, {roofs} roof slabs bear at 600 cm with 20 cm thickness, {doors} doors pass a 42 cm radius capsule")
