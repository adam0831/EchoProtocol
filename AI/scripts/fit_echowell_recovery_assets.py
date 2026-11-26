"""Fit measured provider geometry and audit the resulting support and clearances."""
import json
import math
from collections import defaultdict
from pathlib import Path

import unreal

ROOT=Path(unreal.Paths.project_dir())
AI=ROOT/'AI'
V=unreal.Vector
LIB=unreal.EditorAssetLibrary
SCENE=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEVELS=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
STATIC=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
WORLD=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert WORLD.get_name()=='L_EchoProtocol_Operations'
assert any((AI/'backups').glob('echowell-before-asset-recovery-*/L_EchoProtocol_Operations.umap'))
assert 'Public asset recovery sets' in (AI/'STYLE_GUIDE.md').read_text(encoding='utf-8')
MEASURE=json.loads((AI/'asset_recovery_measurements.json').read_text(encoding='utf-8'))
CATALOG={item['key']:item for item in MEASURE if 'meshes' in item}
LAYOUT_FILE=AI/'echowell_build.json'
LAYOUT=json.loads(LAYOUT_FILE.read_text(encoding='utf-8'))
OUTPUT=AI/'asset_recovery_placement.json'
PREVIOUS=json.loads(OUTPUT.read_text(encoding='utf-8')) if OUTPUT.is_file() else {}
LOG=PREVIOUS.get('actions',[])[:]
FITTED=[]
REGISTERED=set()
stock=ROOT/'SourceArt/PolyHaven/AssetRecovery'


def read_native(key, selected=None):
    row=CATALOG[key]
    items=row['meshes']
    if selected:
        items=[m for m in items if m['name'] in selected]
        if len(items)!=len(selected):
            raise ValueError(f'Missing native component in {selected}')
    if not items or any(m['triangles_lod0']<=12 for m in items):
        raise ValueError('A native model has missing geometry or primitive-only geometry')
    bounds=([min(m['minimum'][i] for m in items) for i in range(3)],
            [max(m['maximum'][i] for m in items) for i in range(3)])
    return items,bounds


def load_static_cabinet():
    """Preserve the native closed pose without importing its optional animation tracks."""
    key='modern_wooden_cabinet'
    original=stock/CATALOG[key]['filename']
    static=original.with_name('modern_wooden_cabinet_static_1k.gltf')
    source=json.loads(original.read_text(encoding='utf-8'))
    assert 'skins' not in source and 'animations' in source
    del source['animations']
    static.write_text(json.dumps(source,separators=(',',':')),encoding='utf-8')
    package='/Game/Assets/PolyHaven/Props/modern_wooden_cabinet/ClosedPose'
    if not LIB.does_directory_exist(package) or not LIB.list_assets(package,recursive=True):
        task=unreal.AssetImportTask()
        task.filename=str(static)
        task.destination_path=package
        task.automated=True
        task.save=True
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    variants=[]
    for path in LIB.list_assets(package,recursive=True):
        item=LIB.load_asset(path)
        if not isinstance(item,(unreal.StaticMesh,unreal.MaterialInterface,unreal.Texture)):continue
        LIB.set_metadata_tag(item,'AI_Source',CATALOG[key]['url'])
        LIB.set_metadata_tag(item,'AI_License','CC0-1.0')
        assert LIB.save_loaded_asset(item)
        if isinstance(item,unreal.StaticMesh):
            b=item.get_bounding_box()
            variants.append(dict(path=item.get_path_name(),name=item.get_name(),
                minimum=coords(b.min),maximum=coords(b.max),triangles_lod0=item.get_num_triangles(0)))
    if len(variants)!=3 or not any('body' in m['name'] for m in variants):
        raise ValueError('Closed native cabinet still lacks a complete body and two doors')
    CATALOG[key]['meshes']=variants


def coords(vec):
    return [vec.x,vec.y,vec.z]


def rotate(x,y,yaw):
    a=math.radians(yaw)
    return (x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a))


def trace(a,b,ignore=(),complex_collision=False):
    return unreal.SystemLibrary.line_trace_single_by_profile(WORLD,a,b,'Pawn',complex_collision,
        list(ignore),unreal.DrawDebugTrace.NONE,True)


def point(hit):
    return hit.to_tuple()[5]


def collide(mesh):
    key=mesh.get_path_name()
    if key in REGISTERED:return
    if STATIC.get_simple_collision_count(mesh)==0:
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
            unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assert LIB.save_loaded_asset(mesh)
    REGISTERED.add(key)


def spawn(part,label,room,origin,yaw,blocking=True):
    mesh=LIB.load_asset(part['path'])
    if blocking: collide(mesh)
    actor=SCENE.spawn_actor_from_class(unreal.StaticMeshActor,origin,unreal.Rotator(yaw=yaw))
    assert actor
    actor.set_actor_label(label)
    actor.set_folder_path('Echowell Operations/'+room)
    c=actor.get_component_by_class(unreal.StaticMeshComponent)
    assert c.set_static_mesh(mesh)
    c.set_collision_profile_name('BlockAll' if blocking else 'NoCollision')
    return actor


def record(key, label, room, at, dims, representative, support=None):
    source=CATALOG[key]
    item=dict(label=label,key=key,room=room,position_cm=[round(v,3) for v in coords(at)],
              size_cm=[round(x,2) for x in dims],asset=representative['path'],
              provider={name:source[name] for name in ('name','author','license','url')})
    if support is not None:
        item.update(support)
    FITTED.append(item)


def clear_box(origin, sx,sy,sz, ignore=()):
    shape=V(max(1,sx/2-2),max(1,sy/2-2),max(1,sz/2-2))
    return not unreal.SystemLibrary.box_trace_single_by_profile(WORLD,origin,origin+V(0,0,.3),shape,
        unreal.Rotator(),'Pawn',False,list(ignore),unreal.DrawDebugTrace.NONE,True)


def floor_asset(label,room,key,anchor,yaw=0,selected=None,site=False,limit=None,root_limit=None):
    parts,(lo,hi)=read_native(key,selected)
    ctx=V(*anchor)
    dx,dy=rotate((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,yaw)
    dims=[b-a for a,b in zip(lo,hi)]
    if limit and any(a>b for a,b in zip(dims,limit)):
        raise ValueError(f'{dims} cm exceeds the measured placement allowance')
    fx,fy=(dims[1],dims[0]) if abs(yaw)%180==90 else (dims[0],dims[1])
    width,depth=root_limit or (fx*.72,fy*.72)
    points=[(0,0),(-width/2,0),(width/2,0),(0,-depth/2),(0,depth/2)]
    supports=[trace(ctx+V(x,y,65 if site else 3),ctx+V(x,y,-65 if site else -2))
              for x,y in points]
    if not all(supports):
        raise ValueError('The native footprint has incomplete floor support')
    elevations=[point(h).z for h in supports]
    if max(elevations)-min(elevations)>1.0:
        raise ValueError('The footprint crosses an uneven threshold')
    ctx.z=elevations[0]
    if not clear_box(ctx+V(0,0,dims[2]/2+2),fx,fy,dims[2]):
        raise ValueError('The footprint is occupied')
    origin=ctx-V(dx,dy,lo[2])
    ordering=sorted(parts,key=lambda m:(m['minimum'][2],-m['triangles_lod0']))
    for i, part in enumerate(ordering):
        spawn(part,label if i==0 else label+' · '+part['name'],room,origin,yaw,blocking=i==0)
    record(key,label,room,ctx,dims,ordering[0])


def wall_asset(label,room,key,base,yaw,normal,selected=None,height=None):
    parts,(lo,hi)=read_native(key,selected)
    geometry=[rotate(x,y,yaw) for x in (lo[0],hi[0]) for y in (lo[1],hi[1])]
    mn=[min(p[i] for p in geometry) for i in range(2)]
    mx=[max(p[i] for p in geometry) for i in range(2)]
    normal=V(*normal)
    axis=0 if normal.x else 1
    tangent=V(0,1,0) if axis==0 else V(1,0,0)
    signed=normal.x if axis==0 else normal.y
    dims=[mx[0]-mn[0],mx[1]-mn[1],hi[2]-lo[2]]
    center=V(*base)
    probe_width=dims[1-axis]*.40
    probe_height=dims[2]*.38
    checks=[center+tangent*x+V(0,0,z) for x,z in
            ((0,0),(-probe_width,-probe_height),(probe_width,-probe_height),
             (-probe_width,probe_height),(probe_width,probe_height))]
    hits=[trace(q+normal*36,q-normal*26,complex_collision=True) for q in checks]
    if not all(hits):
        raise ValueError('No continuous wall at the four mounting points')
    backing=point(hits[0])
    if any(abs(coords(point(h))[axis]-coords(backing)[axis])>.65 for h in hits):
        raise ValueError('The wall face steps across the fixture backing')
    if not clear_box(backing+normal*(dims[axis]/2+2),dims[0],dims[1],dims[2]):
        raise ValueError('The fixture footprint intersects another actor')
    origin=backing-V((mn[0]+mx[0])/2,(mn[1]+mx[1])/2,(lo[2]+hi[2])/2)
    back=(mn[axis] if signed>0 else mx[axis])
    origin+=normal*((mn[axis]+mx[axis])/2*signed-back*signed+.12)
    ordering=sorted(parts,key=lambda m:min(
        dot for x in (m['minimum'][0],m['maximum'][0]) for y in (m['minimum'][1],m['maximum'][1])
        for dot in [rotate(x,y,yaw)[axis]*signed]))
    for i,part in enumerate(ordering):
        spawn(part,label if i==0 else label+' · '+part['name'],room,origin,yaw,blocking=i==0)
    record(key,label,room,backing,dims,ordering[0],dict(wall_normal=coords(normal),wall_height_cm=height,
                                                        wall_extent_cm=[probe_width,probe_height]))


def attempt(label,room,fn,*args,**kwargs):
    if any(row['label']==label for row in LAYOUT['placements']+FITTED):
        return
    try:
        fn(label,room,*args,**kwargs)
    except (KeyError, ValueError) as exc:
        LOG.append(dict(actor=label,room=room,status='held',reason=str(exc)))
    else:
        LOG.append(dict(actor=label,room=room,status='placed'))


def riser(label,room,anchor):
    key='modular_industrial_pipes_01'
    parts,(lo,hi)=read_native(key,['modular_industrial_pipes_01_pipe02'])
    at=V(*anchor)
    base=trace(at+V(0,0,5),at-V(0,0,10))
    overhead=trace(at+V(0,0,335),at+V(0,0,415))
    if not base or not overhead:
        raise ValueError('Riser does not have both slab endpoints')
    bottom,top=point(base).z,point(overhead).z
    height=hi[2]-lo[2]
    if not 0<=2*height-(top-bottom)<=22:
        raise ValueError('Two source pipe segments do not fit the slab-to-slab height')
    if not clear_box(V(at.x,at.y,(bottom+top)/2),26,26,top-bottom-18):
        raise ValueError('The vertical pipe reservation is occupied')
    lower=V(at.x,at.y,bottom)
    for i in range(2):
        origin=lower-V((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2])+V(0,0,i*height-.12)
        spawn(parts[0],label if i==0 else label+' · upper flange',room,origin,0)
    record(key,label,room,lower,[hi[0]-lo[0],hi[1]-lo[1],top-bottom],parts[0])
    LOG.append(dict(actor=label,room=room,kind='vertical source assembly',
                    slab_span_cm=top-bottom,native_segment_cm=height,flange_gap_cm=0))


def fence_bays():
    key='modular_chainlink_fence'
    panel1=read_native(key,['modular_chainlink_fence'])[0][0]
    panel2=read_native(key,['modular_chainlink_fence_double'])[0][0]
    post=read_native(key,['modular_chainlink_fence_post'])[0][0]
    old=[a for a in SCENE.get_all_level_actors() if a.get_actor_label().startswith('Perimeter fence bay')]
    new_posts=set()
    ignored=old[:]
    replaced=0
    room='Site/Perimeter'
    for actor in old:
        location=actor.get_actor_location()
        yaw=round(actor.get_actor_rotation().yaw/90)*90
        if abs(location.y+970)>.2 and abs(location.y-3690)>.2:
            continue
        along=V(*rotate(1,0,yaw),0)
        anchors=[location+along*s for s in (-150,50,150)]
        hits=[trace(p+V(0,0,57),p-V(0,0,57),ignored) for p in anchors]
        if not all(hits) or max(point(h).z for h in hits)-min(point(h).z for h in hits)>.8:
            LOG.append(dict(actor=actor.get_actor_label(),room=room,status='held',reason='Native fence bay crosses an uneven support transition'))
            continue
        ground=point(hits[1]).z
        for sequence,p in enumerate(anchors):
            xy=(round(p.x,2),round(p.y,2))
            if xy in new_posts:continue
            new_posts.add(xy)
            lo,hi=post['minimum'],post['maximum']
            dx,dy=rotate((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,yaw)
            base=V(p.x,p.y,point(hits[sequence]).z)
            label=f'Provider fence post {xy[0]:g} / {xy[1]:g}'
            ignored.append(spawn(post,label,room,base-V(dx,dy,lo[2]),yaw))
            record(key,label,room,base,[b-a for a,b in zip(lo,hi)],post)
        for part,span,offset in ((panel2,200,-50),(panel1,100,100)):
            p=location+along*offset
            lo,hi=part['minimum'],part['maximum']
            size=hi[0]-lo[0]
            if not 0<span-size<14:
                raise RuntimeError('The native fence frame does not meet the posts')
            dx,dy=rotate((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,yaw)
            label=f'Provider fence {location.x:g} / {location.y:g} · {span} cm'
            ignored.append(spawn(part,label,room,V(p.x-dx,p.y-dy,ground),yaw))
        replaced+=1
        LOG.append(dict(actor=actor.get_actor_label(),room=room,status='replaced by source modules',
                        location=coords(location),panel_spans_cm=[200,100],gap_at_post_cm=0))
        assert SCENE.destroy_actor(actor)
    return replaced


age=0.0


def fit(dt):
    global age
    age+=dt
    if age<5:return
    unreal.unregister_slate_post_tick_callback(handle)
    try:
        if PREVIOUS:
            load_static_cabinet()
            attempt('Reception credenza','Ground/Reception and security',floor_asset,'modern_wooden_cabinet',
                    (1867,1130,0),-90,limit=(245,60,70))
            attempt('Staff coffee service','L2/Break room / kitchenette',floor_asset,'CoffeeCart_01',
                    (3410,988,400),90,['CoffeeCart_01_cart','CoffeeCart_01_props'],limit=(225,115,179))
            attempt('Public approach tree 1','Site/Public plaza and pedestrian approach',floor_asset,'tree_small_02',
                    (1250,-2490,0),0,site=True,limit=(305,450,470),root_limit=(28,24))
            attempt('Public approach tree 2','Site/Public plaza and pedestrian approach',floor_asset,'tree_small_02',
                    (4650,-2570,0),0,site=True,limit=(305,450,470),root_limit=(28,24))
            finish(PREVIOUS.get('replaced_fence_bays',0))
            return
        try:
            load_static_cabinet()
        except (ValueError, KeyError) as error:
            LOG.append(dict(actor='Native closed cabinet',room='Lobby / office',status='held',reason=str(error)))
        else:
            attempt('Reception credenza','Ground/Reception and security',floor_asset,'modern_wooden_cabinet',(2090,1363,0),180,limit=(245,60,70))
            attempt('Open office storage','L2/Open office',floor_asset,'modern_wooden_cabinet',(70,2840,400),-90,limit=(245,60,70))
        attempt('Lobby entrance CCTV','Ground/Reception and security',wall_asset,'security_camera_02',(2890,1390,253),180,(0,-1,0),height=253)
        attempt('Open office wall receptacle','L2/Open office',wall_asset,'modular_electric_cables',(20,2700,435),-90,(1,0,0),
                ['cable_plug_4x'],height=35)
        attempt('Server hall high return','L3/Server hall · hot/cold aisles',wall_asset,'modular_airduct_rectangular_01',(820,3190,1110),180,(0,-1,0),
                ['modular_airduct_rectangular_01_vent_01'],height=310)
        for floor,z in (('B1',-400),('Ground',0),('L2',400),('L3',800)):
            attempt(f'{floor} egress corridor control','%s/West exit lobby'%floor,wall_asset,'modular_electric_cables',(378,890,z+115),
                    0,(0,1,0),['cable_lightswitch'],height=115)
        attempt('Meeting presentation screen','L2/Glazed meeting room',floor_asset,'projector_screen',(1520,2810,400),0,limit=(115,105,185))
        for i,(x,y) in enumerate(((1370,2355),(1530,2355),(1380,2205),(1530,2205)),1):
            attempt(f'Meeting presentation seat {i}','L2/Glazed meeting room',floor_asset,'dining_chair_02',(x,y,400),0,limit=(48,62,105))
        attempt('Staff coffee service','L2/Break room / kitchenette',floor_asset,'CoffeeCart_01',(3945,1015,400),-90,
                ['CoffeeCart_01_cart','CoffeeCart_01_props'],limit=(225,115,179))
        attempt('Ground restroom switch','Ground/Stacked restrooms',wall_asset,'modular_electric_cables',(2010,2380,115),0,(0,1,0),
                ['cable_lightswitch'],height=115)
        attempt('Lift lobby power receptacle','Ground/Passenger / freight lobby',wall_asset,'modular_electric_cables',(2620,2000,35),90,(-1,0,0),
                ['cable_plug_4x'],height=35)
        attempt('NOC power enclosure','L3/Network operations control',floor_asset,'utility_box_01',(1710,2504,800),90,limit=(55,49,120))
        attempt('Plant vertical supply','B1/Mechanical plant',riser,(105,2700,-400))
        attempt('Plant vertical return','B1/Mechanical plant',riser,(105,2750,-400))
        attempt('Plant service technician stool','B1/Mechanical plant',floor_asset,'metal_stool_02',(370,2870,-400),0,limit=(52,55,54))
        attempt('Tunnel electrical service box','B1/Utility tunnel',wall_asset,'modular_electric_cables',(-1400,1385,-259),0,(0,1,0),
                ['cable_box_4way'],height=141)
        attempt('Loading tote','Ground/Loading dock',floor_asset,'plastic_container',(4660,420,0),0,limit=(98,72,50))
        attempt('Loading carton A','Ground/Loading dock',floor_asset,'cardboard_box_01',(4520,370,0),0,limit=(45,60,41))
        attempt('Loading carton B','Ground/Loading dock',floor_asset,'cardboard_box_01',(4592,372,0),0,limit=(45,60,41))
        attempt('Roof equipment electrical enclosure','Roof/Mechanical plant zone',floor_asset,'utility_box_01',(4430,980,1200),0,limit=(55,50,120))
        for i,(x,y) in enumerate(((1100,-1350),(4070,-1330),(445,-2100),(5070,-2100),(5610,3300)),1):
            attempt(f'Public approach tree {i}','Site/Public plaza and pedestrian approach',floor_asset,'tree_small_02',(x,y,0),
                    0,site=True,limit=(305,450,470),root_limit=(28,24))
        for i,(x,y) in enumerate(((1120,-850),(1190,-850),(3770,-850),(3835,-850)),1):
            attempt(f'Entry planting {i}','Site/Public plaza and pedestrian approach',floor_asset,'shrub_04',(x,y,0),
                    0,site=True,limit=(80,28,38),root_limit=(22,12))
        replaced=fence_bays()
        finish(replaced)
    finally:
        unreal.SystemLibrary.quit_editor()


def finish(replaced):
    LAYOUT['placements'].extend(FITTED)
    assert LEVELS.save_current_level()
    LAYOUT_FILE.write_text(json.dumps(LAYOUT,indent=2)+'\n',encoding='utf-8')
    installed=PREVIOUS.get('installed',[])+FITTED
    OUTPUT.write_text(json.dumps(dict(installed=installed,actions=LOG,replaced_fence_bays=replaced),indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[AssetRecovery] Saved {len(installed)} fitted provider groups and replaced {replaced} fence bays')


handle=unreal.register_slate_post_tick_callback(fit)
