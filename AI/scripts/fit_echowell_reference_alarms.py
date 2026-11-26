"""Mount the unmodified Poly Haven fire-alarm housing and lever beside the fire stairs."""
import itertools
import json
import math
from pathlib import Path

import unreal

root=Path(unreal.Paths.project_dir())
reference=root/'AI/references'
assert (reference/'stairwell/compare_01.png').is_file()
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world=editor.get_editor_world()
assert world.get_name()=='L_EchoProtocol_Operations'
V=unreal.Vector
lib=unreal.EditorAssetLibrary
meshes=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
source_path=root/'SourceArt/PolyHaven/RoomStudy/fire_alarm/fire_alarm_1k.gltf'
url='https://polyhaven.com/a/fire_alarm'
folder='/Game/Assets/PolyHaven/Props/fire_alarm'
if not lib.does_directory_exist(folder) or not lib.list_assets(folder,recursive=True):
    task=unreal.AssetImportTask()
    task.filename=str(source_path)
    task.destination_path=folder
    task.automated=True
    task.save=True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
source=json.loads(source_path.read_text(encoding='utf-8'))
provider=dict(name='Fire Alarm',author='Slinc',license='CC0-1.0',url=url)
parts=[]
for node in source['nodes']:
    assert not any(key in node for key in ('matrix','scale','rotation','children'))
    vertices=[source['accessors'][p['attributes']['POSITION']] for p in source['meshes'][node['mesh']]['primitives']]
    mn=[min(a['min'][i] for a in vertices)*100 for i in range(3)]
    mx=[max(a['max'][i] for a in vertices)*100 for i in range(3)]
    tr=[value*100 for value in node.get('translation',[0,0,0])]
    asset=lib.load_asset(f"{folder}/fire_alarm_1k/StaticMeshes/{node['name']}")
    assert isinstance(asset,unreal.StaticMesh)
    b=asset.get_bounding_box()
    parts.append(dict(key=node['name'],asset=asset,mn=mn,mx=mx,tr=tr,
                      native=[b.min.x,b.min.y,b.min.z,b.max.x,b.max.y,b.max.z]))
assert len(parts)==2
main=next(p for p in parts if p['key']=='fire_alarm')
lever=next(p for p in parts if p is not main)


def bounds(part,order,signs,baked):
    values=[]
    for i,sign in zip(order,signs):
        amount=part['tr'][i] if baked else 0
        values.append(sorted(((part['mn'][i]+amount)*sign,(part['mx'][i]+amount)*sign)))
    return [a[0] for a in values]+[a[1] for a in values]


def distance(opt):
    return sum(abs(x-y) for p in parts for x,y in zip(bounds(p,*opt),p['native']))


options=[(axes,sign,baked) for axes in ((0,2,1),(2,0,1))
         for sign in itertools.product((-1,1),(-1,1),(1,)) for baked in (False,True)]
axes,signs,baked=min(options,key=distance)
assert distance((axes,signs,baked))<.6,'Vendor station calibration failed'
front_axis=axes.index(2)
front_sign=signs[front_axis]
assert front_axis in (0,1)
for p in parts:
    p['source']=bounds(p,axes,signs,True)
    p['offset']=V(*(target-actual for target,actual in zip(p['source'][:3],p['native'][:3])))
back_depth=main['source'][front_axis if front_sign==1 else front_axis+3]
size=[round(main['source'][i+3]-main['source'][i],2) for i in range(3)]
assert 9<=max(size[:2])<=11 and 13<=size[2]<=16
age=0.0


def orient(direction):
    if front_axis==1:
        return 0 if direction==front_sign else 180
    return 90 if direction==front_sign else -90


def trace_support(x,y,z,face):
    return unreal.SystemLibrary.line_trace_single_by_profile(world,V(x,y+face*36,z),V(x,y-face*18,z),
        'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)


def mount(dt):
    global age
    age+=dt
    if age<4:return
    unreal.unregister_slate_post_tick_callback(handle)
    try:
        installed={a.get_actor_label() for a in scene.get_all_level_actors()}
        fitted=[]
        for floor,floor_z in (('B1',-400),('Ground',0),('L2',400),('L3',800)):
            for side,x,y,face,room in (('A',323,880,1,'West exit lobby'),('B',3290,2400,-1,'East exit lobby')):
                label=f'Fire pull station {floor} {side}'
                if label in installed:
                    continue
                z=floor_z+116
                hits=[trace_support(x+dx,y,z+dz,face) for dx,dz in ((0,0),(-4,-6),(4,-6),(-4,6),(4,6))]
                if not all(hits):
                    continue
                surface=[h.to_tuple()[5] for h in hits]
                if max(p.y for p in surface)-min(p.y for p in surface)>.45:
                    continue
                mount_y=surface[0].y
                # Keep the whole plate on this plane and away from the door jamb.
                if min(abs(x-200),abs(x-3060))<105:
                    continue
                aim=unreal.Rotator(yaw=orient(face))
                anchor=V(x,mount_y+face*(.15-back_depth*front_sign),z)
                record=dict(room=f'{floor}/{room}',label=label,key='fire_alarm',
                            provider=provider,position_cm=[x,mount_y,z],size_cm=size,
                            asset=main['asset'].get_path_name(),wall_normal=[0,face,0])
                fitted.append((record,aim,anchor))
        assert len(fitted)>=4, f'Only {len(fitted)} stair mountings passed the backing check'
        for p in parts:
            asset=p['asset']
            lib.set_metadata_tag(asset,'AI_Source',url)
            lib.set_metadata_tag(asset,'AI_License','CC0-1.0')
            if p is main and meshes.get_simple_collision_count(asset)==0:
                asset.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
                    unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            assert lib.save_loaded_asset(asset)
        for record,rotation,anchor in fitted:
            theta=math.radians(rotation.yaw)
            for p in (main,lever):
                x,y,z=p['offset'].x,p['offset'].y,p['offset'].z
                offset=V(x*math.cos(theta)-y*math.sin(theta),x*math.sin(theta)+y*math.cos(theta),z)
                actor=scene.spawn_actor_from_class(unreal.StaticMeshActor,anchor+offset,rotation)
                actor.set_actor_label(record['label']+(' · lever' if p is lever else ''))
                actor.set_folder_path('Echowell Operations/'+record['room'])
                c=actor.get_component_by_class(unreal.StaticMeshComponent)
                assert c.set_static_mesh(p['asset'])
                c.set_collision_profile_name('BlockAll' if p is main else 'NoCollision')
        layout_file=root/'AI/echowell_build.json'
        layout=json.loads(layout_file.read_text(encoding='utf-8'))
        layout['placements'].extend(record for record,_,_ in fitted)
        assert level.save_current_level()
        layout_file.write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
        (reference/'alarm_fit.json').write_text(json.dumps([r for r in layout['placements'] if r['key']=='fire_alarm'],indent=2)+'\n',encoding='utf-8')
        unreal.log(f'[ReferenceAlarms] Installed {len(fitted)} provider stations at 116 cm using four-point wall support')
    finally:
        unreal.SystemLibrary.quit_editor()


handle=unreal.register_slate_post_tick_callback(mount)
