import unreal

MAP = "/Game/Maps/L_Xinyi_CivicPlaza"

def log(s): unreal.log("[FaultlineArt] " + s)

world = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
if not world:
    raise RuntimeError("Cannot load " + MAP)

# Reuse the engine's simple material instance so this pass is stable on mobile.
master = unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial")
if not master:
    master = unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial")
assets = unreal.AssetToolsHelpers.get_asset_tools()
colors = {
    "MI_Asphalt": (0.055, 0.067, 0.075, 1.0),
    "MI_Concrete": (0.31, 0.30, 0.27, 1.0),
    "MI_Facade": (0.22, 0.25, 0.27, 1.0),
    "MI_Glass": (0.055, 0.12, 0.16, 1.0),
    "MI_Metal": (0.10, 0.12, 0.13, 1.0),
    "MI_Green": (0.075, 0.16, 0.10, 1.0),
    "MI_Marking": (0.72, 0.68, 0.53, 1.0),
}
roughness = {
    "MI_Asphalt": 0.88,
    "MI_Concrete": 0.82,
    "MI_Facade": 0.66,
    "MI_Glass": 0.18,
    "MI_Metal": 0.32,
    "MI_Green": 0.92,
    "MI_Marking": 0.72,
}
instances = {}
for name, rgba in colors.items():
    path = "/Game/Materials/Environment/" + name
    mi = unreal.load_asset(path)
    if not mi:
        unreal.EditorAssetLibrary.make_directory("/Game/Materials/Environment")
        mi = assets.create_asset(name, "/Game/Materials/Environment", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if mi and master:
        try:
            unreal.MaterialEditingLibrary.set_material_instance_parent(mi, master)
            # BasicShapeMaterial exposes Color; when unavailable the engine fallback is kept.
            unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(*rgba))
            unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(mi, "Roughness", roughness[name])
            unreal.MaterialEditingLibrary.update_material_instance(mi)
            instances[name] = mi
        except Exception as e:
            log("Material %s uses fallback: %s" % (name, e))

def apply(actor, mat):
    if not mat: return
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    if comp: comp.set_material(0, mat)

actors = unreal.EditorLevelLibrary.get_all_level_actors()

# The black sky in the previous capture was caused by the missing atmosphere actor.
atmosphere_actor = next((a for a in actors if isinstance(a, unreal.SkyAtmosphere)), None)
if not atmosphere_actor:
    atmosphere_actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.SkyAtmosphere, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
    atmosphere_actor.set_actor_label("Atmosphere | Sky Atmosphere")
    atmosphere_actor.set_folder_path("Lighting")
    actors.append(atmosphere_actor)
for a in actors:
    n = a.get_actor_label()
    if n in ("Plaza | playable ground",): apply(a, instances.get("MI_Concrete"))
    elif n in ("West avenue", "East avenue", "North cross street", "South cross street"): apply(a, instances.get("MI_Asphalt"))
    elif n.startswith("Tower") or n.startswith("Mall mass") or n.startswith("Transit hub"): apply(a, instances.get("MI_Facade"))
    elif n.startswith("Cover planter"): apply(a, instances.get("MI_Concrete"))
    elif n.startswith("Road barrier"): apply(a, instances.get("MI_Metal"))

# Daylight mobile lighting: one movable sun + captured sky fill; no Lumen, no Nanite.
sun_actor = next((a for a in actors if a.get_actor_label().startswith("Sun |")), None)
if sun_actor:
    light = sun_actor.get_component_by_class(unreal.DirectionalLightComponent)
    if light:
        light.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        light.set_editor_property("intensity", 55000.0)
        light.set_editor_property("light_color", unreal.Color(255, 238, 214, 255))
        light.set_editor_property("use_temperature", True)
        light.set_editor_property("temperature", 5600.0)
        light.set_editor_property("cast_shadows", True)
        try: light.set_editor_property("atmosphere_sun_light", True)
        except Exception as e: log("Atmosphere sun link left at default: %s" % e)
        try: light.set_editor_property("dynamic_shadow_distance_movable_light", 9000.0)
        except Exception as e: log("Dynamic shadow distance left at project default: %s" % e)
        # UE5.8 exposes cascade count through the shadow component settings/UI;
        # property names differ by engine version, so keep the safe device default.
sky_actor = next((a for a in actors if a.get_actor_label().startswith("Sky fill")), None)
if sky_actor:
    sky = sky_actor.get_component_by_class(unreal.SkyLightComponent)
    if sky:
        sky.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        sky.set_editor_property("intensity", 0.65)
        try: sky.set_editor_property("real_time_capture", True)
        except Exception: pass
        sky.recapture_sky()
fog_actor = next((a for a in actors if a.get_actor_label().startswith("Atmosphere")), None)
if fog_actor:
    fog = fog_actor.get_component_by_class(unreal.ExponentialHeightFogComponent)
    if fog:
        fog.set_editor_property("fog_density", 0.006)
        fog.set_editor_property("fog_height_falloff", 0.25)
        fog.set_editor_property("start_distance", 1200.0)
        fog.set_editor_property("fog_inscattering_luminance", unreal.LinearColor(0.48, 0.61, 0.72, 1.0))

# Fixed exposure avoids the previous dark/washed-out adaptation swing.
pp = next((a for a in actors if isinstance(a, unreal.PostProcessVolume)), None)
if not pp:
    pp = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
    pp.set_actor_label("Look | mobile daylight exposure")
pp.set_editor_property("unbound", True)
settings = pp.get_editor_property("settings")
for prop, val in [("override_auto_exposure_method", True), ("auto_exposure_method", unreal.AutoExposureMethod.AEM_HISTOGRAM), ("override_auto_exposure_bias", True), ("auto_exposure_bias", 0.0), ("override_auto_exposure_min_brightness", True), ("auto_exposure_min_brightness", 12.0), ("override_auto_exposure_max_brightness", True), ("auto_exposure_max_brightness", 12.0), ("override_bloom_intensity", True), ("bloom_intensity", 0.18), ("override_vignette_intensity", True), ("vignette_intensity", 0.22)]:
    try: settings.set_editor_property(prop, val)
    except Exception as e: log("PP setting %s skipped: %s" % (prop,e))
try: settings.set_editor_property("saturation", unreal.Vector4(0.94,0.96,1.0,1.0))
except Exception: pass
pp.set_editor_property("settings", settings)

# Add readable urban details and foliage islands with a deliberately small actor budget.
cube = unreal.load_asset("/Engine/BasicShapes/Cube")
def block(label, loc, scale, material, folder):
    existing = next((a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_actor_label() == label), None)
    if existing:
        existing.set_actor_location(unreal.Vector(*loc), False, False)
        existing.set_actor_scale3d(unreal.Vector(*scale))
        apply(existing, instances.get(material))
        return existing
    a = unreal.EditorLevelLibrary.spawn_actor_from_object(cube, unreal.Vector(*loc), unreal.Rotator(0,0,0))
    a.set_actor_label(label); a.set_actor_scale3d(unreal.Vector(*scale)); a.set_folder_path(folder); apply(a, instances.get(material)); return a
# Center-axis crosswalk bars and lane dividers around the plaza approaches.
for i in range(7):
    y = -8500 + i * 520
    block("Road detail | west crosswalk %02d" % i, (-10500,y,8), (0.9,2.2,0.06), "MI_Marking", "Environment/Road Markings")
    block("Road detail | east crosswalk %02d" % i, (10500,y,8), (0.9,2.2,0.06), "MI_Marking", "Environment/Road Markings")
# Raised green planting beds add scale and a believable plaza edge.
for i,(x,y) in enumerate([(-3600,-3000),(3500,-2500),(-3200,2900),(3400,3300),(0,5000)]):
    block("Landscape | planter soil %02d"%i,(x,y,116),(4.5,1.95,0.12),"MI_Green","Environment/Landscape")
    for j in range(3):
        block("Landscape | shrub %02d %02d"%(i,j),(x-260+j*260,y,195),(0.75,0.75,0.65),"MI_Green","Environment/Landscape")

for a in instances.values(): unreal.EditorAssetLibrary.save_loaded_asset(a)
unreal.EditorLevelLibrary.save_current_level()
log("Applied mobile daylight art pass; assets=%d actors=%d" % (len(instances), len(actors)))

