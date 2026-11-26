"""Repair measured intersections and route hazards in the saved Echo facility."""
import json
from pathlib import Path
import unreal

root = Path(unreal.Paths.project_dir())
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lib = unreal.EditorAssetLibrary
world = editor.get_editor_world()
assert world.get_name() == "L_EchoProtocol_Facility"
fix_path = root / "AI/echo_cleanup_fixes.json"
rows = json.loads(fix_path.read_text(encoding="utf-8"))
concrete = lib.load_asset("/Game/Assets/Surfaces/EchoFacility/MI_EchoConcrete")
steel = lib.load_asset("/Game/Assets/Surfaces/EchoFacility/MI_EchoSteel")
kit = "/Game/Blockout/EchoFacility"
all_actors = actors.get_all_level_actors()
mesh_editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
assets = lib
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
meshes = {}
ROOT = root
KIT = kit
# Share the builder's exact-size, metre-UV module importer without rebuilding the map.
builder = (root / "AI/scripts/build_echo_facility.py").read_text(encoding="utf-8")
start = builder.index("def module(size):")
end = builder.index("def box(", start)
exec(compile(builder[start:end], "build_echo_facility.py", "exec"))


def log(actor, issue, change):
    rows.append(dict(actor=actor.get_actor_label(), path=actor.get_path_name(),
                     problem=issue, change=change))


def placed(label, folder, box, material, issue, change):
    x1, y1, z1, x2, y2, z2 = box
    mesh = module((x2-x1, y2-y1, z2-z1))
    bounds = mesh.get_bounding_box()
    pos = unreal.Vector((x1+x2-bounds.min.x-bounds.max.x)/2,
                        (y1+y2-bounds.min.y-bounds.max.y)/2, z1-bounds.min.z)
    existing = next((a for a in all_actors if a.get_actor_label() == label and str(a.get_folder_path()) == folder), None)
    actor = existing or actors.spawn_actor_from_class(unreal.StaticMeshActor, pos)
    actor.set_actor_location(pos, False, True)
    actor.set_actor_label(label)
    actor.set_folder_path(folder)
    actor.tags = [unreal.Name("EchoFacilityGenerated"), unreal.Name("Blockout"), unreal.Name("TODO:StructuralFinish")]
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    comp.set_static_mesh(mesh)
    comp.set_material(0, material)
    comp.set_collision_profile_name("BlockAll")
    comp.set_editor_property("disallow_nanite", True)
    log(actor, issue, change)


for actor in all_actors:
    label = actor.get_actor_label()
    folder = str(actor.get_folder_path())
    if label in ("Fire escape access landing", "Roof fire escape landing", "Server raised deck") and not (label == "Roof fire escape landing" and not isinstance(actor, unreal.StaticMeshActor)):
        log(actor, "Continuous slab intersected treads, guards or the lift shaft",
            "Removed the slab and replaced it with clearance-cut structural segments")
        assert actors.destroy_actor(actor)
    elif label == "Shaft landing guard" and folder.endswith("/L3"):
        p = actor.get_actor_location()
        p.z += 60
        actor.set_actor_location(p, False, True)
        log(actor, "Guard was partly buried in the raised deck", "Raised the guard to the server floor")
    elif label == "Utility tunnel service light":
        comp = actor.get_component_by_class(unreal.PointLightComponent)
        comp.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        comp.set_editor_property("cast_shadows", True)
        log(actor, "Tunnel light could shine through its enclosure", "Enabled movable shadow casting")

for name, z, left in (("L2",400,False), ("L3",800,True), ("Roof",1200,False)):
    folder = f"EchoFacility/{name}"
    problem = "Landing slab cut through the switchback flight below"
    placed("Fire escape facade walk", folder, (1600,3200,z-20,2520,3282,z), steel, problem,
           "Installed a flush walk beside the treads with a 140 cm clear connection at the turn")
    # The fire door opens at x=1990..2130. Preserve enough depth for the pawn and guard the outer side.
    if name != "L3":
        placed("Fire escape facade walk extension", folder, (1900,3282,z-20,2220,3428,z), steel, problem,
           "Installed the door landing along the facade, clear of the upper-lane flight")
    # At L3 the arriving lower flight rises into that extension, so the extension is narrowed below.
    x1, x2 = (1600,1752) if not left else (2368,2520)
    placed("Fire escape turning platform", folder, (x1,3282,z-20,x2,3608,z), steel, problem,
           "Added a full-width landing beyond the end of the stair flight")
    placed("Fire escape end guard", folder, (x1,3608,z,x2,3616,z+105), steel,
           "Exterior platform had an open edge", "Added a 105 cm guard")

for index, (x1, y1, x2, y2) in enumerate(((3300,1820,4100,3060),(4350,1820,4740,3060),
                                          (4100,1820,4350,2490),(4100,2740,4350,3060)), 1):
    placed(f"Server raised deck segment {index}", "EchoFacility/L3", (x1,y1,800,x2,y2,860), steel,
           "Raised deck blocked the elevator opening", "Kept the 60 cm raised deck and cut a 250 × 250 cm opening")

for x in (4150,4290):
    placed(f"Elevator ladder rail {x}", "EchoFacility/Services", (x,2707,-400,x+10,2739,1200), steel,
           "Elevator ladder rungs had no structural support", "Added continuous rails beside the rungs")

# Install a physical guard at the exposed edge of the double-height lobby.
for index, (x1,y1,x2,y2) in enumerate(((1550,492,3550,500),(1542,500,1550,1380),
                                        (3550,500,3558,1380),(1550,1380,3550,1388)),1):
    placed(f"Lobby atrium edge guard {index}", "EchoFacility/L2", (x1,y1,400,x2,y2,505), steel,
           "Office floor opened over the lobby without fall protection", "Added a 105 cm guard on the supported edge")

def save(dt):
    global elapsed
    elapsed += dt
    if elapsed < 2:
        return
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.SystemLibrary.execute_console_command(world, "BUILDPATHS")
    assert levels.save_current_level()
    fix_path.write_text(json.dumps(rows, indent=2)+"\n", encoding="utf-8")
    unreal.log(f"[EchoGeometry] Saved; total fix log rows: {len(rows)}")
    unreal.SystemLibrary.quit_editor()

elapsed = 0
handle = unreal.register_slate_post_tick_callback(save)

