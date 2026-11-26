"""Set desktop Echo lighting, with photographic HDRI contributing only to illumination."""
import json
from pathlib import Path
import unreal

root=Path(unreal.Paths.project_dir())
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world=editor.get_editor_world()
assert world.get_name()=="L_EchoProtocol_Facility"
changes=[]

def record(actor, fix):
    changes.append(dict(actor=actor.get_actor_label(), path=actor.get_path_name(), fix=fix))

def get_or_spawn(cls, label, loc=(0,0,0)):
    actor=next((a for a in actors.get_all_level_actors() if a.get_actor_label()==label),None)
    if not actor:
        actor=actors.spawn_actor_from_class(cls,unreal.Vector(*loc))
        actor.set_actor_label(label)
        actor.set_folder_path("EchoFacility/Services")
    return actor

for actor in actors.get_all_level_actors():
    label=actor.get_actor_label()
    if label=="Echo HDRI sky":
        record(actor,"Removed photographic dome from the rendered scene; retained the HDRI on the sky light")
        assert actors.destroy_actor(actor)
    elif label=="Exterior daylight":
        sun=actor.get_component_by_class(unreal.DirectionalLightComponent)
        sun.set_editor_property("intensity",1.6)
        sun.set_editor_property("light_source_angle",8.0)
        sun.set_editor_property("cast_shadows",True)
        sun.set_editor_property("use_temperature",True)
        sun.set_editor_property("temperature",6500)
        record(actor,"Softened overcast key and reduced direct intensity")
    elif label=="Exterior ambient light":
        sky=actor.get_component_by_class(unreal.SkyLightComponent)
        sky.set_editor_property("intensity",0.8)
        sky.set_editor_property("cast_shadows",True)
        record(actor,"Retained the Poly Haven cubemap for illumination and reflection")
    elif label.startswith("Tunnel seepage stain"):
        record(actor,"Removed incorrectly masked rectangular stain projection")
        assert actors.destroy_actor(actor)
    else:
        light=actor.get_component_by_class(unreal.PointLightComponent)
        if light:
            folder=str(actor.get_folder_path()).rsplit("/",1)[-1]
            color={"Basement":3300,"Ground":4200,"L2":4000,"L3":5000,"Roof":4500}.get(folder,4200)
            light.set_editor_property("cast_shadows",True)
            light.set_editor_property("use_temperature",True)
            light.set_editor_property("temperature",float(color))
            intensity=170 if "circuit fixture" in label and folder not in ("L3","Roof") else 130
            light.set_editor_property("intensity",float(intensity))
            light.set_editor_property("source_radius",12.0)
            record(actor,f"Shadowed {color} K fixture at {intensity} lumens")

get_or_spawn(unreal.SkyAtmosphere,"Echo atmospheric sky")
fog=get_or_spawn(unreal.ExponentialHeightFog,"Echo district haze",(0,0,0))
fc=fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
fc.set_editor_property("fog_density",0.008)
fc.set_editor_property("start_distance",4500.0)
volume=get_or_spawn(unreal.PostProcessVolume,"Echo manual exposure")
volume.set_editor_property("unbound",True)
volume.set_editor_property("priority",30.0)
settings=volume.get_editor_property("settings")
for name,value in {
    "auto_exposure_method":unreal.AutoExposureMethod.AEM_MANUAL,
    "auto_exposure_apply_physical_camera_exposure":False,
    "auto_exposure_bias":-1.2,
    "bloom_intensity":0.1,
    "ambient_occlusion_intensity":0.75,
    "ambient_occlusion_radius":90.0,
    "color_saturation":unreal.Vector4(.91,.93,.95,1.0),
}.items():
    settings.set_editor_property("override_"+name,True)
    settings.set_editor_property(name,value)
volume.set_editor_property("settings",settings)
record(volume,"Set manual exposure, restrained bloom, ambient occlusion and muted daylight color")

def finish(dt):
    global age
    age+=dt
    if age<3: return
    unreal.unregister_slate_post_tick_callback(handle)
    assert levels.save_current_level()
    (root/"AI/echo_relLight_fixes.json").write_text(json.dumps(changes,indent=2)+"\n",encoding="utf-8")
    unreal.log(f"[EchoLighting] Saved {len(changes)} lighting fixes")
    unreal.SystemLibrary.quit_editor()
age=0
handle=unreal.register_slate_post_tick_callback(finish)
