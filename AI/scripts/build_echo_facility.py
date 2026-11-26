"""Generate the M1 facility, dimensional layout records and hook registry."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import runpy
import unreal

parser = argparse.ArgumentParser()
parser.add_argument("--materials", action="store_true")
args = parser.parse_args()
ROOT = Path(unreal.Paths.project_dir())
MAP = "/Game/Maps/L_EchoProtocol_Facility"
KIT = "/Game/Blockout/EchoFacility"
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assets = unreal.EditorAssetLibrary
asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
mesh_editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
if assets.does_asset_exist(MAP):
    assert levels.load_level(MAP)
else:
    assert levels.new_level(MAP)
for actor in actors.get_all_level_actors():
    if unreal.Name("EchoFacilityGenerated") in actor.tags:
        assert actors.destroy_actor(actor)

layout = defaultdict(list)
hooks = []
meshes = {}
floor = "Ground"
material_paths = {
    "wall": "GreyPlaster/MI_GreyPlaster",
    "concrete": "ConcreteFloor/MI_ConcreteFloor",
    "road": "Asphalt02/MI_Asphalt02",
    "brick": "RedBrick/MI_RedBrick",
}
materials = {key: assets.load_asset("/Game/Assets/Surfaces/" + path)
             for key, path in material_paths.items()} if args.materials else {}
if args.materials:
    assert all(materials.values()), materials


def spawn(cls, name, point, tags=(), yaw=0):
    actor = actors.spawn_actor_from_class(cls, unreal.Vector(*point), unreal.Rotator(yaw=yaw))
    assert actor, name
    actor.set_actor_label(name)
    actor.set_folder_path(f"EchoFacility/{floor}")
    actor.tags = [unreal.Name(tag) for tag in ("EchoFacilityGenerated", *tags)]
    return actor


def module(size):
    if size in meshes:
        return meshes[size]
    x, y, z = size
    name = f"SM_BO_Echo_{x}x{y}x{z}"
    path = f"{KIT}/{name}"
    if not assets.does_asset_exist(path):
        # Unreal OBJ importer reads XYZ with Z up, in centimetres. Bake exact dimensions into the mesh, never the actor.
        points = [(-x/2, -y/2, 0), (x/2, -y/2, 0), (x/2, y/2, 0), (-x/2, y/2, 0),
                  (-x/2, -y/2, z), (x/2, -y/2, z), (x/2, y/2, z), (-x/2, y/2, z)]
        faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        lines = ["o " + name] + ["v " + " ".join(map(str, p)) for p in points]
        for i, face in enumerate(faces):
            u, v = ((x,y) if i<2 else (x,z) if i%2==0 else (y,z))
            lines.extend(f"vt {a} {b}" for a,b in ((0,0),(u/100,0),(u/100,v/100),(0,v/100)))
            lines.append("f " + " ".join(f"{vertex+1}/{4*i+j+1}" for j,vertex in enumerate(face)))
        cache = ROOT / "Saved/EchoGeometry"
        cache.mkdir(parents=True, exist_ok=True)
        filename = cache / (name + ".obj")
        filename.write_text("\n".join(lines)+"\n", encoding="ascii")
        task = unreal.AssetImportTask()
        task.filename = str(filename)
        task.destination_path = KIT
        task.destination_name = name
        task.automated = True
        options = unreal.FbxImportUI()
        options.import_materials = False
        options.import_textures = False
        task.options = options
        asset_tools.import_asset_tasks([task])
    mesh = assets.load_asset(path)
    assert isinstance(mesh, unreal.StaticMesh), path
    bounds = mesh.get_bounding_box()
    actual = bounds.max - bounds.min
    assert all(abs(v-t) < 0.2 for v,t in zip((actual.x,actual.y,actual.z), size)), (name, actual)
    body = mesh.get_editor_property("body_setup")
    if mesh_editor.get_simple_collision_count(mesh) != 1:
        mesh_editor.remove_collisions(mesh)
        assert mesh_editor.add_simple_collisions(mesh, unreal.ScriptCollisionShapeType.BOX) >= 0, name
    body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AND_COMPLEX)
    assets.set_metadata_tag(mesh, "AI_Tags", "blockout, echo_protocol")
    assets.set_metadata_tag(mesh, "AI_Desc", "Exact-size facility graybox module")
    assert assets.save_loaded_asset(mesh)
    meshes[size] = mesh
    return mesh


def box(name, x1, y1, x2, y2, bottom, height, why, finish="concrete", tags=()):
    size = (x2-x1,y2-y1,height)
    assert all(v>0 for v in size), (name,size)
    mesh = module(size)
    bounds = mesh.get_bounding_box()
    point = ((x1+x2)/2,(y1+y2)/2,bottom)
    location = (point[0]-(bounds.min.x+bounds.max.x)/2,
                point[1]-(bounds.min.y+bounds.max.y)/2, bottom-bounds.min.z)
    actor = spawn(unreal.StaticMeshActor, name, location, ("Blockout", "TODO:"+finish,*tags))
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(mesh)
    component.set_collision_profile_name("BlockAll")
    component.set_editor_property("disallow_nanite", True)
    if materials:
        component.set_material(0,materials[finish])
    layout[floor].append(dict(label=name, asset=mesh.get_path_name(), loc_cm=point,
                              size_cm=size, yaw=0, purpose=why, tags=list(tags)))


def hook(name,x,y,z,purpose,*tags):
    spawn(unreal.TargetPoint,name,(x,y,z+95),tags)
    hooks.append(dict(floor=floor,name=name,position_cm=[x,y,z],purpose=purpose,tags=tags))


def wall(name, axis, line, start, end, z, height=280, gaps=()):
    def segment(label, a, b, bottom, h):
        if b<=a or h<=0:
            return
        bounds = (a,line,b,line+20) if axis=="x" else (line,a,line+20,b)
        box(label,*bounds,bottom,h,"Encloses occupied space or separates a fire/security zone.","wall")
    cursor=start
    for a,b,clear in sorted(gaps):
        segment(name+" bay",cursor,a,z,height)
        segment(name+" lintel",a,b,z+clear,height-clear)
        cursor=b
    segment(name+" bay",cursor,end,z,height)


def stair(name,x,y,z,rise,reverse=False):
    steps=round(rise/18)
    for index in range(steps):
        offset=(steps-1-index if reverse else index)*28
        top=z+round((index+1)*rise/steps)
        box(f"{name} tread {index+1:02}",x+offset,y,x+offset+28,y+130,top-20,20,
            "Stair tread carries people between floors.")
    # Rail follows the tread profile at 105 cm. Each block is a guard segment.
    for index in range(steps):
        offset=(steps-1-index if reverse else index)*28
        top=z+round((index+1)*rise/steps)
        for edge in (y-8, y+130):
            box(f"{name} guard {index+1:02}",x+offset,edge,x+offset+28,edge+8,top,105,
                "Continuous graybox guard reserves the fall-protection envelope.")


levels_data=[("Basement",-400),("Ground",0),("L2",400),("L3",800),("Roof",1200)]
# Rectangular deck subdivisions leave the two stair wells and elevator shaft open.
holes=[(300,300,916,640),(300,2560,916,2900),(4100,2490,4350,2740)]
for floor,z in levels_data:
    openings=[] if floor=="Basement" else holes[:2] if floor=="Roof" else holes
    if floor=="L2":
        openings=[*openings,(1550,500,3550,1380)]
    xs=sorted({0,4800,*(q for r in openings for q in (r[0],r[2]))})
    ys=sorted({0,3200,*(q for r in openings for q in (r[1],r[3]))})
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):
            if not any(i<=a and b<=k and j<=c and d<=l for i,j,k,l in openings):
                box(f"{floor} deck {a}-{c}",a,c,b,d,z-24,24,"Load-bearing floor or roof deck.",
                    tags=("Sound:Concrete",))
    if floor=="Roof":
        for axis,line,start,end,gaps in (
            ("x",0,0,4800,()),("x",3180,0,4800,((1990,2130,105),)),
            ("y",0,20,3180,()),("y",4780,20,3180,()),
        ):
            wall("Roof parapet",axis,line,start,end,z,105,gaps)
        hook("EX_RoofHelipad",1350,1500,z,"Primary helicopter extraction.","Extraction:Primary","Director:Seal")
        for x in (3680,4180):
            box("Roof HVAC cabinet",x,2450,x+350,2870,z,140,"Mechanical equipment serves the data center.")
        box("Helipad deck marking zone",1220,1110,2150,1890,1200,2,"Designated helicopter pickup deck; markings reserved for later art.","road")
        for x in (1250,2100):
            fixture=spawn(unreal.PointLight,"Helipad circuit fixture",(x,1870,1250),("Circuit:Roof",))
            component=fixture.get_component_by_class(unreal.PointLightComponent)
            component.set_editor_property("intensity",200.0)
            component.set_editor_property("attenuation_radius",400.0)
        hook("Roof stair arrival",1050,455,z,"Main roof stair landing.","Route")
        hook("Roof fire escape landing",2060,3050,z,"Alternative descent to street.","Route")
        continue
    # Double-height lobby rises through the L2 slab opening.
    south_gaps=((2340,2520,210),) if floor=="Ground" else ()
    north_gaps=((1990,2130,210),) if floor in ("Ground","L2","L3") else ()
    wall("South facade","x",0,0,4800,z,400,south_gaps)
    wall("North facade","x",3180,0,4800,z,400,north_gaps)
    wall("West facade","y",0,20,3180,z,400,((1450,1550,210),) if floor=="Basement" else ())
    wall("East facade","y",4780,20,3180,z,400,((1300,1600,350),) if floor=="Ground" else ())
    # The two corridor walls define a 200 cm clear spine. Rooms remain open through labeled doors.
    south_wall=() if floor=="L2" else ((1250,1350,210),(2340,2520,210),(3650,3750,210))
    if south_wall:
        wall("South corridor partition","x",1380,1000,4580,z,280,south_wall)
    wall("North corridor partition","x",1600,1000,4580,z,280,((1250,1350,210),(2010,2110,210),(3650,3750,210)))
    for x in (1700,3200):
        wall("North room division","y",x,1620,3180,z)
        if floor not in ("Ground","L2"):
            wall("South room division","y",x,20,1380,z)
    # Rooms have 280 cm clearance beneath a 120 cm service zone.
    # Ducts stay in the plenum, with markers defining future crawl links.
    if floor=="L3":
        for a,b in ((1100,3660),(3750,4500)):
            box("Vent duct bottom",a,1445,b,1555,z+281,10,"Air distribution duct with a server-branch junction.")
        box("Server vent branch bottom",3660,1555,3770,2510,z+281,10,"Duct branch runs over the server aisle.")
        box("Server vent branch top",3660,1555,3770,2590,z+381,10,"Caps the duct branch.")
        for x in (3660,3760):
            box("Server vent branch side",x,1555,x+10,2590,z+291,90,"Duct branch sidewall.")
        hook("Vent_TrapRoom_Drop",3710,2550,z+291,"Open duct termination over the raised server aisle.","Vent:Drop","Director:TrapRoom")
    else:
        box("Vent duct bottom",1100,1445,4500,1555,z+281,10,"Air distribution duct supporting the crawl route.")
    box("Vent duct top",1100,1445,4500,1555,z+381,10,"Duct roof gives 90 cm internal clearance.")
    for y in (1445,1545):
        runs=((1100,3670),(3760,4500)) if floor=="L3" and y==1545 else ((1100,4500),)
        for a,b in runs:
            box("Vent duct side",a,y,b,y+10,z+291,90,"Seals the air duct wall.")
    hook(f"Vent_{floor}_West",1100,1500,z+291,"Vent entry and crawl-link endpoint.","Vent:Entry")
    hook(f"Vent_{floor}_East",4500,1500,z+291,"Vent exit and crawl-link endpoint.","Vent:Exit")
    for x in (500,):
        box("Main shaft stair divider",x,646,x+20,770,z,280,"Separates stair circulation from the corridor.","wall")
    # Switchback flights alternate adjacent lanes to keep headroom at shared landings.
    index=[key for key,_ in levels_data].index(floor)
    reverse=index%2==1
    for stem,y in (("Main",310),("Emergency",2570)):
        lane=y+(174 if reverse else 0)
        stair(stem+" stair",300,lane,z,400,reverse)
        hook(f"{floor}_{stem}_Landing",1050 if reverse else 190,lane+65,z,"Route to the next stair landing.","Route")
    if floor!="Basement":
        stair("External fire escape",1752,3290+(174 if reverse else 0),z,400,reverse)
    if floor in ("Ground","L2","L3"):
        box("Fire escape access landing",1660,3200,2470,3620,z-20,20,"Level access from the rear facade.")
    if floor=="L3":
        box("Roof fire escape landing",1660,3200,2470,3620,1180,20,"Roof escape landing at the parapet opening.")
    for side_y in (2100,2900):
        hook(f"{floor}_Shaft access {side_y}",4225,side_y,z,"Access side of the maintenance hatch.","Shaft:Access")
    for access_y in (2478,2740):
        if floor!="Basement":
            box("Shaft landing guard",4100,access_y,4350,access_y+12,z,105,"Guard protects the open lift shaft.")
    hook(f"{floor}_Shaft ladder",4225,2620,z,"Ladder traversal node inside the 250 cm shaft.","Shaft:Ladder")
    for dz in range(30,400,30):
        box("Shaft ladder rung",4155,2695,4295,2717,z+dz,5,"Maintenance ladder for emergency access.")
    hook(f"Breaker_{floor}",1500,1750,z,"Power panel for named lighting circuit.","Breaker",f"Circuit:{floor}")
    hook(f"Extinguisher_{floor}",2850,1570,z,"Wall-mounted extinguisher location.","Interactable:Extinguisher")
    hook(f"Alarm_{floor}",3000,1570,z,"Manual fire alarm pull location.","Interactable:Alarm")
    hook(f"Patrol_{floor}_West",1200,1500,z,"Relaxed patrol and search start.","Patrol:Relaxed")
    hook(f"Patrol_{floor}_East",4050,1500,z,"Search and aggressive holding point.","Patrol:Search","Patrol:Aggressive")
    for x in (1310,2060,3695):
        hook(f"{floor}_NorthDoor_{x}",x,1610,z,"100 × 210 door opening with seal mount.","Door:Breachable","Door:Wedgeable","Director:Seal")
    for x in (1300,2400,3700):
        if south_wall:
            hook(f"{floor}_SouthDoor_{x}",x,1390,z,"100 × 210 door opening except lobby double doors.","Door:Breachable","Director:Seal")
    for x in (700,2000,3400,4450):
        lamp=spawn(unreal.PointLight,f"{floor} circuit fixture",(x,1500,z+265),(f"Circuit:{floor}",))
        light=lamp.get_component_by_class(unreal.PointLightComponent)
        light.set_editor_property("intensity",1450.0)
        light.set_editor_property("attenuation_radius",1450.0)
        light.set_editor_property("cast_shadows",False)
    for x,y in ((1300,750),(2400,750),(3700,750),(1300,2400),(2400,2400),(3700,2400)):
        lamp=spawn(unreal.PointLight,f"{floor} room fixture",(x,y,z+250),(f"Circuit:{floor}",))
        light=lamp.get_component_by_class(unreal.PointLightComponent)
        light.set_editor_property("intensity",1250.0)
        light.set_editor_property("attenuation_radius",1300.0)
        light.set_editor_property("cast_shadows",False)

floor="Basement"
box("Storm drain invert",-3600,1400,0,1600,-424,24,"Utility tunnel connects to the stormwater outfall.",tags=("Sound:Concrete",))
for y in (1380,1600):
    box("Utility tunnel retaining wall",-3600,y,0,y+20,-400,220,"Retains soil beside the utility access tunnel.","wall")
box("Utility tunnel crown",-3600,1380,0,1620,-180,20,"Supports the ground above the utility tunnel.")
hook("EN_StormDrain",-2300,1500,-400,"Quiet utility access from storm drain.","Entry:Stealth","Extraction:Drainage","Director:Seal")
hook("Main switchboard",1320,2380,-400,"Electrical distribution for the whole building.","Power:Main")
hook("Plant room",2430,2440,-400,"Mechanical plant service room.","Room")
hook("EX_ElevatorPit",4230,2620,-400,"Secondary escape via shaft to basement.","Extraction:Shaft")
box("Main electrical cabinet",1190,2500,1510,2560,-400,210,"Main switchboard enclosure.")

for x in (-3000,-1800,-600):
    lamp=spawn(unreal.PointLight,"Utility tunnel service light",(x,1500,-214),("Circuit:Basement",))
    light=lamp.get_component_by_class(unreal.PointLightComponent)
    light.set_editor_property("intensity",210.0)
    light.set_editor_property("attenuation_radius",690.0)
    light.set_editor_property("cast_shadows",False)

floor="Ground"
box("Front approach",-240,-1150,4950,0,-24,24,"Public pedestrian approach and street extraction surface.","road",("Sound:Concrete",))
box("Loading apron",4800,1110,5800,1750,-24,24,"Truck loading surface outside the roller shutter.","road",("Sound:Concrete",))
box("Rear service apron",1600,3200,2660,3750,-24,24,"Fire escape discharge and maintenance clearance.","road",("Sound:Concrete",))
hook("EN_Lobby",2430,-800,0,"Fast public entrance to the double-height lobby.","Entry:Loud","Director:Seal")
hook("EN_Loading",5510,1450,0,"Roller shutter loading dock entrance.","Entry:Medium","Door:Breachable","Director:Seal")
hook("Lobby stairwell door",1000,1500,0,"Main stairwell door reserved for the wedge interaction.","Door:Wedgeable","Door:Breachable","Director:Seal")
hook("EX_FireEscape",2060,3500,0,"Fire escape discharges to rear service apron.","Extraction:FireEscape")
hook("Security office",1310,2470,0,"Office serving entry security.","Room")
box("Lobby security desk",2600,720,2930,808,0,108,"Security checkpoint observes the front entry.")
hook("Loading roller shutter",4790,1450,0,"3 m × 3.5 m clear truck entrance, shutter retracted.","Director:Seal","Door:Breachable")
for name,point,yaw in (
    ("Start | Lobby",(2430,-800,105),90),
    ("Start | Loading",(5510,1450,105),180),
    ("Start | Drain",(-2300,1500,-295),0),
):
    actor=spawn(unreal.PlayerStart,name,point,("EntryStart",),yaw)
    actor.set_editor_property("player_start_tag",unreal.Name(name.split(" | ")[-1]))
floor="L2"
hook("OBJ_SecureRoom",3700,2490,400,"Secure office candidate for movable objective.","Objective:SecureRoom")
hook("Open-plan offices",2300,2350,400,"Staff work area.","Room")
hook("Meeting room",1350,2440,400,"Enclosed conference room.","Room")
floor="L3"
box("Server raised deck",3300,1820,4740,3060,800,60,"60 cm cable void below the server hall.",tags=("Sound:RaisedFloor",))
for i in range(4):
    box(f"Server floor step {i+1}",3600,1620+i*50,3810,1670+i*50,800,(i+1)*15,"Threshold steps onto raised data floor.")
for x in (3420,3980,4500):
    box("Server rack row",x,2190,x+64,2840,860,198,"Rack cabinets on raised floor with cold aisles.")
hook("OBJ_ServerDrive",3700,2550,860,"Drive location inside the server hall.","Objective:ServerHall")
hook("OBJ_ControlTerminal",2400,2460,800,"Data center control room objective candidate.","Objective:ControlRoom")

floor="Roof"
hook("Breaker_Roof",1110,420,1200,"Roof HVAC and helipad lighting circuit panel.","Breaker","Circuit:Roof")
floor="Services"
sun=spawn(unreal.DirectionalLight,"Exterior daylight",(2300,1600,1700),("Circuit:Daylight",))
sun.set_actor_rotation(unreal.Rotator(pitch=-48,yaw=32),False)
sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property("intensity",4.5)
spawn(unreal.SkyAtmosphere,"Sky atmosphere",(0,0,0))
sky=spawn(unreal.SkyLight,"Exterior ambient light",(0,0,0),("Circuit:Daylight",))
skylight=sky.get_component_by_class(unreal.SkyLightComponent)
skylight.set_editor_property("mobility",unreal.ComponentMobility.MOVABLE)
skylight.set_editor_property("real_time_capture",True)
world=editor.get_editor_world()
unreal.SystemLibrary.execute_console_command(world,"BRUSH ADDVOLUME CLASS=/Script/NavigationSystem.NavMeshBoundsVolume")
nav=next(a for a in actors.get_all_level_actors() if isinstance(a,unreal.NavMeshBoundsVolume))
nav.set_actor_label("Facility navigation bounds")
nav.set_folder_path("EchoFacility/Services")
nav.tags=[unreal.Name("EchoFacilityGenerated")]
nav.set_actor_location(unreal.Vector(1100,1400,480),False,False)
nav.set_actor_scale3d(unreal.Vector(53,25,11))
unreal.SystemLibrary.execute_console_command(world,"MAP REBUILD")
unreal.SystemLibrary.execute_console_command(world,"BUILDPATHS")
unreal.log(f"[ShopVerify] Nav bounds {nav.get_actor_bounds(False)}")
assert levels.save_current_level()
for key,items in layout.items():
    target=ROOT / "Layouts" / f"facility_{key.lower()}.json"
    target.write_text(json.dumps({"units":"cm","floor":key,"items":items},indent=2)+"\n",encoding="utf-8")
(ROOT / "Layouts/facility_hooks.json").write_text(json.dumps(hooks,indent=2)+"\n",encoding="utf-8")
header=["# Echowell Systems facility hooks","","Positions in Unreal centimetres, measured at the floor or traversal surface.",
        "Tagged TargetPoints reserve interactions; shutters, seals and circuits are authored hooks for later milestones.",
        "", "| Floor | Name | X, Y, Z | Purpose | Tags |","| --- | --- | --- | --- | --- |"]
for entry in hooks:
    header.append(f"| {entry['floor']} | {entry['name']} | {', '.join(map(str,entry['position_cm']))} | {entry['purpose']} | {', '.join(entry['tags'])} |")
(ROOT/"docs/MAP_HOOKS.md").write_text("\n".join(header)+"\n",encoding="utf-8")
runpy.run_path(str(ROOT / "AI/export_asset_manifest.py"), run_name="__main__")
unreal.log(f"[ShopVerify] Echowell facility saved: {sum(map(len,layout.values()))} graybox components, {len(hooks)} hooks, materials={args.materials}")
