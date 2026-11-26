"""Build a measured Echowell operations level from the reviewed floor plan."""
import json
import math
import runpy
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir())
MAP='/Game/Maps/L_EchoProtocol_Operations'
ORIGINAL='/Game/Maps/L_EchoProtocol_Facility'
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assets=unreal.EditorAssetLibrary
mesh_editor=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
asset_tools=unreal.AssetToolsHelpers.get_asset_tools()
KIT='/Game/EchoProtocol/Architecture/Operations'
meshes={}
V=unreal.Vector
data=json.loads((ROOT/'docs/floorplans/echowell_plan.json').read_text(encoding='utf-8'))
plans=data['plans']
assert assets.does_asset_exist(ORIGINAL)
world=EDITOR.get_editor_world()
assert world.get_name()=='L_EchoProtocol_Operations'

source=(ROOT/'AI/scripts/build_echo_facility.py').read_text(encoding='utf-8-sig')
recipe=source[source.index('def module(size):'):source.index('def box(')]
recipe=recipe.replace('SM_BO_Echo_', 'SM_Echowell_Assembly_').replace('blockout, echo_protocol','architecture, echowell_operations').replace('Exact-size facility graybox module','Measured structural wall, deck or column for Echowell Operations')
exec(compile(recipe,'Echowell structural recipe','exec'))

materials={
    'concrete':'/Game/Assets/PolyHaven/Commercial/concrete_floor/MI_concrete_floor',
    'raw':'/Game/Assets/PolyHaven/Commercial/concrete_wall_008/MI_concrete_wall_008',
    'plaster':'/Game/Assets/PolyHaven/Surfaces/EchoFacility/MI_GreyPlaster',
    'steel':'/Game/Assets/PolyHaven/Surfaces/EchoFacility/MI_EchoSteel',
    'lobby':'/Game/Assets/PolyHaven/Commercial/grey_tiles/MI_grey_tiles',
    'office':'/Game/Assets/AmbientCG/Commercial/Carpet004/MI_Carpet004',
}
materials={kind:assets.load_asset(path) for kind,path in materials.items()}
assert all(materials.values())

base='/Game/Assets/PolyHaven/Props'
old_assets={'desk':('metal_office_desk','metal_office_desk'),
            'laptop':('classic_laptop','classic_laptop'),
            'generator':('portable_generator','portable_generator'),
            'hvac':('exterior_aircon_unit','exterior_aircon_unit'),
            'fluorescent':('mounted_fluorescent_lights','mounted_fluorescent_lights_a')}
new_dir=ROOT/'SourceArt/PolyHaven/Models'
source_file=new_dir/'echowell_sources.json'
provider={row['key']:row for row in json.loads(source_file.read_text(encoding='utf-8')) if 'filename' in row}
for key,(pid,name) in old_assets.items():
    provider[key]={'name':pid.replace('_',' ').title(),'license':'CC0-1.0','url':f'https://polyhaven.com/a/{pid}',
                   'author':{'desk':'Ulan Cabanilla','laptop':'Arrangemonk','generator':'James Ray Cock',
                             'hvac':'Monsta3D','fluorescent':'Ulan Cabanilla'}[key]}


def get_mesh(key):
    if key in old_assets:
        folder,name=old_assets[key]
        path=f'{base}/{folder}/{folder}_1k/StaticMeshes/{name}'
        return assets.load_asset(path) if assets.does_asset_exist(path) else None
    info=provider.get(key)
    if not info: return None
    path=f'{base}/{key}'
    file=new_dir/info['filename']
    if not file.is_file(): return None
    if not assets.does_directory_exist(path) or not assets.list_assets(path,recursive=True):
        task=unreal.AssetImportTask()
        task.filename=str(file)
        task.destination_path=path
        task.automated=True
        task.save=True
        asset_tools.import_asset_tasks([task])
    candidates=[]
    for entry in assets.list_assets(path,recursive=True):
        loaded=assets.load_asset(entry)
        if not isinstance(loaded,unreal.StaticMesh): continue
        assets.set_metadata_tag(loaded,'AI_Source',info['url'])
        assets.set_metadata_tag(loaded,'AI_License',info['license'])
        assets.set_metadata_tag(loaded,'AI_Desc',f"{info['name']} · {info['author']}")
        assets.save_loaded_asset(loaded)
        candidates.append(loaded)
    exact=next((mesh for mesh in candidates if mesh.get_name().lower()==key), None)
    if exact: return exact
    if len(candidates)==1: return candidates[0]
    return None


props={key:get_mesh(key) for key in {f['key'] for p in plans.values() for f in p['fixtures'] if f['key']}|{'fluorescent'}}
statics=[]
placements=[]
missing=[]
tag='EchowellOperationsBuilt'
shift={'Basement':'B1','Ground':'Ground','L2':'L2','L3':'L3','Roof':'Roof'}


def spawn(cls,label,point,folder,rot=0,tags=()):
    actor=scene.spawn_actor_from_class(cls,V(*point),unreal.Rotator(yaw=rot))
    assert actor, label
    actor.set_actor_label(label)
    actor.set_folder_path('Echowell Operations/'+folder)
    actor.tags=[unreal.Name(x) for x in (tag,*tags)]
    return actor


def solid(label,lo,hi,finish,folder):
    size=tuple(int(round(v-u)) for u,v in zip(lo,hi))
    if min(size)<=0: return
    mesh=module(size)
    b=mesh.get_bounding_box()
    p=((lo[0]+hi[0]-b.min.x-b.max.x)/2,(lo[1]+hi[1]-b.min.y-b.max.y)/2,lo[2]-b.min.z)
    a=spawn(unreal.StaticMeshActor,label,p,folder)
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    assert c.set_static_mesh(mesh)
    c.set_material(0,materials[finish])
    c.set_collision_profile_name('BlockAll')
    c.set_editor_property('disallow_nanite',True)
    statics.append(dict(name=label,entry=[list(lo),list(hi)],asset=mesh.get_path_name()))
    return a


def prop_file(key, label, x,y,z,folder, expected=None, angle=0, ceiling=False):
    mesh=props.get(key)
    if not mesh: return None, 'No complete, verified assembly found in the installed provider packages.'
    b=mesh.get_bounding_box()
    size=[round(b.max.x-b.min.x,2),round(b.max.y-b.min.y,2),round(b.max.z-b.min.z,2)]
    if expected and any(abs(a-b)>b*.05 for a,b in zip(size,expected)):
        return None, f'Imported bounds {size} cm exceed the ±5% fit tolerance for {expected} cm.'
    theta=math.radians(angle)
    px,py=(b.min.x+b.max.x)/2,(b.min.y+b.max.y)/2
    p=(x-px*math.cos(theta)+py*math.sin(theta), y-px*math.sin(theta)-py*math.cos(theta), z-(b.max.z if ceiling else b.min.z))
    actor=spawn(unreal.StaticMeshActor,label,p,folder,angle)
    comp=actor.get_component_by_class(unreal.StaticMeshComponent)
    assert comp.set_static_mesh(mesh)
    body=mesh.get_editor_property('body_setup')
    if mesh_editor.get_simple_collision_count(mesh)==0:
        body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assert assets.save_loaded_asset(mesh)
    comp.set_collision_profile_name('BlockAll')
    placements.append(dict(room=folder,label=label,key=key,asset=mesh.get_path_name(),size_cm=size,position_cm=[x,y,z],
                           provider=provider[key]))
    return actor, None


def preserved(a):
    label=a.get_actor_label()
    folder=str(a.get_folder_path())
    if folder.endswith('/District'):
        return not label.startswith(('Protective bollard','Visitor gatehouse','District visitor bench','Visitor trash bin',
                                     'Office workbench '))
    if label.startswith(('Main stair','Emergency stair','External fire escape','Fire escape façade','Fire escape facade',
                         'Fire escape access','Roof fire escape landing','Seam stair landing','Shaft ladder rung',
                         'Shaft landing guard','Roof service ladder','Roof ladder lower','Helipad H and perimeter',
                         'Storm drain invert','Utility tunnel retaining','Utility tunnel crown','Vent duct',
                         'Basement Main stair','Ground Main stair','L2 Main stair','L3 Main stair',
                         'Basement Emergency stair','Ground Emergency stair','L2 Emergency stair','L3 Emergency stair',
                         'Ground External fire escape','L2 External fire escape','L3 External fire escape')):
        return True
    return False


for actor in scene.get_all_level_actors():
    label=actor.get_actor_label()
    if unreal.Name(tag) in actor.tags:
        assert scene.destroy_actor(actor)
        continue
    if isinstance(actor,unreal.StaticMeshActor):
        if not preserved(actor):
            assert scene.destroy_actor(actor)
        elif 'Emergency stair' in label and unreal.Name('EchowellEastStair') not in actor.tags:
            point=actor.get_actor_location()
            point.x+=2800
            actor.set_actor_location(point,False,True)
            actor.tags=[*actor.tags,unreal.Name('EchowellEastStair')]
    elif isinstance(actor,(unreal.PointLight,unreal.SpotLight,unreal.RectLight)):
        if not label.startswith(('Utility tunnel service light','Helipad circuit fixture')):
            assert scene.destroy_actor(actor)
    elif isinstance(actor,unreal.TargetPoint):
        # Old marker packages keep their object identities and tags where gameplay references them.
        if ('Door_' in label or '_Landing' in label) and label not in ('Roof fire escape landing',):
            assert scene.destroy_actor(actor)


def strips(bounds,holes):
    a,b,c,d=bounds
    holes=[(max(a,x0),max(b,y0),min(c,x1),min(d,y1)) for x0,y0,x1,y1 in holes if max(a,x0)<min(c,x1) and max(b,y0)<min(d,y1)]
    xx=sorted({a,c,*[x for h in holes for x in h[::2]]})
    yy=sorted({b,d,*[y for h in holes for y in h[1::2]]})
    for x0,x1 in zip(xx,xx[1:]):
        for y0,y1 in zip(yy,yy[1:]):
            if not any(u<=x0 and v<=y0 and x1<=s and y1<=t for u,v,s,t in holes):
                yield x0,y0,x1,y1


def wall_part(w, start, stop, z0, z1, floor,label,finish):
    if stop<=start: return
    fixed=w['fixed']
    if 'out' in w['rooms']:
        offset={'B1':1,'Ground':2,'L2':3,'L3':4,'Roof':5}[floor]
        near,far=(-offset,20) if fixed==0 else (fixed-20,fixed+offset)
    else:
        near,far=fixed-10,fixed+10
    lo=(start,near,z0) if w['axis']=='H' else (near,start,z0)
    hi=(stop,far,z1) if w['axis']=='H' else (far,stop,z1)
    solid(label,lo,hi,finish,floor)


def wall(w,z,name,top=None):
    finish='raw' if name=='B1' or 'out' in w['rooms'] else 'plaster'
    top=top if top is not None else z+405
    cursor=w['start']
    label=' / '.join(w['rooms'])
    for d in sorted(w.get('doors',[]),key=lambda d:d['x'] if w['axis']=='H' else d['y']):
        mid=d['x'] if w['axis']=='H' else d['y']; half=d['width']//2
        wall_part(w,cursor,mid-half,z-5,top,name,label+' wall',finish)
        wall_part(w,mid-half,mid+half,z+d['height'],top,name,label+' lintel',finish)
        cursor=mid+half
    wall_part(w,cursor,w['end'],z-5,top,name,label+' wall',finish)


def sign(label,text,point,angle,folder,scale=17,color=(214,239,237)):
    a=spawn(unreal.TextRenderActor,label,point,folder,angle)
    comp=a.get_component_by_class(unreal.TextRenderComponent)
    comp.set_text(text)
    comp.set_world_size(float(scale))
    comp.set_text_render_color(unreal.Color(*color,255))
    return a


def lighting(label,x,y,z,floor,ceiling):
    fixture,_=prop_file('fluorescent','Ceiling fixture · '+label,x,y,z+ceiling,floor,ceiling=True)
    if not fixture: return
    name={'B1':'Basement'}.get(floor,floor)
    actor=spawn(unreal.PointLight,'Fixture lamp · '+label,(x,y,z+ceiling-18),floor,tags=(f'Circuit:{name}',))
    light=actor.get_component_by_class(unreal.PointLightComponent)
    light.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
    light.set_editor_property('intensity',950.0 if floor=='B1' else 1450.0)
    light.set_editor_property('attenuation_radius',1050.0)
    light.set_editor_property('use_temperature',True)
    light.set_editor_property('temperature',3500.0 if floor=='B1' else 5000.0 if floor=='L3' else 4300.0)


for floor in ('B1','Ground','L2','L3','Roof'):
    plan=plans[floor];z=plan['z']
    finish={'Ground':'lobby','L2':'office','L3':'concrete','B1':'concrete','Roof':'raw'}[floor]
    for x0,y0,x1,y1 in strips(data['footprint'],plan['holes']):
        solid('Structural deck',(x0,y0,z-25),(x1,y1,z),finish,floor)
    if floor=='Roof': continue
    rooms={r['key']:r for r in plan['rooms']}
    for spec in plan['walls']: wall(spec,z,floor)
    for x,y in data['columns']:
        in_atrium=1900<x<2500 and 350<y<1000
        if floor=='L2' and in_atrium: continue
        # Use one uninterrupted column through the double-height reception void.
        top=z+(805 if floor=='Ground' and in_atrium else 405)
        solid('Grid column',(x-20,y-20,z-5),(x+20,y+20,top),'raw',floor)
    for key,r in rooms.items():
        if key in ('lifts','sw','ne','shaft'): continue
        x0,y0,x1,y1=r['rect']; interval=520 if x1-x0>1100 else 780
        ceiling=375 if r['use']=='plant' else 300
        opening=[(1900,350,2500,1000)] if floor=='Ground' and key=='lobby' else []
        if ceiling==300 and key!='server':
            for a,b,c,d in strips(r['rect'],opening):
                solid('Suspended ceiling · '+r['title'],(a,b,z+300),(c,d,z+306),'plaster',floor)
        y=(y0+y1)//2
        locations=list(range(x0+interval//2,x1,interval)) or [(x0+x1)//2]
        for x in locations:
            if floor=='Ground' and key=='lobby' and 1900<x<2500:
                lighting(r['title'],x,1140,z,floor,ceiling)
            else:
                lighting(r['title'],x,y,z,floor,375 if key=='server' else ceiling)
    for index,d in enumerate(plan['doors'],1):
        a,b=d['a'],d['b']
        if d['kind'] not in ('open','turnstiles','grille'):
            missing.append(dict(floor=floor,room=rooms.get(b,rooms.get(a,{})).get('title','Exterior'),
                                item=d['kind']+' door assembly',item_kind='door',size_cm=[d['width'], d['height']],
                                search=f'commercial {d["kind"]} frame leaf {d["width"]}x{d["height"]} cm Unreal CC0 CC BY',position_cm=[d['x'],d['y'],z]))
        for source,dest in ((a,b),(b,a)):
            rr=rooms.get(source)
            if not rr or source=='lifts': continue
            cx=(rr['rect'][0]+rr['rect'][2])/2;cy=(rr['rect'][1]+rr['rect'][3])/2
            title='EXIT' if dest=='out' or d['kind']=='fire' else rooms[dest]['title']
            x,y=d['x'],d['y']
            if d['axis']=='H':
                sign('Door ID',f'{floor.upper()} {index:02d}   {title.upper()}',(x,y+(12 if cy>y else -12),z+238),90 if cy>y else -90,floor,14)
            else:
                sign('Door ID',f'{floor.upper()} {index:02d}   {title.upper()}',(x+(12 if cx>x else -12),y,z+238),0 if cx>x else 180,floor,14)
    for w in plan['windows']:
        missing.append(dict(floor=floor,room='Envelope' if w['kind']=='exterior window' else w['kind'],item=w['kind'],
                            item_kind='window',size_cm=[w['width'],w['head']-w['sill']],
                            search=f'commercial aluminum mullion {w["kind"]} {w["width"]} cm glazed with sill CC0 CC BY',position_cm=[w['x'],w['y'],z+w['sill']]))
    for key,x,y,angle in (('sw',1058,690,180),('ne',2910,3040,0),('elev',1925,2048,-90)):
        sign('Floor designation',floor.upper(),(x,y,z+255),angle,floor,39)
    sign('Corridor direction','STAIR A   <      LIFTS      >   STAIR B',(2690,1387,z+273),90,floor,17)


# A smoke-separated rooftop enclosure protects each stair beyond the slab opening.
for key,rect,doorx,doory in (('sw',(0,0,1080,880),350,880),('ne',(2890,2400,3900,3200),3060,2400)):
    xa,ya,xb,yb=rect
    for axis,fixed,start,end in (('H',ya,xa,xb),('H',yb,xa,xb),('V',xa,ya,yb),('V',xb,ya,yb)):
        spec=dict(axis=axis,fixed=fixed,start=start,end=end,rooms=(key,'roofwalk'))
        if axis=='H' and fixed==doory:
            spec['doors']=[dict(x=doorx,y=doory,width=100,height=210)]
        wall(spec,1200,'Roof',1490)
    solid('Stair enclosure roof',(xa-10,ya-10,1480),(xb+10,yb+10,1500),'raw','Roof')
for axis,fixed,start,end in (('H',0,0,4800),('H',3200,0,4800),('V',0,0,3200),('V',4800,0,3200)):
    spec=dict(axis=axis,fixed=fixed,start=start,end=end,rooms=('roofdeck','out'))
    if axis=='H' and fixed==3200: spec['doors']=[dict(x=2060,y=3200,width=140,height=106)]
    wall(spec,1200,'Roof',1305)
for key in ('exitwalk','northwalk'):
    r=next(r for r in plans['Site']['rooms'] if r['key']==key)
    xa,ya,xb,yb=r['rect']
    solid(r['title'],(xa,ya,-24),(xb,yb,0),'concrete','Site')
solid('Server raised access floor',(210,1760,798),(1270,3150,818),'concrete','L3')
solid('L2 atrium north safety upstand',(1890,995,400),(2510,1015,510),'steel','L2')
solid('L2 atrium south safety upstand',(1890,335,400),(2510,355,510),'steel','L2')
solid('L2 atrium west safety upstand',(1885,350,400),(1905,1000,510),'steel','L2')
solid('L2 atrium east safety upstand',(2495,350,400),(2515,1000,510),'steel','L2')
sign('Reception identity','ECHOWELL SYSTEMS',(2030,1387,246),-90,'Ground',31)
sign('Protected suite identity','L3  DATA HALL',(1560,1628,1065),-90,'L3',27)
sign('Office identity','L2  RESEARCH OPERATIONS',(1300,1628,665),-90,'L2',23)
sign('Service corridor identity','B1  ELECTRICAL AND PLANT',(1640,1387,-160),90,'B1',19)
sign('Roof egress legend','ROOF  /  HELIPAD',(370,895,1430),90,'Roof',21)


for floor,plan in plans.items():
    names={row['key']:row['title'] for row in plan['rooms']}
    loaded={}
    for f in plan['fixtures']:
        room=names[f['space']]
        asset,why=None,'Suitable licensed model not verified in the available provider assets.'
        if f['key']:
            # Small assets are placed at the measured top of their actual support.
            z=plan['z']+f['lift']+(18 if floor=='L3' and f['space']=='server' else 0)
            if f['key']=='laptop':
                desk=loaded.get(f['space'])
                if not desk:
                    missing.append(dict(floor=floor,room=room,item=f['title'],size_cm=f['size'],search='office laptop CC0',reason='No verified desk support at this plan position.'))
                    continue
                pos,ext=desk.get_actor_bounds(False)
                z=pos.z+ext.z
            asset,why=prop_file(f['key'],f['title'],f['x'],f['y'],z,f'{floor}/{room}',f['size'],f['yaw'])
            if asset and f['key']=='desk': loaded[f['space']]=asset
        if not asset:
            missing.append(dict(floor=floor,room=room,item=f['title'],size_cm=f['size'],search=f'commercial {f["title"]} game ready CC0 CC BY glTF Fab',reason=why))


hook_positions={
    'EN_Lobby':(2430,-565,0),'EN_Loading':(5520,950,0),'EN_StormDrain':(-2300,1500,-400),
    'EX_RoofHelipad':(1350,1500,1200),'EX_FireEscape':(2070,3500,0),'EX_ElevatorPit':(4225,2620,-400),
    'OBJ_SecureRoom':(2950,810,400),'OBJ_ServerDrive':(750,2310,818),'OBJ_ControlTerminal':(1555,2330,800),
    'Vent_TrapRoom_Drop':(750,2390,1091),'Loading roller shutter':(4800,950,0),'Lobby stairwell door':(200,880,0),
}
for a in scene.get_all_level_actors():
    label=a.get_actor_label()
    if label in hook_positions and isinstance(a,unreal.TargetPoint):
        x,y,z=hook_positions[label]; a.set_actor_location(V(x,y,z+95),False,True)
    if isinstance(a,unreal.PlayerStart):
        if 'Lobby' in label: a.set_actor_location(V(2430,-565,105),False,True)
        if 'Loading' in label: a.set_actor_location(V(5520,950,105),False,True)


checked={floor:{'spaces':len(p['rooms']),'plan_max_egress_cm':p.get('max_plan_travel_cm'),'planned_windows':len(p['windows'])}
         for floor,p in plans.items()}
report=dict(map=MAP,geometry=statics,placements=placements,missing=missing,floors=checked)


def save(dt):
    global elapsed
    elapsed+=dt
    if elapsed<10 or unreal.NavigationSystemV1.is_navigation_being_built_or_locked(world):
        if elapsed<65: return
        unreal.log_error('[Echowell] Navigation build stayed locked')
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.quit_editor()
        return
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.SystemLibrary.execute_console_command(world,'BUILDPATHS')
    assert levels.save_current_level()
    (ROOT/'AI/echowell_build.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[Echowell] Saved {len(statics)} structural parts, {len(placements)} placed provider items and {len(missing)} missing items')
    unreal.SystemLibrary.quit_editor()


elapsed=0.0
handle=unreal.register_slate_post_tick_callback(save)
