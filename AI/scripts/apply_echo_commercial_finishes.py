"""Import sourced commercial finishes, assign room-appropriate materials, and balance white light."""
import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir())
lib=unreal.EditorAssetLibrary
edit=unreal.MaterialEditingLibrary
tools=unreal.AssetToolsHelpers.get_asset_tools()
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
master=lib.load_asset("/Game/EchoProtocol/Architecture/Materials/M_Surface_Master")
assert master
changes, imported=[], []
base="/Game/Assets/PolyHaven/Commercial"

def asset_import(file, folder, name, source):
    package=f"{folder}/{name}"
    texture=lib.load_asset(package) if lib.does_asset_exist(package) else None
    if not texture:
        task=unreal.AssetImportTask()
        task.filename=str(file)
        task.destination_path=folder
        task.destination_name=name
        task.automated=True
        tools.import_asset_tasks([task])
        texture=lib.load_asset(package)
    assert isinstance(texture,unreal.Texture),file
    lib.set_metadata_tag(texture,"AI_Source",source)
    lib.set_metadata_tag(texture,"AI_License","CC0-1.0")
    if isinstance(texture,unreal.Texture2D):
        texture.set_editor_property("srgb",name.endswith("_D"))
        if name.endswith("_N"):
            texture.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_NORMALMAP)
        elif not name.endswith("_D"):
            texture.set_editor_property("compression_settings",unreal.TextureCompressionSettings.TC_MASKS)
    assert lib.save_loaded_asset(texture,only_if_is_dirty=False)
    imported.append(dict(path=texture.get_path_name(),source=source))
    return texture

def create_instance(name, textures, folder, metres, source):
    if not all(k in textures for k in ("D","N","R")):
        return None
    path=f"{folder}/MI_{name}"
    instance=lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(
        "MI_"+name,folder,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    edit.set_material_instance_parent(instance,master)
    for key,value in dict(BaseColor=textures["D"],NormalMap=textures["N"],RoughnessMap=textures["R"],
                          SecondaryColor=textures["D"]).items():
        edit.set_material_instance_texture_parameter_value(instance,key,value)
    for key,value in dict(RealSizeMeters=metres,UseWorldXY=0.,SecondaryBlend=.15,DirtMaskStrength=.2).items():
        edit.set_material_instance_scalar_parameter_value(instance,key,value)
    edit.update_material_instance(instance)
    lib.set_metadata_tag(instance,"AI_Source",source)
    lib.set_metadata_tag(instance,"AI_License","CC0-1.0")
    assert lib.save_loaded_asset(instance,only_if_is_dirty=False)
    return instance

path=root/"SourceArt/PolyHaven/Commercial"
surfaces={}
meters={"concrete_wall_008":2.0,"concrete_floor":2.1,"metal_plate_02":2.0,
        "asphalt_02":3.0,"grey_tiles":2.0,"dirty_carpet":2.0,"plywood":2.0,
        "rusty_metal_grid":2.0,"white_stucco":2.0}
for folder in sorted(p for p in path.iterdir() if p.is_dir()):
    asset=folder.name
    dest=f"{base}/{asset}"
    source=f"https://polyhaven.com/a/{asset}"
    textures={p.stem.rsplit("_",1)[-1]:asset_import(p,dest,p.stem,source) for p in sorted(folder.glob("*.jpg"))}
    surfaces[asset]=create_instance(asset,textures,dest,meters.get(asset,2.0),source)

sky={}
for file in sorted(path.glob("*.hdr")):
    source=f"https://polyhaven.com/a/{file.stem.removeprefix('T_').removesuffix('_HDR')}"
    sky[file.stem]=asset_import(file,f"{base}/HDRI",file.stem,source)

ambient=root/"SourceArt/AmbientCG/Commercial"
for folder in sorted(p for p in ambient.iterdir() if p.is_dir()) if ambient.exists() else []:
    dest=f"/Game/Assets/AmbientCG/Commercial/{folder.name}"
    source=f"https://ambientcg.com/view?id={folder.name}"
    textures={}
    for label,suffix in (("Color","D"),("NormalDX","N"),("Roughness","R"),("Displacement","H"),
                         ("AmbientOcclusion","AO"),("Metalness","M"),("Opacity","Opacity")):
        file=next(folder.glob(f"*_{label}.jpg"),None)
        if file:
            textures[suffix]=asset_import(file,dest,f"T_{folder.name}_{suffix}",source)
    surfaces[folder.name]=create_instance(folder.name,textures,dest,2.0,source)

def note(actor, detail):
    changes.append(dict(actor=actor.get_actor_label(),path=actor.get_path_name(),change=detail))

for actor in actors.get_all_level_actors():
    label=actor.get_actor_label()
    floor=str(actor.get_folder_path()).rsplit("/",1)[-1]
    mesh=actor.get_component_by_class(unreal.StaticMeshComponent)
    chosen=None
    if mesh and not actor.get_editor_property("hidden"):
        if "deck" in label.lower() or label in ("Server floor step 1","Server floor step 2","Server floor step 3","Server floor step 4"):
            chosen={"Basement":"concrete_floor","Ground":"grey_tiles","L2":"dirty_carpet",
                    "L3":"grey_tiles","Roof":"asphalt_02"}.get(floor)
            if "raised deck" in label.lower(): chosen="grey_tiles"
        if any(term in label.lower() for term in ("wall","partition","division","facade bay","facade lintel","parapet")):
            if floor=="Basement": chosen="concrete_wall_008"
            elif floor in ("Ground","L2","L3"): chosen="white_stucco"
        if label in ("Utility tunnel crown","Storm drain invert"):
            chosen="concrete_wall_008"
        if label.startswith(("Shaft ladder rung","Vent duct","Server vent branch")):
            chosen="metal_plate_02"
        if chosen and surfaces.get(chosen):
            mesh.set_material(0,surfaces[chosen])
            note(actor,f"Replaced the finish with {chosen}")
    light=actor.get_component_by_class(unreal.LightComponent)
    if light and floor in ("Ground","L2","L3") and isinstance(light,unreal.PointLightComponent):
        light.set_editor_property("use_temperature",True)
        light.set_editor_property("temperature",5000.0 if floor=="L3" else 4250.0)
        light.set_editor_property("intensity",105.0)
        note(actor,"Balanced the commercial ceiling fixture and reduced the hotspot")
    if label=="Exterior ambient light" and "T_hanger_exterior_cloudy_HDR" in sky:
        actor.get_component_by_class(unreal.SkyLightComponent).set_cubemap(sky["T_hanger_exterior_cloudy_HDR"])
        note(actor,"Switched lighting-only cubemap to Hanger Exterior Cloudy")
    if label=="Echo manual exposure":
        p=actor.get_editor_property("settings")
        p.set_editor_property("white_temp",5100.0)
        p.set_editor_property("auto_exposure_bias",-0.75)
        actor.set_editor_property("settings",p)
        note(actor,"Neutralized the previous amber white balance")

# Broad occupied-area lighting at mounting height, with room-specific placement.
for floor, z, layout in (
    ("Ground", 320, [(1200,510),(2100,500),(3060,490),(3900,560),(1100,1130),(2200,1150),(3200,1150),(4100,1130)]),
    ("L2", 710, [(2000,2180),(2650,2180),(2900,2720),(2140,2800),(3730,2300),(1190,2250)]),
    ("L3", 1105, [(3695,2050),(3695,2460),(3695,2850),(2400,2270),(2640,2670)]),
):
    for x, y in layout:
        label = f"Commercial ceiling fill | {floor} {x}/{y}"
        if any(a.get_actor_label()==label for a in actors.get_all_level_actors()):
            continue
        actor = actors.spawn_actor_from_class(unreal.RectLight,unreal.Vector(x,y,z),unreal.Rotator(pitch=-90))
        actor.set_actor_label(label)
        actor.set_folder_path(f"EchoFacility/{floor}")
        actor.tags = [unreal.Name(f"Circuit:{floor}")]
        light = actor.get_component_by_class(unreal.RectLightComponent)
        for key,value in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity=190.0,
                              attenuation_radius=920.0,source_width=120.0,source_height=65.0,
                              cast_shadows=True,use_temperature=True,temperature=5000.0 if floor=="L3" else 4350.0).items():
            light.set_editor_property(key,value)
        note(actor,"Added broad neutral overhead coverage for an occupied commercial room")

def save(dt):
    global elapsed
    elapsed+=dt
    if elapsed<3: return
    unreal.unregister_slate_post_tick_callback(handle)
    assert levels.save_current_level()
    (root/"AI/echo_commercial_finish_fixes.json").write_text(json.dumps(dict(imported=imported,changes=changes),indent=2)+"\n")
    unreal.log(f"[EchoCommercial] Saved {len(imported)} textures and {len(changes)} actor changes")
    unreal.SystemLibrary.quit_editor()
elapsed=0
handle=unreal.register_slate_post_tick_callback(save)

