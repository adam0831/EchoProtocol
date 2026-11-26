"""Inventory physical geometry and report measured overlap, grid and support issues."""
import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir())
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world=editor.get_editor_world()
mesh_actors=[a for a in scene.get_all_level_actors() if isinstance(a,unreal.StaticMeshActor)]
bounds=[]
issues=[]
V=unreal.Vector
def coords(v): return [v.x,v.y,v.z]
for actor in mesh_actors:
    comp=actor.get_component_by_class(unreal.StaticMeshComponent)
    mesh=comp.get_editor_property("static_mesh")
    if not mesh or not comp.get_editor_property("visible") or actor.get_editor_property("hidden"):
        continue
    center,extent=actor.get_actor_bounds(False)
    low,high=coords(center-extent),coords(center+extent)
    label=actor.get_actor_label()
    bounds.append((label,actor.get_name(),low,high))
    if any(abs(n-1)>0.01 for n in coords(actor.get_actor_scale3d())):
        issues.append(dict(actor=label,issue="non-unit actor scale"))
    if "deck" in label.lower() or "facade bay" in label.lower() or "partition bay" in label.lower():
        if any(abs(x-round(x/10)*10)>.3 for x in low[:2]+high[:2]):
            issues.append(dict(actor=label,issue="structural edge off 10 cm grid",bounds_cm=[low,high]))
    if any(tag in label.lower() for tag in ("desk","workbench","generator","condenser","kiosk","bollard")):
        start=V(center.x,center.y,low[2]+30)
        end=V(center.x,center.y,low[2]-10)
        hit=unreal.SystemLibrary.line_trace_single_by_profile(world,start,end,"Pawn",
                                                    False,[actor],unreal.DrawDebugTrace.NONE,True)
        if not hit:
            issues.append(dict(actor=label,issue="base support not found within 10 cm",bounds_cm=[low,high]))

for i,(label,name,low,high) in enumerate(bounds):
    for other,_,other_low,other_high in bounds[i+1:]:
        overlap=[min(a,b)-max(c,d) for a,b,c,d in zip(high,other_high,low,other_low)]
        if all(abs(a-b)<.2 for a,b in zip(low+high,other_low+other_high)):
            issues.append(dict(actor=label,other=other,issue="duplicate bounds; inspect coincident faces",bounds_cm=[low,high]))
        elif min(overlap)>0.5 and all(tag in (label.lower()+other.lower()) for tag in ("deck","landing")):
            issues.append(dict(actor=label,other=other,issue="deck intersects landing",overlap_cm=overlap))
counts={}
for item in issues: counts[item["issue"]]=counts.get(item["issue"],0)+1
(root/"AI/echo_geometry_audit.json").write_text(json.dumps(dict(meshes=len(bounds),counts=counts,issues=issues),indent=2)+"\n")
unreal.log(f"[EchoGeometryQA] {len(bounds)} visible static meshes, {len(issues)} flags: {counts}")
unreal.SystemLibrary.quit_editor()
