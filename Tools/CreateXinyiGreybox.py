import unreal

MAP_PATH = "/Game/Maps/L_Xinyi_CivicPlaza"

def log(msg):
    unreal.log("[FaultlineGreybox] " + msg)

def main():
    if unreal.EditorAssetLibrary.does_asset_exist(MAP_PATH):
        world = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP_PATH)
    else:
        world = unreal.EditorLevelLibrary.new_level(MAP_PATH)
    if not world:
        raise RuntimeError("Could not create map " + MAP_PATH)

    cube = unreal.load_asset("/Engine/BasicShapes/Cube")
    if not cube:
        raise RuntimeError("Engine cube mesh unavailable")

    def block(name, loc, scale, color=None):
        actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
            cube, unreal.Vector(*loc), unreal.Rotator(0, 0, 0))
        actor.set_actor_label(name)
        actor.set_actor_scale3d(unreal.Vector(*scale))
        actor.set_folder_path("Greybox/Architecture")
        return actor

    # UE units are centimeters. Broad roads and plaza enable a clear mobile FPS route.
    block("Plaza | playable ground", (0, 0, -60), (200, 200, 1))
    block("West avenue", (-10500, 0, -45), (60, 125, 1))
    block("East avenue", (10500, 0, -45), (60, 125, 1))
    block("North cross street", (0, 8500, -45), (150, 45, 1))
    block("South cross street", (0, -8500, -45), (150, 45, 1))

    # Fictionalized high-rise masses suggest Xinyi's skyline without copying interiors.
    buildings = [
        ("Tower A | north west", -7600, 6300, 35, 30, 36),
        ("Tower B | north east", 7600, 6500, 42, 34, 42),
        ("Tower C | south west", -7600, -6200, 34, 38, 30),
        ("Tower D | south east", 7700, -6200, 44, 32, 34),
        ("Landmark silhouette | distant", 0, 14500, 26, 26, 105),
        ("Mall mass | west", -12800, 0, 24, 70, 21),
        ("Transit hub mass | east", 12800, 0, 26, 64, 19),
    ]
    for name, x, y, sx, sy, sz in buildings:
        block(name, (x, y, sz * 50.0), (sx, sy, sz))

    # Cover islands and planters create varied sightlines while keeping routes legible.
    for i, (x, y) in enumerate([(-3600,-3000), (3500,-2500), (-3200,2900), (3400,3300), (0,5000)]):
        block("Cover planter %02d" % (i+1), (x, y, 55), (5, 2.4, 0.55))
    for i, (x, y) in enumerate([(-5200,0), (5200,0), (0,-5200), (0,5200)]):
        block("Road barrier %02d" % (i+1), (x, y, 70), (3.6, 0.9, 0.7))

    start = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PlayerStart, unreal.Vector(-5000, -6000, 300), unreal.Rotator(0, 35, 0))
    start.set_actor_label("Mission 01 | squad insertion")
    start.set_folder_path("Greybox/Mission")

    # Named TargetPoints are editor-readable mission beats for the first playable slice.
    beats = [
        ("01 | Rally point", -1700, -4100),
        ("02 | Secure plaza crossing", 0, 0),
        ("03 | Evacuation rendezvous", 4700, 5200),
    ]
    for name, x, y in beats:
        actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
            unreal.TargetPoint, unreal.Vector(x, y, 150), unreal.Rotator(0, 0, 0))
        actor.set_actor_label(name)
        actor.set_folder_path("Greybox/Mission Objectives")

    sun = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.DirectionalLight, unreal.Vector(0, 0, 5000), unreal.Rotator(-42, -30, 0))
    sun.set_actor_label("Sun | baked lighting source")
    sun.set_folder_path("Lighting")
    light_comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    if light_comp:
        light_comp.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        light_comp.set_editor_property("intensity", 100000.0)

    sky = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.SkyLight, unreal.Vector(0, 0, 3000), unreal.Rotator(0, 0, 0))
    sky.set_actor_label("Sky fill | bake before device lighting pass")
    sky.set_folder_path("Lighting")
    sky_comp = sky.get_component_by_class(unreal.SkyLightComponent)
    if sky_comp:
        sky_comp.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        sky_comp.set_editor_property("intensity", 1.0)
        sky_comp.recapture_sky()

    # Mobile friendly fog represented by a short-range ExponentialHeightFog actor.
    fog = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.ExponentialHeightFog, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    fog.set_actor_label("Atmosphere | greybox only")
    fog.set_folder_path("Lighting")

    unreal.EditorLevelLibrary.save_current_level()
    unreal.EditorAssetLibrary.save_directory("/Game/Maps", only_if_is_dirty=False, recursive=True)
    log("Created and saved " + MAP_PATH)

main()
