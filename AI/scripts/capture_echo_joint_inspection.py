"""Capture temporary exterior-light seam inspection views without saving lighting changes."""
from pathlib import Path
import unreal
ed=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_name()=="L_EchoProtocol_Facility"
for actor in ed.get_all_level_actors():
    if actor.get_actor_label()=="Ceiling fluorescent fixture":
        # The fixture's emissive mesh keeps glowing independently of its light component.
        mesh=actor.get_component_by_class(unreal.StaticMeshComponent)
        for slot in range(mesh.get_num_materials()):
            material=mesh.get_material(slot)
            if material and "glass" in material.get_name().lower():
                mesh.set_material(slot,unreal.EditorAssetLibrary.load_asset(
                    "/Game/Assets/PolyHaven/Commercial/metal_plate_02/MI_metal_plate_02"))
    if isinstance(actor,(unreal.Light,unreal.SkyLight)):
        label=actor.get_actor_label()
        light=actor.get_component_by_class(unreal.LightComponent)
        if light:
            light.set_editor_property("intensity",18.0 if label=="Exterior daylight" else 0.0)
        elif isinstance(actor,unreal.SkyLight):
            actor.get_component_by_class(unreal.SkyLightComponent).set_editor_property("intensity",0.0)
out=Path(unreal.Paths.project_dir())/"Saved/Screenshots/EchoSeamInspectionFinal"
out.mkdir(parents=True,exist_ok=True)
views=[("Tunnel",(-1750,1500,-246),0,0)]
for floor,z in (("Basement",-400),("Ground",0),("L2",400),("L3",800)):
    for room,x,y,yaw in (
        ("WestCore",175,1560,53),("MainStair",200,370,5),("EmergencyStair",190,2635,3),
        ("Spine",1130,1500,0),("NorthWest",1300,2100,73),("NorthMiddle",2050,2110,55),
        ("NorthEast",3700,2100,68),
    ):
        if floor=="L3" and room=="NorthEast": z_offset=60
        else:z_offset=0
        views.append((f"{floor}-{room}",(x,y,z+160+z_offset),0,yaw))
    if floor in ("Basement","L3"):
        for n,x in enumerate((1200,2400,3700),1):
            views.append((f"{floor}-SouthRoom{n}",(x,950,z+165),0,-86))
views.extend([("Ground-Lobby",(2400,800,165),10,110),("L2-OpenOffice",(2400,1860,565),0,91)])
idx=0
ready=0.0
task=None
name=None
def tick(dt):
    global idx,task,name,ready
    ready+=dt
    if ready<1.25:return
    if task:
        if not (out/(name+".png")).is_file():return
        unreal.log(f"[EchoDark] {name}")
        task=None
    if idx>=len(views):
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.log(f"[EchoDark] Captured {idx} inspection views; world lighting changes unsaved")
        unreal.SystemLibrary.quit_editor()
        return
    ready=0
    name,point,pitch,yaw=views[idx]
    (out/(name+".png")).unlink(missing_ok=True)
    idx+=1
    camera=ed.spawn_actor_from_class(unreal.CameraActor,unreal.Vector(*point),unreal.Rotator(pitch=pitch,yaw=yaw),transient=True)
    task=unreal.AutomationLibrary.take_high_res_screenshot(1280,720,str(out/(name+".png")),camera,delay=.35)
handle=unreal.register_slate_post_tick_callback(tick)
