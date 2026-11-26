"""Fresh PIE tests of the real walking character and scoped gallery joints."""
import json
import itertools
import math
from pathlib import Path
import re
import traceback
import unreal

ROOT = Path(unreal.Paths.project_dir())
CMD = unreal.SystemLibrary.get_command_line()
STAGE = re.search(r'-GalleryStage=(\w+)',CMD)[1]
RUN = re.search(r'-GalleryRun=(\d+)',CMD)[1]
OUT = ROOT/'AI/test_runs'
ED = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector
result = dict(stage=STAGE,run=int(RUN),probes=0,gaps=[],reached=[])
FURNITURESTAGES=("furniture","details","comparison")
FINISHSTAGES=("ceilingfinish","wallfinish","lighting","lightcheck")+FURNITURESTAGES
structural_ignore=[]
FRAMESTAGES=("frames",)+FINISHSTAGES
STUDY_WINDOWS=('studywindowsouth','studywindowwest')
STUDY_SURFACES=('studyfinishwall','studyfinishfloor','studyfinishceiling')
STUDY_ITEMS=('studyfurniture','studydetails','studylight','studylightcheck','studymatch')
STUDY_DETAIL_STAGES=('studyedgefloor','studyedgewalls','studyedgetop','studydoor','studywalk')+STUDY_WINDOWS+STUDY_SURFACES+STUDY_ITEMS
STUDY_STAGES=('studyfloor','studynorth','studyeast','studysouth','studywest','studyceiling')+STUDY_DETAIL_STAGES
STUDY_FRAMED_STAGES=('studydoor','studywalk')+STUDY_WINDOWS+STUDY_SURFACES+STUDY_ITEMS
state = {}
validated_frame_assets=set()
verified_study_surfaces=[]

def trace(world,a,b,ignore=()):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(*a),V(*b),'Pawn',True,list(ignore)+structural_ignore,unreal.DrawDebugTrace.NONE,True)
    result['probes'] += 1
    return hit.to_tuple() if hit else None

def require(hit,message,actor=None):
    if not hit or (actor is not None and hit[9] != actor):
        result['gaps'].append(message)

def find(world,*names):
    actors = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
              if a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() in names]
    assert len(actors)==1,(names,len(actors))
    actor, = actors
    s = actor.get_actor_scale3d()
    r = actor.get_actor_rotation()
    assert (s.x,s.y,s.z)==(1.,1.,1.) and (r.pitch,r.yaw,r.roll)==(0.,0.,0.)
    c = actor.static_mesh_component
    assert str(c.get_collision_profile_name())=='BlockAll'
    for i in range(c.get_num_materials()):
        assert '/Game/Assets/PolyHaven/' in c.get_material(i).get_path_name()
    return actor

def inspect(world,player):
    if STAGE in FURNITURESTAGES:
        structural_ignore.extend(a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor) if a.actor_has_tag('GalleryFurniture'))
        furniture_checks(world,player)
    plan = json.loads((ROOT/'docs/floorplans/mansion_design.json').read_text())
    if STAGE in STUDY_STAGES:
        if STAGE in STUDY_ITEMS:verify_study_items(world,player)
        verify_study_floor(world,player,plan)
        if STAGE!='studyfloor':verify_study_walls(world,player)
        if STAGE in STUDY_DETAIL_STAGES:verify_study_details(world,player)
        if STAGE in STUDY_WINDOWS+STUDY_SURFACES+STUDY_ITEMS:verify_study_windows(world,player)
        if STAGE in STUDY_SURFACES+STUDY_ITEMS:
            for material,slots in verified_study_surfaces:
                for name,index in slots:
                    component=find(world,name).static_mesh_component
                    indices=range(component.get_num_materials()) if index is None else (index,)
                    assert any(component.get_material(i).get_path_name()==material for i in indices),(name,index)
            result['verified_surface_slots']=sum(len(slots) for _,slots in verified_study_surfaces)
        return
    assert next(r for r in plan['rooms']['G']['rooms'] if r[0]=='PUBLIC')[2:6]==[0,10,24,3]
    if STAGE=='study':
        refs = ROOT/'AI/references/mansion-guest-gallery'
        sources = json.loads((refs/'sources.json').read_text())
        assert len(sources)>=5 and len({s['page'] for s in sources})>=5
        assert all((refs/s['file']).stat().st_size>10000 for s in sources)
        assert (refs/'notes.md').stat().st_size>1500
        result['reference_photos']=len(sources)
        return
    slab = find(world,'SM_Mansion_GuestGallerySlab')
    cap = find(world,'SM_Mansion_GuestGalleryCeiling') if STAGE in ('ceiling','joins')+FRAMESTAGES else None
    if STAGE in ('walkthrough','ceiling','joins')+FRAMESTAGES:
        manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))
        for name in ('SM_Mansion_GuestGallerySlab','SM_Mansion_GuestGalleryWalls',
                     'SM_Mansion_FrontHallSlab','SM_Mansion_FrontHallNorth'):
            row=next(r for r in manifest['assets'] if r['id']==name)
            assert row['size_cm'] and row['source'] and row['license'],name
            assert all(v>0 for v in row['size_cm']),row
        result['manifest_checked']=True
    wall = find(world,'SM_Mansion_GuestGalleryWalls') if STAGE!='floor' else None
    frames=[a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            if a.actor_has_tag('MansionGuestGallery_frames')] if STAGE in FRAMESTAGES else []
    # Grid and all installed wall bearings. Include exact joining slab edge.
    for x in range(25,2390,25):
        for y in range(1025,1290,25):
            h = trace(world,(x,y,8),(x,y,-32),[player]+([wall] if wall else []))
            require(h,f'floor {x},{y}',slab)
            if h:
                assert abs(h[5].z)<.3,(x,y,h[5])
    for x in (930,965,1000,1035,1070):
        for y in (995,1005,1010,1015,1025):
            h = trace(world,(x,y,8),(x,y,-32),[player])
            require(h,f'front hall connection {x},{y}')
            if h:
                assert abs(h[5].z)<.3
    if wall:
        hall_north = find(world,'SM_Mansion_FrontHallNorth')
        hall_slab = find(world,'SM_Mansion_FrontHallSlab')
        specstage = 'west' if STAGE in ('walkthrough','ceiling','joins')+FRAMESTAGES else STAGE
        spec = json.loads((ROOT/f'SourceArt/MansionGuestGallery/{specstage}.json').read_text())
        before = result['probes']
        for side in ('N','E','S','W'):
            sidekey = dict(N='north',E='east',S='south',W='west')[side]
            if sidekey not in spec['active']:
                continue
            axis = dict(N=1300,S=1000,E=2400,W=0)[side]
            for tangent in (range(15,2390,25) if side in ('N','S') else range(1020,1290,25)):
                shared = side=='S' and 610<=tangent<=1590
                openings = [o for o in spec['openings'] if o['side']==side]
                if shared:
                    openings += [dict(low=907.5,high=1092.5,top=220)]
                for z in ([-4,1]+list(range(25,379,25))):
                    is_open = any(o['low']<tangent<o['high'] and z<o['top'] for o in openings)
                    if side in ('N','S'):
                        inside = axis+(-25 if side=='N' else 25)
                        outside = axis+(25 if side=='N' else -25)
                        a,b = (tangent,inside,z),(tangent,outside,z)
                    else:
                        inside = axis+(-25 if side=='E' else 25)
                        outside = axis+(25 if side=='E' else -50)
                        a,b = (inside,tangent,z),(outside,tangent,z)
                    # Buried joint must ignore slab so its collision cannot mask a gap.
                    h = trace(world,a,b,[player,slab,*frames]+([cap] if cap else []))
                    label = f'{side} wall at {a}, actors {wall.get_name()}'
                    if not is_open:
                        require(h,label)
                    elif z>0 and h:
                        raise AssertionError(('blocked planned opening',label,h[9]))
                # Bearing is checked separately from the horizontal wall test.
                if side in ('N','S'):
                    a,b = (tangent,axis,5),(tangent,axis,-28)
                else:
                    a,b = (axis,tangent,5),(axis,tangent,-28)
                bearing = trace(world,a,b,[player,wall,hall_north,*frames])
                require(bearing,f'wall bearing {a}')
                if bearing:
                    assert bearing[9] in (slab,hall_slab) and abs(bearing[5].z)<.3,('floating wall base',a,bearing[9],bearing[5])
        result['wall_and_bearing_probes']=result['probes']-before
        if STAGE in ('west','walkthrough','ceiling','joins')+FRAMESTAGES:
            # Diagonal corner rays cannot be masked by the supporting floor.
            for x,y in ((10,1010),(2390,1010),(10,1290),(2390,1290)):
                dx,dy = (-1 if x==10 else 1),(-1 if y==1010 else 1)
                for z in range(1,379,25):
                    require(trace(world,(x-dx*8,y-dy*8,z),(x+dx*25,y+dy*25,z),[player,slab]+([cap] if cap else [])),
                            f'corner {x},{y},{z}')
            result['corner_probes']=64
    if cap:
        ceiling_checks(world,player,cap,wall,hall_north)
    if STAGE in FRAMESTAGES:
        frame_checks(world,player,frames,wall,hall_north)
    if STAGE in FINISHSTAGES:
        assert cap.static_mesh_component.get_material(1).get_name()=='MI_GalleryCeiling'
        if STAGE!='ceilingfinish':
            assert wall.static_mesh_component.get_material(0).get_name()=='MI_GalleryWalls'
            assert hall_north.static_mesh_component.get_material(0).get_name()=='MI_GalleryWalls'
        if STAGE in ('lighting','lightcheck')+FURNITURESTAGES:
            fixtures=[a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor) if a.actor_has_tag('GalleryFinishLight')]
            lights=[a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.RectLight) if a.actor_has_tag('GalleryFinishLight')]
            assert len(fixtures)==len(lights)==8
            for a in fixtures:
                origin,extent=a.get_actor_bounds(False)
                assert abs(origin.z+extent.z-355)<.1,('fixture not touching ceiling',a.get_name(),origin,extent)
                s=a.get_actor_scale3d()
                assert (s.x,s.y,s.z)==(1.,1.,1.)
                require(trace(world,(origin.x,origin.y,354.8),(origin.x,origin.y,355.5),[player,*fixtures,wall,hall_north]),'fixture ceiling contact '+a.get_name(),cap)
            for l in lights:
                c=l.get_component_by_class(unreal.RectLightComponent)
                assert c.get_editor_property('cast_shadows') and c.get_editor_property('intensity')==4000
            pp,=[a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.PostProcessVolume) if a.actor_has_tag('GalleryFinishLight')]
            settings=pp.get_editor_property('settings')
            assert settings.get_editor_property('auto_exposure_method')==unreal.AutoExposureMethod.AEM_MANUAL
            assert settings.get_editor_property('camera_iso')==800
            result['fixture_count']=8
            result['manual_exposure']=True
    assert not result['gaps'],result['gaps'][:8]

def furniture_checks(world,player):
    spec=json.loads((ROOT/'AI/gallery_furniture_layout.json').read_text())
    assert len(spec['groups'])==(4 if STAGE=='furniture' else 6)
    expected=sum(len(r['ids']) for r in spec['groups'])
    assert len(structural_ignore)==expected,(len(structural_ignore),expected)
    result['furniture_groups']=[]
    minimum=280.
    for row in spec['groups']:
        actors=[a for a in structural_ignore if a.actor_has_tag('GalleryGroup_'+row['group'])]
        assert len(actors)==len(row['ids'])
        assert sorted(a.static_mesh_component.static_mesh.get_path_name() for a in actors)==sorted(row['paths'])
        lo,hi=row['minimum_cm'],row['maximum_cm']
        assert lo[0]>10 and hi[0]<2390 and lo[1]>=1012-.1 and hi[1]<=1288+.1,row
        assert hi[1]<1080 or lo[1]>1220,('furniture enters walking lane',row)
        if row['support']=='floor':
            assert abs(lo[2])<.15,('floating furniture',row)
            for x in (lo[0]+1,(lo[0]+hi[0])/2,hi[0]-1):
                for y in (lo[1]+1,(lo[1]+hi[1])/2,hi[1]-1):
                    h=trace(world,(x,y,2),(x,y,-2),[player])
                    require(h,'furniture floor support '+row['group'])
                    assert h and abs(h[5].z)<.2
            minimum=min(minimum,1290-hi[1] if hi[1]<1080 else lo[1]-1010)
        else:
            a,b=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
            h=trace(world,(a,b,lo[2]+.5),(a,b,lo[2]-1),[player])
            # Structural traces deliberately ignore all props; check the supporting cabinet separately.
            hit=unreal.SystemLibrary.line_trace_single_by_profile(world,V(a,b,lo[2]+.5),V(a,b,lo[2]-1),'Pawn',True,actors+[player],unreal.DrawDebugTrace.NONE,True)
            assert hit and hit.to_tuple()[9].actor_has_tag('GalleryGroup_'+row['support']),('unsupported detail',row)
            assert abs(hit.to_tuple()[5].z-lo[2])<.2
        for actor in actors:
            c=actor.static_mesh_component
            scale=actor.get_actor_scale3d()
            assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
            loc=actor.get_actor_location()
            assert all(abs(x-y)<.01 for x,y in zip((loc.x,loc.y,loc.z),row['origin_cm']))
            assert str(c.get_collision_profile_name())=='BlockAll'
            assert '/Game/Assets/PolyHaven/Props/' in c.static_mesh.get_path_name()
            assert all('/Game/Assets/PolyHaven/' in c.get_material(i).get_path_name() for i in range(c.get_num_materials()))
        result['furniture_groups'].append(dict(group=row['group'],parts=len(actors),reason=row['reason']))
    groups=spec['groups']
    for i,a in enumerate(groups):
        for b in groups[i+1:]:
            if a['support']==b['group'] or b['support']==a['group']:continue
            overlap=[min(a['maximum_cm'][k],b['maximum_cm'][k])-max(a['minimum_cm'][k],b['minimum_cm'][k]) for k in range(3)]
            assert not all(v>.2 for v in overlap),('unintended furniture intersection',a['group'],b['group'],overlap)
    assert minimum>=200,minimum
    result['minimum_clear_passage_cm']=round(minimum,2)
    for x in range(70,2331,50):
        hit=unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(x,1150,93),V(min(x+50,2330),1150,93),42.,90.,'Pawn',False,[player],unreal.DrawDebugTrace.NONE,True)
        result['probes']+=1
        assert not hit,('blocked central walking route',x,hit)
    result['protected_route_capsule_sweep']='PASS'


def ceiling_checks(world,player,cap,wall,hall):
    before=result['probes']
    for x in range(15,2390,25):
        for y in range(1015,1290,25):
            hit=trace(world,(x,y,345),(x,y,390),[player,wall,hall])
            require(hit,f'ceiling grid {x},{y}',cap)
            if hit:
                assert abs(hit[5].z-355)<.3,('ceiling height',hit[5])
    joint_count=0
    for side in ('N','S','E','W'):
        axis=dict(N=1300,S=1000,E=2400,W=0)[side]
        for t in (range(15,2390,25) if side in ('N','S') else range(1020,1290,25)):
            for z in (354,356,375):
                if side in ('N','S'):
                    sign=-1 if side=='N' else 1
                    a,b=(t,axis+sign*25,z),(t,axis-sign*25,z)
                else:
                    sign=-1 if side=='E' else 1
                    a,b=(axis+sign*25,t,z),(axis-sign*45,t,z)
                require(trace(world,a,b,[player,cap]),f'wall-ceiling joint {side} at {a}')
            # Prove ceiling actually continues into the wall rather than ending short.
            x,y=(t,axis+sign*5) if side in ('N','S') else (axis+sign*5,t)
            require(trace(world,(x,y,349),(x,y,385),[player,wall,hall]),f'ceiling bearing {side} {x},{y}',cap)
            joint_count+=1
    # The installed bridge top and gallery slab meet without a slot or step.
    bridge=find(world,'SM_Mansion_UpperBridge','SM_Mansion_FrontHallCeiling')
    # Trace the slab itself where the new upstairs wall and jambs bear on it.
    bearing_actors=[a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                    if a.actor_has_tag('UpperFrame') or (a.actor_has_tag('UpperStructure')
                    and a.static_mesh_component.static_mesh.get_name()=='SM_Mansion_UpperWalls')]
    for x in range(1215,1590,25):
        for y in (995,999,1000,1001,1005):
            hit=trace(world,(x,y,385),(x,y,350),[player,wall,hall,*bearing_actors])
            require(hit,f'bridge top join {x},{y}')
            if hit:
                assert hit[9] in (bridge,cap) and abs(hit[5].z-380)<.3,('bridge join',x,y,hit[9],hit[5])
    result['ceiling_probes']=result['probes']-before
    result['ceiling_joint_locations']=joint_count

def frame_checks(world,player,frames,wall,hall):
    spec=json.loads((ROOT/'SourceArt/MansionGuestGallery/frames.json').read_text())
    assert len(frames)==len(spec['openings'])==8
    result['frame_clearances_cm']={}
    start=result['probes']
    for row in spec['openings']:
        actor,=[a for a in frames if a.actor_has_tag('GalleryFrame_'+row['destination'])]
        c=actor.static_mesh_component
        s=actor.get_actor_scale3d()
        assert (s.x,s.y,s.z)==(1.,1.,1.) and str(c.get_collision_profile_name())=='BlockAll'
        assert c.static_mesh.get_path_name() in validated_frame_assets,c.static_mesh.get_path_name()
        assert c.static_mesh.get_editor_property('body_setup').get_editor_property('double_sided_geometry')
        assert all('/Game/Assets/PolyHaven/' in c.get_material(i).get_path_name() for i in range(c.get_num_materials()))
        center=(row['low']+row['high'])/2
        width=row['high']-row['low']
        def p(t,depth,z):
            if row['side']=='E':
                return (2400+depth,t,z)
            return (t,(1300 if row['side']=='N' else 1000)+depth,z)
        widths=[]
        depth=7.5 if row['side']=='E' else -7.5
        for z in (55,110,175):
            a=trace(world,p(center,depth,z),p(row['low']-20,depth,z),[player])
            b=trace(world,p(center,depth,z),p(row['high']+20,depth,z),[player])
            assert a and b and a[9]==b[9]==actor,('frame inside faces',row,a,b)
            axis=1 if row['side']=='E' else 0
            ac=(a[5].x,a[5].y,a[5].z)[axis]
            bc=(b[5].x,b[5].y,b[5].z)[axis]
            widths.append(bc-ac)
        assert min(widths)>86 and abs(min(widths)-(width-10))<.3,(row,widths)
        result['frame_clearances_cm'][row['destination']]=round(min(widths),2)
        for t in (row['low']-2,row['low'],row['low']+2,row['high']-2,row['high'],row['high']+2):
            for z in range(1,220,25):
                require(trace(world,p(t,20,z),p(t,-20,z),[player]),f'frame jamb seam {row["destination"]} {t},{z}')
                require(trace(world,p(t,-20,z),p(t,20,z),[player]),f'reverse frame jamb seam {row["destination"]} {t},{z}')
        for t in (row['low']+5,center,row['high']-5):
            for z in (218,220,222,225):
                require(trace(world,p(t,20,z),p(t,-20,z),[player]),f'frame head seam {row["destination"]} {t},{z}')
                require(trace(world,p(t,-20,z),p(t,20,z),[player]),f'reverse frame head seam {row["destination"]} {t},{z}')
        # Jamb bases meet the finished surface, with no floating foot.
        for t in (row['low'],row['high']):
            hit=trace(world,p(t,0,1),p(t,0,-2),[player,actor,wall,hall])
            require(hit,f'frame foot {row["destination"]} {t}')
    result['frame_probes']=result['probes']-start

def verify_study_floor(world,player,plan):
    room, = [room for room in plan['rooms']['G']['rooms'] if room[0]=='STUDY']
    assert room[2:6]==[0,0,6,7]
    floor=find(world,'SM_Mansion_StudySlab')
    hall=find(world,'SM_Mansion_FrontHallSlab')
    mesh=floor.static_mesh_component.static_mesh
    bounds=mesh.get_bounding_box()
    assert abs(bounds.min.z+25)<.1 and abs(bounds.max.z)<.1
    assert any(floor.static_mesh_component.get_material(i).get_name()=='MI_MansionBedroomOak'
               for i in range(floor.static_mesh_component.get_num_materials()))
    wall=find(world,'SM_Mansion_FrontHallWest')
    partitions=[world_actor for world_actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                if any(world_actor.actor_has_tag('MansionStudy'+side) for side in ('North','South','West','Frame'))]
    for x in range(0,590,25):
        for y in range(0,701,25):
            hit=trace(world,(x,y,8),(x,y,-30),[player,wall,*partitions])
            require(hit,f'study slab at {x}, {y}',floor)
            if hit:assert abs(hit[5].z)<.25,(x,y,hit[5])
    for y in range(25,700,25):
        for x in (588,589.5,590,590.5,592,600,610):
            hit=trace(world,(x,y,8),(x,y,-30),[player,wall,*partitions])
            require(hit,f'study/front hall edge at {x}, {y}')
            if hit:assert hit[9] in (floor,hall) and abs(hit[5].z)<.25,(x,y,hit[5],hit[9])
    assert not result['gaps'],result['gaps'][:8]


def verify_study_walls(world,player):
    north=find(world,'SM_Mansion_StudyNorth')
    east=find(world,'SM_Mansion_FrontHallWest')
    floor=find(world,'SM_Mansion_StudySlab')
    west=find(world,'SM_Mansion_StudyWest') if STUDY_STAGES.index(STAGE)>=STUDY_STAGES.index('studywest') else None
    windows=study_windows(world)
    window_ignore=list(windows.values())
    ignore=[player,*window_ignore,*([west] if west else [])]
    for x in range(0,590,25):
        for z in range(1,380,25):
            require(trace(world,(x,655,z),(x,735,z),ignore),f'north wall at {x}, {z}',north)
        support=trace(world,(x,700,5),(x,700,-27),[*ignore,north])
        require(support,f'north wall support at {x}',floor)
        if support:assert abs(support[5].z)<.25
    for z in range(10,375,25):
        hit=trace(world,(575,675,z),(607,707,z),[player])
        require(hit,f'northeast corner at {z}')
        if hit:assert hit[9] in (north,east)

    if STUDY_STAGES.index(STAGE)>=STUDY_STAGES.index('studyeast'):
        assert east.static_mesh_component.get_material(0).get_name() in ('MI_GalleryWalls','MI_StudyWalls')
        frame_ignore=study_frame(world)
        for y in range(25,690,25):
            for z in range(1,380,25):
                # The original 100 x 220 cm doorway belongs to this shared partition.
                if y in (350,450):continue
                hit=trace(world,(565,y,z),(635,y,z),[player,*frame_ignore])
                if 350<y<450 and z<220:
                    assert not hit,('shared door opening blocked',y,z,hit)
                else:require(hit,f'east partition at {y}, {z}',east)
        for z in (45,110,175):
            jambs=[trace(world,(600,400,z),(600,y,z),[player,*frame_ignore]) for y in (335,465)]
            assert all(hit and hit[9]==east for hit in jambs),jambs
            assert abs(jambs[1][5].y-jambs[0][5].y-100)<.3,jambs
        head=trace(world,(600,400,195),(600,400,250),[player,*frame_ignore])
        assert head and head[9]==east and abs(head[5].z-220)<.3,head

    if STUDY_STAGES.index(STAGE)>=STUDY_STAGES.index('studysouth'):
        south=find(world,'SM_Mansion_StudySouth')
        facade=find(world,'SM_Mansion_FrontHallSouth')
        paving=find(world,'SM_Mansion_ForecourtPaving')
        terrain=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Landscape)
        spans=((150,240),(300,390)) if 'South' in windows else ((150,390),)
        for x in range(0,590,25):
            for z in range(1,380,25):
                if any(x in (lo,hi) for lo,hi in spans):continue
                hit=trace(world,(x,25,z),(x,-60,z),ignore)
                if any(lo<x<hi for lo,hi in spans) and 60<z<280:
                    assert not hit,('planned window reveal blocked',x,z,hit)
                else:require(hit,f'south wall at {x}, {z}',south)
            # Check three lines of bearing below the paving and terrain, as on the front hall.
            for y in (-33,-16,-2):
                support=trace(world,(x,y,5),(x,y,-27),[*ignore,south,paving,*terrain])
                require(support,f'south wall support at {x}, {y}',floor)
                if support:assert abs(support[5].z+2.22)<.25,(x,y,support[5].z)
        for lo,hi in spans:
            for z in (100,170,240):
                jambs=[trace(world,((lo+hi)/2,-15,z),(x,-15,z),[player,*window_ignore]) for x in (lo-15,hi+15)]
                assert all(hit and hit[9]==south for hit in jambs),jambs
                assert abs(jambs[1][5].x-jambs[0][5].x-(hi-lo))<.3,jambs
        for z in range(10,380,25):
            for x in (599.5,600,600.5):
                hit=trace(world,(x,12,z),(x,-50,z),[player,east])
                require(hit,f'study and entrance facade joint at {x}, {z}')
                if hit:assert hit[9] in (south,facade)
    if west:
        spans=((270,360),(420,510)) if 'West' in windows else ((260,520),)
        for y in range(25,690,25):
            for z in range(1,380,25):
                if any(y in (lo,hi) for lo,hi in spans):continue
                hit=trace(world,(35,y,z),(-55,y,z),[player,*window_ignore])
                if any(lo<y<hi for lo,hi in spans) and 60<z<280:
                    assert not hit,('west window reveal blocked',y,z,hit)
                else:require(hit,f'west wall at {y}, {z}',west)
            support=trace(world,(-7,y,5),(-7,y,-27),[player,west])
            require(support,f'west wall support at {y}',floor)
            if support:assert abs(support[5].z)<.25
        for lo,hi in spans:
            for z in (100,170,240):
                jambs=[trace(world,(-7,(lo+hi)/2,z),(-7,y,z),[player,*window_ignore]) for y in (lo-15,hi+15)]
                assert all(hit and hit[9]==west for hit in jambs),jambs
                assert abs(jambs[1][5].y-jambs[0][5].y-(hi-lo))<.3,jambs
        for z in range(10,375,25):
            for inner,outer,meeting in (((25,15),(-20,-15),south),((25,670),(-20,705),north)):
                hit=trace(world,(*inner,z),(*outer,z),[player])
                require(hit,f'west corner at {inner}, {z}')
                if hit:assert hit[9] in (west,meeting)
    if STUDY_STAGES.index(STAGE)>=STUDY_STAGES.index('studyceiling'):
        ceiling=find(world,'SM_Mansion_StudyCeiling')
        walls=[north,east,south,west]
        for x in range(15,590,25):
            for y in range(10,690,25):
                hit=trace(world,(x,y,340),(x,y,390),[player])
                require(hit,f'ceiling above {x}, {y}',ceiling)
                if hit:assert abs(hit[5].z-355)<.25
        for x in range(25,575,25):
            for y,wall in ((-16,south),(700,north)):
                require(trace(world,(x,y,348),(x,y,381),[player,*walls]),f'ceiling over {wall.get_name()} at {x}',ceiling)
        for y in range(25,675,25):
            for x in (-7,595):
                require(trace(world,(x,y,348),(x,y,381),[player,*walls]),f'ceiling edge at {x}, {y}',ceiling)
    assert not result['gaps'],result['gaps'][:8]


def study_frame(world):
    return [actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            if actor.actor_has_tag('MansionStudyFrame')]


def study_windows(world):
    windows={}
    for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor):
        for side in ('South','West'):
            if actor.actor_has_tag('MansionStudyWindow'+side.lower()):
                assert side not in windows,side
                windows[side]=actor
    return windows


def verify_study_windows(world,player):
    windows=study_windows(world)
    assert set(windows)==({'South'} if STAGE=='studywindowsouth' else {'South','West'}),windows
    before=result['probes']
    failures=[]
    for side,window in windows.items():
        wall=find(world,'SM_Mansion_Study'+side)
        component=window.static_mesh_component
        scale=window.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        assert str(component.get_collision_profile_name())=='BlockAll'
        assert component.static_mesh.get_name()=='SM_PH_StudyWindowDouble01'
        assert any(component.get_material(i).get_name()=='M_PilotClearGlass' for i in range(component.get_num_materials()))
        lo,hi=(150,390) if side=='South' else (260,520)
        for t in (lo+.4,*range(lo+5,hi,10),hi-.4):
            for z in (60.4,*range(65,280,10),279.6):
                a,b=((t,26,z),(t,-61,z)) if side=='South' else ((35,t,z),(-55,t,z))
                for start,end in ((a,b),(b,a)):
                    hit=trace(world,start,end,[player])
                    if not hit or hit[9] not in (wall,window):
                        failures.append([side,t,z])
    result['window_gap_samples']=failures
    result['window_checks']=result['probes']-before
    result['gaps'] += [f'{side} window at {distance}, {z}' for side,distance,z in failures]
    assert not failures,failures[:12]


def verify_study_items(world,player):
    specification=json.loads((ROOT/'AI/study_furnishings.json').read_text())
    kinds=['furniture']
    if STAGE!='studyfurniture':kinds.append('details')
    if STAGE in ('studylight','studylightcheck','studymatch'):kinds.append('lighting')
    records=[row for kind in kinds for row in specification[kind]]
    actors=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            if actor.actor_has_tag('MansionStudyItem')]
    assert len(actors)==len(records),(len(actors),len(records))
    floor=find(world,'SM_Mansion_StudySlab')
    ceiling=find(world,'SM_Mansion_StudyCeiling')
    desk,=[actor for actor in actors if actor.actor_has_tag('Study_writing_table')]
    for record in records:
        actor,=[found for found in actors if found.actor_has_tag(record['name'].replace(' ','_'))]
        component=actor.static_mesh_component
        scale=actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.) and str(component.get_collision_profile_name())=='BlockAll'
        assert component.static_mesh.get_path_name()==record['path']
        assert record['path'].startswith('/Game/Assets/PolyHaven/Props/')
        origin,extent=actor.get_actor_bounds(False)
        lo,hi=origin-extent,origin+extent
        assert 13<lo.x<hi.x<587 and 3<lo.y<hi.y<687,record
        x,y=record['center']
        if record['kind']=='ceiling':
            assert lo.z>220 and abs(hi.z-355)<.15,record
            hit=trace(world,(x,y,352),(x,y,360),[player,actor])
            require(hit,'pendant contact '+record['name'],ceiling)
        else:
            assert abs(lo.z-record['z'])<.15,record
            support=floor if record['kind']=='floor' else desk
            hit=trace(world,(x,y,lo.z+.5),(x,y,lo.z-2),[player,actor])
            require(hit,'support '+record['name'],support)
            if hit:assert abs(hit[5].z-lo.z)<.25,(record,hit[5])
    contact_checks=list(itertools.combinations(specification['furniture'],2))
    for first,second in contact_checks:
        overlap=[min(a,b)-max(c,d) for a,b,c,d in zip(first['maximum'],second['maximum'],first['minimum'],second['minimum'])]
        assert not all(distance>.2 for distance in overlap),('furniture overlaps',first['name'],second['name'])
    if 'lighting' in kinds:
        lights=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.RectLight)
                if actor.actor_has_tag('MansionStudyItemLight')]
        assert len(lights)==len(specification['lighting'])==2
        for record in specification['lighting']:
            def light_distance(actor):
                point=actor.get_actor_location()
                return math.dist((point.x,point.y,point.z),record['light_location'])
            light,=[actor for actor in lights if light_distance(actor)<.05]
            c=light.get_component_by_class(unreal.RectLightComponent)
            assert c.get_editor_property('cast_shadows') and c.get_editor_property('use_temperature')
            assert c.get_editor_property('intensity')==record['lumens'] and c.get_editor_property('temperature')==record['kelvin']
    assert not result['gaps'],result['gaps']
    result['study_items_verified']=len(actors)
    structural_ignore.extend(actors)


def verify_study_details(world,player):
    north=find(world,'SM_Mansion_StudyNorth')
    east=find(world,'SM_Mansion_FrontHallWest')
    south=find(world,'SM_Mansion_StudySouth')
    west=find(world,'SM_Mansion_StudyWest')
    floor=find(world,'SM_Mansion_StudySlab')
    hall=find(world,'SM_Mansion_FrontHallSlab')
    ceiling=find(world,'SM_Mansion_StudyCeiling')
    partitions=[north,east,south,west]
    frames=study_frame(world)
    ignore=[player,*frames]
    start=result['probes']
    for x,y in ([(x,y) for x in range(12,589,8) for y in (1,4,686,689)]
                + [(x,y) for y in range(4,689,8) for x in (11,14,586,589)]):
        hit=trace(world,(x,y,5),(x,y,-12),ignore)
        require(hit,f'floor perimeter {x}, {y}',floor)
        if hit:assert abs(hit[5].z)<.25,(x,y,hit[5])
    for x in (589.6,590,590.4,600,610):
        for y in range(359,442,4):
            hit=trace(world,(x,y,5),(x,y,-10),ignore)
            require(hit,f'floor transition {x}, {y}')
            if hit:assert hit[9] in (floor,hall) and abs(hit[5].z)<.25,(x,y,hit[5],hit[9])
    result['floor_edge_checks']=result['probes']-start

    if STUDY_DETAIL_STAGES.index(STAGE)>=STUDY_DETAIL_STAGES.index('studyedgewalls'):
        start=result['probes']
        hall_south=find(world,'SM_Mansion_FrontHallSouth')
        corners=(((south,west),(-40,0),(25,0)),((north,west),(-40,690),(25,690)),
                 ((north,east),(590,726),(590,674)),((south,east,hall_south),(600,-47),(600,16)))
        for joined,outer,inner in corners:
            for z in range(6,354,6):
                for source,target in ((outer,inner),(inner,outer)):
                    hit=trace(world,(*source,z),(*target,z),ignore)
                    require(hit,f'corner seam {outer}, {z}')
                    if hit:assert hit[9] in joined,(outer,z,hit[9])
        result['corner_edge_checks']=result['probes']-start

    if STUDY_DETAIL_STAGES.index(STAGE)>=STUDY_DETAIL_STAGES.index('studyedgetop'):
        start=result['probes']
        perimeter=[(x,y) for x in range(12,589,8) for y in (1.5,688.5)]
        perimeter += [(x,y) for y in range(2,689,8) for x in (11.5,588.5)]
        for x,y in perimeter:
            hit=trace(world,(x,y,346),(x,y,364),ignore)
            require(hit,f'ceiling perimeter {x}, {y}',ceiling)
            if hit:assert abs(hit[5].z-355)<.25,(x,y,hit[5])
        for x in range(16,585,8):
            for y in (-17,700):
                require(trace(world,(x,y,345),(x,y,363),[*ignore,*partitions]),f'ceiling bearing {x}, {y}',ceiling)
        for y in range(10,686,8):
            for x in (-8,595):
                require(trace(world,(x,y,345),(x,y,363),[*ignore,*partitions]),f'ceiling bearing {x}, {y}',ceiling)
        result['ceiling_edge_checks']=result['probes']-start

    if STAGE in STUDY_FRAMED_STAGES:
        frame,=frames
        c=frame.static_mesh_component
        s=frame.get_actor_scale3d()
        assert (s.x,s.y,s.z)==(1.,1.,1.) and str(c.get_collision_profile_name())=='BlockAll'
        assert c.static_mesh.get_path_name() in validated_frame_assets
        assert c.static_mesh.get_editor_property('body_setup').get_editor_property('double_sided_geometry')
        assert all('/Game/Assets/PolyHaven/' in c.get_material(i).get_path_name() for i in range(c.get_num_materials()))
        widths=[]
        for z in (55,110,175):
            jambs=[trace(world,(607.5,400,z),(607.5,y,z),[player]) for y in (335,465)]
            assert all(hit and hit[9]==frame for hit in jambs),jambs
            widths.append(jambs[1][5].y-jambs[0][5].y)
        assert all(abs(width-90)<.3 for width in widths),widths
        head=trace(world,(607.5,400,195),(607.5,400,236),[player])
        assert head and head[9]==frame and 209<head[5].z<212,head
        for y in (348,350,352,448,450,452):
            for z in range(1,219,12):
                for a,b in ((575,630),(630,575)):
                    hit=trace(world,(a,y,z),(b,y,z),[player])
                    require(hit,f'door jamb seam {y}, {z}')
                    if hit:assert hit[9] in (frame,east)
        for y in range(358,443,8):
            for z in (215,220,224):
                require(trace(world,(575,y,z),(630,y,z),[player]),f'door head seam {y}, {z}')
        for x in range(578,625,3):
            hit=trace(world,(x,400,6),(x,400,-10),[player])
            assert hit and hit[9] in (floor,hall) and abs(hit[5].z)<.25,('raised sill',x,hit)
        for a,b in ((545,655),(655,545)):
            block=unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(a,400,93),V(b,400,93),42.,90.,'Pawn',False,[player],unreal.DrawDebugTrace.NONE,True)
            result['probes']+=1
            assert not block,('door capsule blocked',block)
        result['clear_door_cm']=[round(min(widths),2),round(head[5].z,2)]
    assert not result['gaps'],result['gaps'][:8]


def start_walk(world,player,now):
    if STAGE in STUDY_STAGES:
        path=[(850,400),(680,400),(620,400),(560,400),(460,400),(70,400),
              (70,75),(520,75),(520,640),(70,640),(70,400),(560,400),(620,400),(850,400)]
        if STAGE in STUDY_ITEMS:
            path=[(850,400),(680,400),(620,400),(560,400),(470,400),(350,400),
                  (350,280),(350,115),(505,115),(505,590),(340,590),(340,415),
                  (285,415),(470,400),(560,400),(620,400),(850,400)]
        if STAGE=='studywalk' or STAGE in STUDY_ITEMS:
            # Start outside the main entrance, cross both thresholds and return outside.
            approach=[(940,-220),(940,-45),(940,45),(940,400)]
            path=approach+path+list(reversed(approach))
        x,y=path[0]
        support=trace(world,(x,y,25),(x,y,-50),[player])
        assert support,('missing support at walk start',x,y)
        state.update(path=path,i=0,at=now)
        assert player.set_actor_location(V(x,y,support[5].z+93),False,True)
        return
    path = [(1000,850),(1000,950),(1000,1045),(1000,1150)]
    if STAGE in FRAMESTAGES:
        spec=json.loads((ROOT/'SourceArt/MansionGuestGallery/frames.json').read_text())
        for row in sorted(spec['openings'],key=lambda o:(o['low']+o['high'])/2):
            center=(row['low']+row['high'])/2
            if row['side']=='E':
                path += [(2300,center),(2455,center),(2300,center),(2300,1150)]
            else:
                near,far=(1220,1355) if row['side']=='N' else (1080,945)
                path += [(center,1150),(center,near),(center,far),(center,near),(center,1150)]
        path += [(1000,1150)]
    elif STAGE in ('floor','walkthrough','west','ceiling','joins'):
        path += [(1400,1150),(1900,1150),(2335,1150),(2335,1235),(1900,1235),
                 (1400,1235),(1000,1235),(500,1235),(65,1235),(65,1065),
                 (450,1065),(1000,1065),(1400,1065),(1950,1065),(2335,1065),
                 (2335,1150),(1900,1150),(1400,1150),(1000,1150)]
    elif STAGE=='north':
        path += [(1200,1235),(1950,1235),(1950,1150),(1000,1150)]
    elif STAGE=='east':
        path += [(2335,1150),(2335,1235),(2335,1065),(2335,1150),(1000,1150)]
    elif STAGE=='south':
        path += [(450,1065),(1000,1065),(1950,1065),(1950,1150),(1000,1150)]
    path += [(1000,1045),(1000,950),(1000,850)]
    state.update(path=path,i=0,at=now)
    assert player.set_actor_location(V(1000,850,93),False,True)

def finish(error=None):
    result.update(passed=error is None,error=error)
    (OUT/f'mansion_gallery_{STAGE}_{RUN}_regression.json').write_text(json.dumps(result,indent=2)+'\n')
    unreal.log(f'[GalleryQA] {STAGE} {RUN} '+('PASS' if error is None else 'FAIL')+'\n'+str(error or ''))
    unreal.unregister_slate_post_tick_callback(callback)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()

def tick(_delta):
    try:
        world = ED.get_game_world()
        if not world:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now<1:
            return
        player = unreal.GameplayStatics.get_player_character(world,0)
        assert player and player.get_class().get_name()=='EchoTraversalCharacter'
        move = player.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            capsule = player.get_component_by_class(unreal.CapsuleComponent)
            assert capsule.get_scaled_capsule_radius()==42 and capsule.get_scaled_capsule_half_height()==90
            inspect(world,player)
            start_walk(world,player,now)
            return
        if state['i']==len(state['path']):
            finish()
            return
        x,y = state['path'][state['i']]
        loc = player.get_actor_location()
        distance = math.hypot(x-loc.x,y-loc.y)
        assert now-state['at']<7 and 78<loc.z<110,('stuck or fell',loc,(x,y))
        if distance<(1.5 if STAGE in FRAMESTAGES+STUDY_FRAMED_STAGES else 9) and move.is_moving_on_ground():
            move.stop_movement_immediately()
            result['reached'].append([x,y,round(loc.z-90,2)])
            state.update(i=state['i']+1,at=now)
        elif distance>.1:
            player.add_movement_input(V((x-loc.x)/distance,(y-loc.y)/distance,0),min(1,max(.08 if STAGE in FRAMESTAGES+STUDY_FRAMED_STAGES else .18,distance/68)),True)
    except Exception:
        finish(traceback.format_exc())
callback = unreal.register_slate_post_tick_callback(tick)
try:
    if STAGE in STUDY_SURFACES+STUDY_ITEMS:
        edits=unreal.MaterialEditingLibrary
        assets=unreal.EditorAssetLibrary
        master=assets.load_asset('/Game/Assets/Surfaces/M_Surface_Master')
        wall=json.loads((ROOT/'AI/gallery_studyfinishwall_settings.json').read_text())
        finishes=[(wall,'white_plaster_02')]
        if STAGE!='studyfinishwall':
            oak=json.loads((ROOT/'AI/mansion_oak_finish.json').read_text())
            finishes.append((dict(material=oak['path'],slots=[['SM_Mansion_StudySlab',None]],values=oak['parameters']),'BedroomOak'))
        if STAGE=='studyfinishceiling' or STAGE in STUDY_ITEMS:
            ceiling=json.loads((ROOT/'AI/gallery_studyfinishceiling_settings.json').read_text())
            finishes.append((ceiling,'white_plaster_02'))
        for specification,source in finishes:
            material=assets.load_asset(specification['material'])
            assert material.get_editor_property('parent')==master
            assert assets.get_metadata_tag(material,'AI_License')=='CC0-1.0'
            for parameter,value in specification['values'].items():
                assert abs(edits.get_material_instance_scalar_parameter_value(material,parameter)-value)<.001,parameter
            for parameter,srgb in (('BaseColor',True),('NormalMap',False),('RoughnessMap',False)):
                texture=edits.get_material_instance_texture_parameter_value(material,parameter)
                assert source in texture.get_path_name() and texture.get_editor_property('srgb')==srgb,parameter
            verified_study_surfaces.append((material.get_path_name(),specification['slots']))
    if STAGE=='comparison':
        refs=ROOT/'AI/references/mansion-guest-gallery'
        sources=json.loads((refs/'sources.json').read_text())
        assert len(sources)>=5 and all((refs/r['file']).stat().st_size>10000 for r in sources)
        assert all((refs/f).stat().st_size>10000 for f in ('compare_04.jpg','compare_05.jpg','furniture_before_after.jpg'))
        assert (refs/'furniture_difference_table.md').stat().st_size>1000
        assert json.loads((refs/'comparison_image_checks.json').read_text())['passed']
        result['reference_comparison_verified']=True
    if STAGE in FURNITURESTAGES:
        manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
        spec=json.loads((ROOT/'AI/gallery_furniture_layout.json').read_text())
        validated=[]
        for group in spec['groups']:
            for key,path in zip(group['ids'],group['paths']):
                row=next(r for r in manifest if r['id']==key and r['path']==path)
                assert row['source'].startswith('https://polyhaven.com/a/') and 'CC0' in row['license']
                mesh=unreal.EditorAssetLibrary.load_asset(path)
                assert mesh.get_num_triangles(0)>12,(key,mesh.get_num_triangles(0))
                static=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
                assert static.get_simple_collision_count(mesh)>0 or mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
                validated.append(key)
        result['native_provider_parts_validated']=validated
    if STAGE in FINISHSTAGES:
        ed=unreal.MaterialEditingLibrary
        master=unreal.EditorAssetLibrary.load_asset('/Game/Assets/Surfaces/M_Surface_Master')
        for key in ('Color','Normal','Roughness'):
            assert ed.get_material_default_scalar_parameter_value(master,'Finish'+key+'Contrast')==1.
        material_stages=['ceilingfinish']+(['wallfinish'] if STAGE!='ceilingfinish' else [])
        for ms in material_stages:
            settings=json.loads((ROOT/f'AI/gallery_{ms}_settings.json').read_text())
            material=unreal.EditorAssetLibrary.load_asset(settings['material'])
            assert material.get_editor_property('parent')==master
            for k,v in settings['values'].items():
                assert abs(ed.get_material_instance_scalar_parameter_value(material,k)-v)<.0001,(ms,k)
            for param,srgb in (('BaseColor',True),('NormalMap',False),('RoughnessMap',False)):
                t=ed.get_material_instance_texture_parameter_value(material,param)
                assert '/white_plaster_02/' in t.get_path_name() and t.get_editor_property('srgb')==srgb
        result['pbr_controls_verified']=True
    if STAGE in FRAMESTAGES+STUDY_FRAMED_STAGES:
        # Editor metadata APIs are unavailable during PIE. Validate the actual
        # saved asset packages before play, then match runtime mesh paths to them.
        for width in ((100,) if STAGE in STUDY_FRAMED_STAGES else (100,120,140,175,180,185)):
            mesh=unreal.EditorAssetLibrary.load_asset(f'/Game/Assets/PolyHaven/MansionGallery/Frames/SM_PH_GalleryFrame_{width}')
            assert mesh and unreal.EditorAssetLibrary.get_metadata_tag(mesh,'AI_License')=='CC0-1.0'
            assert unreal.EditorAssetLibrary.get_metadata_tag(mesh,'AI_Source')=='https://polyhaven.com/a/modular_urban_apartments_facade'
            validated_frame_assets.add(mesh.get_path_name())
        result['provider_assets_validated_before_play']=len(validated_frame_assets)
    if STAGE in ('studylight','studylightcheck','studymatch'):
        review=ROOT/f'AI/references/mansion-study/{STAGE}_runs/run_{RUN}/{STAGE}_image_checks.json'
        assert json.loads(review.read_text())['passed'],review
        if STAGE=='studymatch':
            assert (ROOT/'AI/references/mansion-study/compare_02.png').stat().st_size>100000
            result['study_comparison_verified']=True
    LEVEL.editor_request_begin_play()
except Exception:
    finish(traceback.format_exc())

