import unreal

map_path = "/Game/Maps/L_Xinyi_CivicPlaza"
editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not editor.load_level(map_path):
    raise RuntimeError("Could not load " + map_path)

mesh_scales = {
    "Tower A | north west": (35.0, 30.0, 36.0),
    "Tower B | north east": (42.0, 34.0, 42.0),
    "Tower C | south west": (34.0, 38.0, 30.0),
    "Tower D | south east": (44.0, 32.0, 34.0),
    "Landmark silhouette | distant": (26.0, 26.0, 105.0),
    "Mall mass | west": (24.0, 70.0, 21.0),
    "Transit hub mass | east": (26.0, 64.0, 19.0),
}
mesh_center_z = {
    "Tower A | north west": 1800,
    "Tower B | north east": 2100,
    "Tower C | south west": 1500,
    "Tower D | south east": 1700,
    "Landmark silhouette | distant": 5250,
    "Mall mass | west": 1050,
    "Transit hub mass | east": 950,
}

for actor in unreal.EditorLevelLibrary.get_all_level_actors():
    label = actor.get_actor_label()
    if label in mesh_scales:
        actor.set_actor_scale3d(unreal.Vector(*mesh_scales[label]))
        loc = actor.get_actor_location()
        actor.set_actor_location(unreal.Vector(loc.x, loc.y, mesh_center_z[label]), False, False)
    elif label.startswith("Cover planter"):
        actor.set_actor_scale3d(unreal.Vector(5.0, 2.4, 0.55))
    elif label.startswith("Road barrier"):
        actor.set_actor_scale3d(unreal.Vector(3.6, 0.9, 0.7))
    elif label.startswith("Plaza | playable ground"):
        actor.set_actor_scale3d(unreal.Vector(200.0, 200.0, 1.0))
    elif label in ("West avenue", "East avenue"):
        actor.set_actor_scale3d(unreal.Vector(60.0, 125.0, 1.0))
    elif label in ("North cross street", "South cross street"):
        actor.set_actor_scale3d(unreal.Vector(150.0, 45.0, 1.0))
    elif label.startswith("Mission 01 | squad insertion"):
        actor.set_actor_location(unreal.Vector(-5000, -6000, 300), False, False)

    if label.startswith("Sun |"):
        light = actor.get_component_by_class(unreal.DirectionalLightComponent)
        if light:
            light.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
            light.set_editor_property("intensity", 100000.0)
    elif label.startswith("Sky fill"):
        sky = actor.get_component_by_class(unreal.SkyLightComponent)
        if sky:
            sky.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
            sky.set_editor_property("intensity", 1.0)
            sky.recapture_sky()

unreal.EditorLevelLibrary.save_current_level()
unreal.log("[FaultlineGreybox] Updated test lighting to movable")
