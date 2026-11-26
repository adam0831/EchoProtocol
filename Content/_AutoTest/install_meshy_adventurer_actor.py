"""Place the original Meshy adventurer as an ambient resident, not a combatant."""
import json
import math
from pathlib import Path
import traceback
import unreal

ROOT=Path(unreal.Paths.project_dir())
LIB=unreal.EditorAssetLibrary
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V=unreal.Vector

def install():
    world=EDITOR.get_editor_world()
    assert world.get_name()=='L_EchoProtocol_Mansion_Landscape'
    folder='/Game/Assets/Meshy/Inbox/Adventurer'
    mesh=LIB.load_asset(folder+'/SK_Meshy_Adventurer')
    assert isinstance(mesh,unreal.SkeletalMesh)
    clips=[LIB.load_asset(p) for p in LIB.list_assets(folder,recursive=True) if 'Anim' in str(LIB.find_asset_data(p).asset_class_path.asset_name)]
    clips=[a for a in clips if isinstance(a,unreal.AnimSequence)]
    walk,=[a for a in clips if 'Walk' in a.get_name()]
    idle,=[a for a in clips if 'Idle' in a.get_name()]
    assert walk.get_editor_property('skeleton')==mesh.get_editor_property('skeleton')==idle.get_editor_property('skeleton')
    cls=unreal.load_class(None,'/Script/Faultline.EchoAmbientAdventurer')
    assert cls
    candidates=[V(x,y,76) for y in range(350,851,100) for x in range(1830,2201,100)]
    clear=[]
    for p in candidates:
        # Wide creature: conservative 100-cm radial clearance along the floor and body.
        blocked=unreal.SystemLibrary.capsule_trace_single_by_profile(world,p+V(0,0,30),p+V(0,0,31),98,105,'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
        if blocked: continue
        ground=unreal.SystemLibrary.line_trace_single_by_profile(world,p+V(0,0,30),p-V(0,0,90),'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
        if not ground or abs(ground.to_tuple()[5].z)>5: continue
        clear.append(p)
    assert len(clear)>=3,('Not enough wide floor locations',clear)
    home=min(clear,key=lambda p: (p.x-2000)**2+(p.y-600)**2)
    route=[p for p in clear if math.hypot(p.x-home.x,p.y-home.y)<300 and not unreal.SystemLibrary.capsule_trace_single_by_profile(world,home+V(0,0,30),p+V(0,0,30),98,105,'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)]
    assert len(route)>=3,route
    existing=[a for a in ACTORS.get_all_level_actors() if a.actor_has_tag('MeshyAmbientAdventurer')]
    assert len(existing)<=1
    actor=existing[0] if existing else ACTORS.spawn_actor_from_class(cls,home,unreal.Rotator())
    actor.set_actor_label('Library adventurer - Meshy')
    actor.set_folder_path('Mansion/Library')
    actor.tags=['MeshyAmbientAdventurer','MeshyUserAsset']
    actor.set_actor_location(home,False,True)
    component=actor.get_component_by_class(unreal.SkeletalMeshComponent)
    component.set_skeletal_mesh_asset(mesh)
    material=LIB.load_asset(folder+'/MI_Meshy_Adventurer')
    assert isinstance(material,unreal.MaterialInstanceConstant)
    for slot in range(max(1,component.get_num_materials())): component.set_material(slot,material)
    assert component.get_material(0)==material
    actor.set_editor_property('idle_animation',idle)
    actor.set_editor_property('walk_animation',walk)
    actor.set_editor_property('wander_points',[p-V(0,0,75) for p in route])
    component.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    component.set_animation(idle)
    LEVEL.save_current_level()
    record=dict(mesh=mesh.get_path_name(),material=component.get_material(0).get_path_name(),slots=component.get_num_materials(),idle=idle.get_path_name(),walk=walk.get_path_name(),location=[home.x,home.y,home.z],wander_points=[[p.x,p.y,p.z-75] for p in route],actor=actor.get_actor_label())
    (ROOT/'AI/test_runs/meshy_adventurer_placement.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
    unreal.log('[MeshyAdventurer] Saved the ambient character and safe local walk destinations.')

try: install()
except Exception: unreal.log_error(traceback.format_exc())
finally: unreal.SystemLibrary.quit_editor()
