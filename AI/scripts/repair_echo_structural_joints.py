"""Seal measured structural joints and verify the saved Echo facility at 25 cm spacing."""
import json
import math
import sys
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir())
V=unreal.Vector
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world=editor.get_editor_world()
assert world.get_name()=="L_EchoProtocol_Facility"
assets=unreal.EditorAssetLibrary
mesh_editor=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
asset_tools=unreal.AssetToolsHelpers.get_asset_tools()
KIT="/Game/Blockout/EchoFacility"
meshes={}
source=(ROOT/"AI/scripts/build_echo_facility.py").read_text(encoding="utf-8")
exec(compile(source[source.index("def module(size):"):source.index("def box(")],"build_echo_facility.py","exec"))
elevations={"Basement":-400,"Ground":0,"L2":400,"L3":800,"Roof":1200}


def bounds(a):
    c,e=a.get_actor_bounds(False)
    return [c.x-e.x,c.y-e.y,c.z-e.z],[c.x+e.x,c.y+e.y,c.z+e.z]


def parts():
    for a in actors.get_all_level_actors():
        if not isinstance(a,unreal.StaticMeshActor) or (a.get_editor_property("hidden") and " ramp" not in a.get_actor_label()):
            continue
        floor=str(a.get_folder_path()).rsplit("/",1)[-1]
        name=a.get_actor_label()
        if name.startswith("Seam stair landing ") or " ramp" in name and floor=="Traversal":
            yield a,"Traversal","landing" if name.startswith("Seam") else "ramp"
            continue
        if floor not in elevations:
            continue
        if name.startswith(("South facade ","North facade ","West facade ","East facade ","Roof parapet","Utility tunnel retaining wall",
                             "Main shaft stair divider")) or "partition " in name or "division " in name:
            yield a,floor,"wall"
        elif name.startswith(tuple(f+" deck " for f in elevations)) or name in ("Storm drain invert","Utility tunnel crown"):
            yield a,floor,"slab"
        elif name.startswith("Fire escape ") and any(token in name for token in ("walk","platform")):
            yield a,floor,"landing"


def plan(a,floor):
    name=a.get_actor_label()
    lo,hi=bounds(a)
    lo,hi=[round(x) for x in lo],[round(x) for x in hi]
    z=elevations[floor]
    if name=="Utility tunnel retaining wall":
        lo[2],hi[2]=-405,-175
        hi[0]=5
        return lo,hi
    if "lintel" not in name:
        lo[2]=z-5
    if floor=="Roof":
        return lo,hi
    hi[2]=z+405
    if name.startswith(("West facade","East facade")):
        if lo[1]==20: lo[1]=0
        if hi[1]==3180: hi[1]=3200
    if name.startswith("North room division"):
        lo[1],hi[1]=1600,3200
    if name.startswith("South room division"):
        lo[1],hi[1]=0,1400
    return lo,hi


def replace(a,lo,hi):
    mesh=module(tuple(y-x for x,y in zip(lo,hi)))
    b=mesh.get_bounding_box()
    component=a.get_component_by_class(unreal.StaticMeshComponent)
    material=component.get_material(0)
    a.set_actor_location(V((lo[0]+hi[0]-b.min.x-b.max.x)/2,
                           (lo[1]+hi[1]-b.min.y-b.max.y)/2,lo[2]-b.min.z),False,True)
    component.set_static_mesh(mesh)
    component.set_material(0,material)
    component.set_collision_profile_name("BlockAll")
    component.set_editor_property("disallow_nanite",True)


def samples(lo,hi):
    if hi-lo<2: return []
    return [min(hi-1,lo+1+25*i) for i in range(math.ceil((hi-lo-2)/25)+1)]


def verify(play, source):
    # Limit test contacts to the intended structural assemblies; furniture and guards cannot mask failures.
    structural={a.get_name() for a,_,_,_,_ in source}
    ignored=[a for a in unreal.GameplayStatics.get_all_actors_of_class(play,unreal.Actor) if a.get_name() not in structural]
    counts={}
    gaps=[]
    def trace(kind,owners,start,end):
        counts[kind]=counts.get(kind,0)+1
        hit=unreal.SystemLibrary.line_trace_single(play,V(*start),V(*end),
                unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,False,ignored,unreal.DrawDebugTrace.NONE,True)
        if not hit:
            gaps.append(dict(joint=kind,actors=owners,start_cm=start,end_cm=end))
    walls=[]
    slabs=[]
    for a,f,kind,lo,hi in source:
        if kind=="wall":
            walls.append((a,f,lo,hi))
        else:
            slabs.append((a,f,kind,lo,hi))
    for a,f,lo,hi in walls:
        name=a.get_actor_label()
        floor=elevations[f]
        axis=0 if hi[0]-lo[0]>hi[1]-lo[1] else 1
        normal=1-axis
        for along in samples(lo[axis],hi[axis]):
            for joint,z in (("wall-floor",floor+1),("wall-ceiling",floor+375)):
                if joint=="wall-ceiling" and f=="Roof": continue
                if name=="Utility tunnel retaining wall" and joint=="wall-ceiling": z=-181
                if joint=="wall-floor" and "lintel" in name: continue
                start=[0,0,z];end=[0,0,z]
                start[axis]=end[axis]=along
                start[normal]=lo[normal]-5
                end[normal]=hi[normal]+5
                trace(joint,[name,str(a.get_folder_path())],start,end)
    for i,(a,f,lo,hi) in enumerate(walls):
        for b,g,other,top in walls[i+1:]:
            if f!=g: continue
            xy=[min(hi[d],top[d])-max(lo[d],other[d]) for d in (0,1)]
            if min(xy)<-.2 or max(xy)<1: continue
            # Corner or butt joint: sample through the centre of the designed contact band.
            if min(xy)>21: continue
            z0=max(lo[2],other[2]);z1=min(hi[2],top[2])
            cx=(max(lo[0],other[0])+min(hi[0],top[0]))/2
            cy=(max(lo[1],other[1])+min(hi[1],top[1]))/2
            for z in samples(z0,z1):
                trace("wall-wall",[a.get_actor_label(),b.get_actor_label()],
                      (cx-35,cy-35,z),(cx+35,cy+35,z))
    for i,(a,f,kind,lo,hi) in enumerate(slabs):
        for b,g,other_kind,other,top in slabs[i+1:]:
            if f!=g or abs(hi[2]-top[2])>.2: continue
            for axis in (0,1):
                seam=hi[axis] if abs(hi[axis]-other[axis])<.2 else top[axis] if abs(top[axis]-lo[axis])<.2 else None
                if seam is None: continue
                side=1-axis
                for t in samples(max(lo[side],other[side]),min(hi[side],top[side])):
                    p=[0,0,hi[2]+2];q=[0,0,hi[2]-4]
                    p[axis]=seam-0.15; q[axis]=seam+0.15
                    p[side]=q[side]=t
                    trace("landing-floor" if "landing" in (kind,other_kind) else "slab-slab",
                          [a.get_actor_label(),b.get_actor_label()],p,q)
    ramps=[r for r in slabs if r[2]=="ramp"]
    plates=[r for r in slabs if r[0].get_actor_label().startswith("Seam stair landing ")]
    for ramp,_,_,lo,hi in ramps:
        name=ramp.get_actor_label()
        prefix=name.split()[0]
        if "External" in name:
            continue  # Exterior flights join purpose-built landings and are covered by the separate route test.
        landing_z=elevations[prefix]+400
        end_x=lo[0] if prefix in ("Ground","L3") else hi[0]
        plate=next((r for r in plates if r[0].get_actor_label()=="Seam stair landing "+name),None)
        for t in samples(lo[1]+5,hi[1]-5):
            owners=[name,plate[0].get_actor_label() if plate else "Missing landing strip"]
            trace("stair-landing",owners,(end_x,t,landing_z+2),(end_x,t,landing_z-4))
    data=dict(spacing_cm=25,structural_pieces=len(source),samples=counts,
              gap_count=len(gaps),gaps=gaps,
              coverage="Structural wall surfaces, wall intersections and coplanar slab/landing edges. Designed doors and voids excluded; ramp endpoints checked separately.")
    (ROOT/"AI/echo_structural_joint_audit.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    unreal.log(f"[EchoSeams] traces={sum(counts.values())} gaps={len(gaps)} {counts}")


def run():
    if "--repair" not in sys.argv:
        start_verification()
        return
    fixes=[]
    for a,f,kind in list(parts()):
        if kind=="landing" and a.get_actor_label().startswith("Fire escape facade walk"):
            name=a.get_actor_label()
            z=elevations[f]
            lo,hi=([1900,3282,z-20],[2220,3428,z]) if name.endswith("extension") else ([1600,3200,z-20],[2520,3282,z])
            previous=bounds(a)
            if any(abs(x-y)>.2 for x,y in zip(previous[0]+previous[1],lo+hi)):
                replace(a,lo,hi)
                fixes.append(dict(actor=name,path=a.get_path_name(),floor=f,before_cm=previous,after_cm=[lo,hi],
                                  change="Restored the 20 cm walking slab; its facade name had caused wall extension."))
            continue
        if kind!="wall": continue
        previous=bounds(a)
        lo,hi=plan(a,f)
        if all(abs(x-y)<.2 for x,y in zip(previous[0]+previous[1],lo+hi)): continue
        replace(a,lo,hi)
        fixes.append(dict(actor=a.get_actor_label(),path=a.get_path_name(),floor=f,
                          before_cm=previous,after_cm=[lo,hi],
                          change="Rebuilt exact-size module with five-centimetre embed and structural overlaps"))
    existing={a.get_actor_label():a for a in actors.get_all_level_actors()}
    for ramp,f,k in list(parts()):
        if k!="ramp" or "External" in ramp.get_actor_label():
            continue
        name=ramp.get_actor_label()
        floor=name.split()[0]
        z=elevations[floor]+400
        lo,hi=bounds(ramp)
        x=round(lo[0] if floor in ("Ground","L3") else hi[0])
        y0,y1=round(lo[1]),round(hi[1])
        label="Seam stair landing "+name
        if label in existing: continue
        a=actors.spawn_actor_from_class(unreal.StaticMeshActor,V(x,(y0+y1)/2,z-20))
        a.set_actor_label(label)
        a.set_folder_path("EchoFacility/Traversal")
        actor_component=a.get_component_by_class(unreal.StaticMeshComponent)
        replace(a,[x-10,y0,z-20],[x+10,y1,z])
        actor_component.set_material(0,assets.load_asset("/Game/Assets/PolyHaven/Commercial/concrete_floor/MI_concrete_floor"))
        fixes.append(dict(actor=label,path=a.get_path_name(),floor=floor,
                          change="Added flush full-width closure overlapping the ramp edge and adjacent slab"))
    def save(dt):
        global age
        age+=dt
        if age<3:return
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.execute_console_command(world,"BUILDPATHS")
        assert levels.save_current_level()
        log=ROOT/"AI/echo_structural_joint_fixes.json"
        history=json.loads(log.read_text(encoding="utf-8")) if log.exists() else []
        log.write_text(json.dumps(history+fixes,indent=2)+"\n",encoding="utf-8")
        unreal.log(f"[EchoSeams] saved {len(fixes)} wall repairs")
        unreal.SystemLibrary.quit_editor()
    global age,handle
    age=0
    handle=unreal.register_slate_post_tick_callback(save)

def start_verification():
    source=[(a,f,k,*bounds(a)) for a,f,k in parts()]
    assert len(source)>200
    levels.editor_request_begin_play()
    age=0
    def tick(dt):
        nonlocal age
        play=editor.get_game_world()
        if not play:return
        age+=dt
        if age<1:return
        unreal.unregister_slate_post_tick_callback(handle)
        verify(play, source)
        levels.editor_request_end_play()
        unreal.SystemLibrary.quit_editor()
    handle=unreal.register_slate_post_tick_callback(tick)

run()