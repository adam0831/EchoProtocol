import unreal
import json
from pathlib import Path
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
root=Path(unreal.Paths.project_dir())
changes=[]
for a in actors.get_all_level_actors():
    label=a.get_actor_label()
    if label=="Exterior daylight":
        a.set_actor_rotation(unreal.Rotator(pitch=-36,yaw=32),False)
        l=a.get_component_by_class(unreal.DirectionalLightComponent)
        l.set_editor_property("intensity",10.0)
        l.set_editor_property("light_color",unreal.Color(221,232,255,255))
        l.set_editor_property("use_temperature",False)
        changes.append(label)
    elif label=="Echo manual exposure":
        p=a.get_editor_property("settings")
        p.set_editor_property("auto_exposure_bias",-.45)
        p.set_editor_property("white_temp",6650.0)
        a.set_editor_property("settings",p)
        changes.append(label)
existing={a.get_actor_label() for a in actors.get_all_level_actors()}
for zone,x,y,z,lumen,temp in (
    ("Lobby Desk",2750,800,337,250,4000),
    ("Lobby Entry",2360,350,338,210,4000),
    ("Office Workstations",2440,2450,733,280,4000),
    ("Main Ground Stair",645,467,350,160,4000),
    ("Server Aisle Entry",3710,1945,1063,220,5000),
    ("Server Aisle Center",3710,2320,1063,265,5000),
    ("Server Aisle Rear",3710,2790,1063,220,5000),
):
    label="Downlight | "+zone
    if label in existing: continue
    actor=actors.spawn_actor_from_class(unreal.RectLight,unreal.Vector(x,y,z),
                                         unreal.Rotator(pitch=-90))
    actor.set_actor_label(label)
    actor.set_folder_path("EchoFacility/Services")
    actor.tags=[unreal.Name("Circuit:L3" if zone.startswith("Server") else "Circuit:L2" if zone.startswith("Office") else "Circuit:Ground")]
    light=actor.get_component_by_class(unreal.RectLightComponent)
    for key,val in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity=float(lumen),
                        attenuation_radius=530.,source_width=90.,source_height=12.,
                        cast_shadows=True,use_temperature=True,temperature=float(temp)).items():
        light.set_editor_property(key,val)
    changes.append(label)
age=0
def save(dt):
    global age
    age+=dt
    if age<3: return
    unreal.unregister_slate_post_tick_callback(handle)
    assert levels.save_current_level()
    (root/"AI/echo_exposure_review_fixes.json").write_text(json.dumps(changes,indent=2)+"\n")
    unreal.log("[EchoFinalLight] Saved exposure, overcast key and aisle downlights")
    unreal.SystemLibrary.quit_editor()
handle=unreal.register_slate_post_tick_callback(save)
