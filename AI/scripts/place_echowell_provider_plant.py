"""Place the pot, soil and leaves as the three unchanged Poly Haven source meshes."""
import itertools
import json
from pathlib import Path

import unreal

ROOT=Path(unreal.Paths.project_dir())
AI=ROOT/'AI'
LIB=unreal.EditorAssetLibrary
SCENE=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MESHES=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
world=EDITOR.get_editor_world()
assert world.get_name()=='L_EchoProtocol_Operations'
assert (AI/'STYLE_GUIDE.md').is_file()
filename=ROOT/'SourceArt/PolyHaven/ApprovedPass/potted_plant_02/potted_plant_02_1k.gltf'
source=json.loads(filename.read_text(encoding='utf-8'))
base='/Game/Assets/PolyHaven/Props/potted_plant_02/potted_plant_02_1k/StaticMeshes'
V=unreal.Vector
POSITION=V(2890,1250,0)
provider=dict(name='Potted Plant 02',author='Rico Cilliers',license='CC0-1.0',url='https://polyhaven.com/a/potted_plant_02')
parts=[]
for node in source['nodes']:
    assert not any(key in node for key in ('matrix','scale','rotation','children'))
    columns=[source['accessors'][p['attributes']['POSITION']] for p in source['meshes'][node['mesh']]['primitives']]
    lo=[min(c['min'][axis] for c in columns)*100 for axis in range(3)]
    hi=[max(c['max'][axis] for c in columns)*100 for axis in range(3)]
    translation=[n*100 for n in node.get('translation',[0,0,0])]
    mesh=LIB.load_asset(f"{base}/{node['name']}")
    assert isinstance(mesh,unreal.StaticMesh)
    bounds=mesh.get_bounding_box()
    actual_lo=[bounds.min.x,bounds.min.y,bounds.min.z]
    actual_hi=[bounds.max.x,bounds.max.y,bounds.max.z]
    parts.append(dict(mesh=mesh,name=node['name'],lo=lo,hi=hi,tr=translation,
                      actual_lo=actual_lo,actual_hi=actual_hi))


def bounds(part, order, signs, baked):
    vertices=[]
    for i,sign in zip(order,signs):
        translate=part['tr'][i] if baked else 0
        vertices.append(sorted(((part['lo'][i]+translate)*sign,(part['hi'][i]+translate)*sign)))
    return [a for a,b in vertices],[b for a,b in vertices]


def deviation(order,signs,baked):
    return sum(abs(a-b) for part in parts for actual,expected in
               zip((part['actual_lo'],part['actual_hi']),bounds(part,order,signs,baked)) for a,b in zip(actual,expected))


options=[(order,signs,baked) for order in ((0,2,1),(2,0,1))
         for signs in itertools.product((-1,1),(-1,1),(1,)) for baked in (False,True)]
order,signs,baked=min(options,key=lambda x:deviation(*x))
assert deviation(order,signs,baked)<3, 'The three imported components do not match the vendor geometry'
for part in parts:
    final_lo,final_hi=bounds(part,order,signs,True)
    part['delta']=V(*(a-b for a,b in zip(final_lo,part['actual_lo'])))
    part['final_lo'],part['final_hi']=final_lo,final_hi
pot=next(p for p in parts if p['name'].endswith('_pot'))
dirt=next(p for p in parts if p['name'].endswith('_dirt'))
leaves=next(p for p in parts if p['name'].endswith('_leaves'))
assert abs(dirt['final_hi'][2]-pot['final_hi'][2])<2
assert leaves['final_lo'][2]<dirt['final_hi'][2]<leaves['final_hi'][2]
floor_offset=-pot['final_lo'][2]
age=0.0


def place(dt):
    global age
    age+=dt
    if age<4:return
    unreal.unregister_slate_post_tick_callback(handle)
    try:
        assert not any(actor.get_actor_label().startswith('Lobby plant ·') for actor in SCENE.get_all_level_actors())
        hit=unreal.SystemLibrary.line_trace_single_by_profile(world,POSITION+V(0,0,2),POSITION-V(0,0,2),
            'Pawn',False,[],unreal.DrawDebugTrace.NONE,True)
        assert hit,'No support for the sourced pot'
        assert not unreal.SystemLibrary.box_trace_single_by_profile(world,POSITION+V(0,0,46),POSITION+V(0,0,46.2),
            V(42,44,43),unreal.Rotator(),'Pawn',False,[],unreal.DrawDebugTrace.NONE,True),'The source model would intersect a structural part'
        for part in parts:
            mesh=part['mesh']
            LIB.set_metadata_tag(mesh,'AI_Source',provider['url'])
            LIB.set_metadata_tag(mesh,'AI_License',provider['license'])
            if part is pot and MESHES.get_simple_collision_count(mesh)==0:
                mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
                    unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            assert LIB.save_loaded_asset(mesh)
            actor=SCENE.spawn_actor_from_class(unreal.StaticMeshActor,POSITION+part['delta']+V(0,0,floor_offset))
            actor.set_actor_label('Lobby plant · '+part['name'].rsplit('_',1)[-1])
            actor.set_folder_path('Echowell Operations/Ground/Reception and security')
            component=actor.get_component_by_class(unreal.StaticMeshComponent)
            assert component.set_static_mesh(mesh)
            component.set_collision_profile_name('BlockAll' if part is pot else 'NoCollision')
        report=AI/'echowell_build.json'
        layout=json.loads(report.read_text(encoding='utf-8'))
        size=[round(max(p['final_hi'][i] for p in parts)-min(p['final_lo'][i] for p in parts),2) for i in range(3)]
        layout['placements'].append(dict(room='Ground/Reception and security',label='Lobby plant · pot',key='potted_plant_02',
            asset=pot['mesh'].get_path_name(),position_cm=[2890,1250,0],size_cm=size,provider=provider))
        changes=AI/'echowell_approved_changes.json'
        log=[row for row in json.loads(changes.read_text(encoding='utf-8'))
             if not (row.get('key')=='potted_plant_02' and row['action'] in ('skipped','candidate rejected'))]
        log.append(dict(action='replacement',key='potted_plant_02',actor='Lobby plant · source pot, soil and leaves',
            room='Ground/Reception and security',position_cm=[2890,1250,0],size_cm=size,scale=[1,1,1],source=provider['url']))
        assert LEVELS.save_current_level()
        report.write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
        changes.write_text(json.dumps(log,indent=2)+'\n',encoding='utf-8')
        unreal.log(f'[ApprovedPlant] Saved three unchanged source components at native size {size}')
    finally:
        unreal.SystemLibrary.quit_editor()


handle=unreal.register_slate_post_tick_callback(place)
