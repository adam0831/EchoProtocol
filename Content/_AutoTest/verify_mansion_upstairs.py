"""Five physical traversals per upstairs step; structure probes cannot be masked by furniture."""
import json,math,re,runpy,sys,traceback
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir())
COMMAND=unreal.SystemLibrary.get_command_line()
STAGE=re.search(r'-UpperStage=(\w+)',COMMAND)[1]
HANDOFF='-UpperHandoff' in COMMAND
MILESTONE=re.search(r'-UpperHandoff=(\d+)',COMMAND)
GRAND_AUDIT='-MansionGrandAudit' in COMMAND
REPORT_LABEL=('grand_atrium' if GRAND_AUDIT else
              f'{STAGE}_milestone_{MILESTONE[1] if MILESTONE else 30}' if HANDOFF else STAGE)
ED=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem);LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V=unreal.Vector;rows=[];state={};probes=0;ignore=[];restart=False
live_plan=json.loads((ROOT/'docs/floorplans/mansion_design.json').read_text(encoding='utf-8-sig'))
family_portal=live_plan.get('mansion_ter_f_portal_fitted',False)
if HANDOFF:
    adjoining={'S':{'GRAND','A_BED','B_BED'}, 'N':{'FAM','D_BED','MASTER'}, 'E':{'F_SPINE'}}
    openings={side:[((center-width/2)*100,(center+width/2)*100,605 if 'GRAND' in (first,second) else 600)
                    for first,second,_,center,width,_ in live_plan['rooms']['F1']['doors']
                    if 'GALLERY' in (first,second) and ({first,second}&neighbors)] for side,neighbors in adjoining.items()}
def trace(w,a,b,extra=()):
    global probes
    probes+=1
    h=unreal.SystemLibrary.line_trace_single_by_profile(w,V(*a),V(*b),'Pawn',True,ignore+list(extra),unreal.DrawDebugTrace.NONE,True)
    return h.to_tuple() if h else None
def must(h,label):
    assert h,label
    return h


def audit_grand(world, actors):
    """Read actual bridge, walls and roof without treating the atrium as a room to close."""
    def shape(hit):
        actor=hit[9]
        if isinstance(actor,unreal.StaticMeshActor):
            return actor.static_mesh_component.static_mesh.get_name()
        return actor.get_name()

    checks={}
    checks['references']=len(json.loads((ROOT/'AI/references/mansion-upstairs/sources.json').read_text(encoding='utf-8')))
    assert checks['references']>=5
    guard_meshes={'SM_Mansion_UpperGuards','SM_Mansion_UpperCoping'}
    guards=[a for a in actors if a.static_mesh_component.static_mesh
            and a.static_mesh_component.static_mesh.get_name() in guard_meshes]
    bridge_points=[(x,y) for x in (1216,1584) for y in range(30,965,25)]
    bridge_points += [(x,y) for x in range(1255,1551,25) for y in (65,284,870,945,990)]
    for x,y in bridge_points:
        hit=must(trace(world,(x,y,384),(x,y,350),guards),('Grand stair bridge edge',x,y))
        assert shape(hit)=='SM_Mansion_UpperBridge' and abs(hit[5].z-380)<.35,(x,y,shape(hit),hit[5])
    checks['floor_edges']=len(bridge_points)

    wall_ranges={
        'north':[((x,975,z),(x,1032,z)) for x in (1220,1280,1320,1500,1550,1580)
                 for z in range(390,700,25)],
        'east':[((1575,y,z),(1628,y,z)) for y in range(30,973,25) for z in range(390,700,25)],
        'south':[((x,28,z),(x,-43,z)) for x in range(1215,1590,25) for z in range(391,704,25)],
    }
    for side,traces in wall_ranges.items():
        for start,end in traces:
            must(trace(world,start,end,guards),('Grand stair wall',side,start,end))
        checks[side+'_wall']=len(traces)
    corners=[((1576,22,z),(1605,-9,z)) for z in range(393,695,25)]
    corners += [((1576,963,z),(1607,1008,z)) for z in range(393,695,25)]
    for start,end in corners:
        must(trace(world,start,end,guards),('Grand stair wall corner',start,end))
    checks['wall_corners']=len(corners)

    roof_points=[(x,y) for x in range(1210,1586,25) for y in (20,35,950,985)]
    roof_points += [(x,y) for x in (1210,1235,1570,1585) for y in range(60,951,25)]
    for x,y in roof_points:
        hit=must(trace(world,(x,y,675),(x,y,691),guards),('Grand stair ceiling edge',x,y))
        assert shape(hit)=='SM_Mansion_UpperCeiling' and abs(hit[5].z-680)<.4,(x,y,shape(hit),hit[5])
    checks['ceiling_edges']=len(roof_points)
    for y in range(60,950,25):
        assert not trace(world,(1227,y,600),(1170,y,600),guards),('Atrium opening blocked on the west',y)
    checks['west_open']=True
    return checks


def audit(w,p):
    global probes,ignore
    probes=0
    allactors=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.StaticMeshActor)
    upper=[a for a in allactors if any(a.actor_has_tag(t) for t in ('UpperAccess','UpperStructure','UpperWindow','UpperFrame','UpperFurniture','UpperLight'))]
    assert len(upper)>=13
    furniture=[a for a in upper if a.actor_has_tag('UpperFurniture')]
    fixtures=[a for a in upper if a.actor_has_tag('UpperLight')]
    ignore=[p,*furniture,*fixtures]
    for a in upper:
        c=a.static_mesh_component;m=c.static_mesh;s=a.get_actor_scale3d()
        assert (s.x,s.y,s.z)==(1.,1.,1.) and m and m.get_num_triangles(0)>12,a.get_name()
        assert str(c.get_collision_profile_name())=='BlockAll'
        assert '/Engine/BasicShapes/' not in m.get_path_name() and not m.get_name().startswith('SM_BO_')
        assert all(c.get_material(i) and c.get_material(i).get_name() not in ('WorldGridMaterial','DefaultMaterial') for i in range(c.get_num_materials()))
    # The whole landing floor and the north exit meet Z380, without a hole/step.
    for x in range(1250,1560,25):
        for y in range(875,980,25):
            h=must(trace(w,(x,y,385),(x,y,350)),'landing floor')
            assert abs(h[5].z-380)<.3
    # Every source stair tread and turn landing has real collision at its measured height.
    for x in (1315,1485):
        for y in range(400,850,25):
            must(trace(w,(x,y,390),(x,y,-15)),'stair or turn landing support')
    if STAGE!='access':
        for x in range(25,2370,50):
            for y in range(1025,1290,25):
                h=must(trace(w,(x,y,385),(x,y,350)),'gallery floor '+str((x,y)))
                assert abs(h[5].z-380)<.3
                h=must(trace(w,(x,y,675),(x,y,710)),'gallery ceiling');assert abs(h[5].z-680)<.3
        for x in range(1930,2380,25):
            for y in range(1325,2280,50):
                h=must(trace(w,(x,y,385),(x,y,350)),'lounge floor');assert abs(h[5].z-380)<.3
                h=must(trace(w,(x,y,675),(x,y,710)),'lounge ceiling');assert abs(h[5].z-680)<.3
        for side,axis,extent in [('S',1000,range(25,2380,25)),('N',1300,range(25,2380,25)),('W',0,range(1025,1290,25)),('E',2400,range(1025,1290,25))]:
            for t in extent:
                for z in range(381,680,25):
                    if HANDOFF:
                        if any(lo-.3<=t<=hi+.3 and z<top for lo,hi,top in openings.get(side,())):continue
                    else:
                        if side=='S' and 1337.5<t<1482.5 and z<605:continue
                        if side=='N' and 2030<t<2170 and z<600:continue
                    if side in ('S','N'):
                        s=1 if side=='S' else -1;a,b=(t,axis+s*25,z),(t,axis-s*25,z)
                    else:
                        s=1 if side=='W' else -1;a,b=(axis+s*25,t,z),(axis-s*25,t,z)
                    must(trace(w,a,b),'gallery wall/window joint '+str(a))
        for axis,inside,start,end in [('W',1900,1325,2280),('E',2400,1325,2280),('N',2300,1930,2380)]:
            for t in range(start,end,25):
                for z in range(381,680,25):
                    if family_portal and axis=='N' and 2060<t<2240 and z<600:continue
                    if axis=='N':a,b=(t,inside-30,z),(t,inside+30,z)
                    else:
                        s=1 if axis=='W' else -1;a,b=(inside+s*30,t,z),(inside-s*30,t,z)
                    must(trace(w,a,b),'lounge wall/window joint '+str(a))
        for x in (2060,2100,2140):
            for y in (1290,1300,1309,1310,1311,1320):
                h=must(trace(w,(x,y,385),(x,y,350)),'family-room threshold join');assert abs(h[5].z-380)<.3
        expected_windows={'West gallery','Lounge east south','Lounge east north','Lounge north','Stair south'}
        if MILESTONE and int(MILESTONE[1])>=65:
            # The laundry now shares this wall. Its solid join is checked above.
            expected_windows.remove('Lounge east north')
        if family_portal:
            expected_windows.remove('Lounge north')
        windows=[a.get_actor_label().removesuffix(' framed window')
                 for a in upper if a.actor_has_tag('UpperWindow')]
        assert sorted(windows)==sorted(expected_windows),windows
        assert len([a for a in upper if a.actor_has_tag('UpperFrame')])==2
    if STAGE=='review':
        for x,y,dx,dy in [(10,1010,-1,-1),(2385,1010,1,-1),(10,1290,-1,1),(2385,1290,1,1),(1915,2285,-1,1),(2385,2285,1,1)]:
            for z in range(381,680,25):
                must(trace(w,(x-dx*8,y-dy*8,z),(x+dx*30,y+dy*30,z)),'upper corner seam')
        for a,b in [((1210,500,430),(1240,500,430)),((1550,500,430),(1590,500,430)),((1350,330,430),(1350,290,430))]:
            must(trace(w,a,b),'upper protective edge')
    if STAGE in ('furnish','review'):
        spec=json.loads((ROOT/'AI/upstairs_furniture_layout.json').read_text(encoding='utf-8'))
        assert len(spec)==9 and len(furniture)==15,(len(spec),len(furniture))
        manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
        for g in spec:
            parts=[a for a in furniture if a.actor_has_tag('GalleryGroup_'+g['group'])]
            assert sorted(a.static_mesh_component.static_mesh.get_path_name() for a in parts)==sorted(g['paths'])
            for key,path in zip(g['ids'],g['paths']):
                source=next(r for r in manifest if r['id']==key and r['path']==path)
                assert 'CC0' in source['license'] and source['source'].startswith('https://polyhaven.com/a/')
        for group in spec:
            lo,hi=group['minimum_cm'],group['maximum_cm'];assert abs(lo[2]-380)<.1
            for x in (lo[0]+1,(lo[0]+hi[0])/2,hi[0]-1):
                for y in (lo[1]+1,(lo[1]+hi[1])/2,hi[1]-1):
                    h=must(trace(w,(x,y,382),(x,y,377)),'furniture floor support '+group['group']);assert abs(h[5].z-380)<.3
        assert len(fixtures)==16
        for f in fixtures:
            o,e=f.get_actor_bounds(False);assert abs(o.z+e.z-680)<.1
    grand=audit_grand(w,allactors) if GRAND_AUDIT else {}
    return dict(probes=probes,upper_mesh_actors=len(upper),gaps=0,base_scale_and_collision='PASS',**grand)
def path():
    ascent=[(1000,850,0),(1100,930,0),(1315,930,0),(1315,850,20),(1315,700,100),(1315,560,180),(1315,460,190),(1485,460,190),(1485,560,210),(1485,700,300),(1485,875,380),(1485,930,380)]
    if STAGE=='access':middle=[]
    else:middle=[(1410,950,380),(1410,1050,380),(1410,1150,380),(120,1150,380),(2100,1150,380),(2100,1250,380),(2100,1360,380),(2070,1460,380),(2070,2100,380),(2170,2180,380),(2070,2100,380),(2070,1460,380),(2100,1360,380),(2100,1150,380),(1410,1150,380),(1410,950,380),(1485,930,380)]
    return ascent+middle+list(reversed(ascent[:-1]))
def update_count(n):
    before=sys.argv[:]
    try:
        sys.argv=['checklist','--checks-passed',str(n)];runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'),run_name='__main__')
    finally:sys.argv=before
def finish(error=None):
    (ROOT/f'AI/test_runs/upper_{REPORT_LABEL}.json').write_text(json.dumps(dict(stage=STAGE,passed=error is None,runs=rows,error=error),indent=2),encoding='utf-8')
    unreal.log('[UpperQA] '+STAGE+' '+('PASS' if error is None else 'FAIL '+error))
    unreal.unregister_slate_post_tick_callback(callback);LEVEL.editor_request_end_play();unreal.SystemLibrary.quit_editor()
def tick(delta):
    global restart
    try:
        world=ED.get_game_world()
        if restart:
            if world is None:
                restart=False
                state.clear()
                LEVEL.editor_request_begin_play()
            return
        if not world:return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1:return
        p=unreal.GameplayStatics.get_player_character(world,0);assert p and p.get_class().get_name()=='EchoTraversalCharacter'
        movement=p.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            if HANDOFF:
                starts=[a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.PlayerStart)
                        if str(a.get_editor_property('player_start_tag'))=='Lobby']
                assert len(starts)==1 and (p.get_actor_location()-starts[0].get_actor_location()).length()<18, 'Lobby spawn'
            info=audit(world,p);p.set_sprinting(False);p.set_crouching(False);movement.stop_movement_immediately()
            if STAGE=='review':unreal.SystemLibrary.execute_console_command(world,'Input.+key LeftShift',unreal.GameplayStatics.get_player_controller(world,0))
            p.set_actor_location(V(1000,850,93),False,True)
            state.update(info=info,route=path(),index=0,since=now,reached=[])
            return
        if STAGE=='review' and not state.get('released') and now-state['since']>.2:
            assert abs(movement.max_walk_speed-750)<1,'Shift key did not activate sprint'
        if state['index']==len(state['route']):
            if STAGE=='review':
                if not state.get('released'):
                    unreal.SystemLibrary.execute_console_command(world,'Input.-key LeftShift',unreal.GameplayStatics.get_player_controller(world,0));state['released']=now;return
                if now-state['released']<.1:return
                assert abs(movement.max_walk_speed-p.get_editor_property('walk_speed'))<1,'Shift release did not restore walk'
            row=dict(run=len(rows)+1,passed=True,**state['info'],reached=state['reached']);rows.append(row)
            lines=['# Upstairs '+STAGE+' — five physical runs','','| Run | Result | Probes | Reached | Gaps |','|---:|---|---:|---:|---:|']
            lines += [f"| {r['run']} | PASS | {r['probes']} | {len(r['reached'])} | 0 |" for r in rows]
            (ROOT/f'AI/test_runs/upper_{REPORT_LABEL}.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
            if GRAND_AUDIT or not HANDOFF:update_count(len(rows))
            if len(rows)==5:finish();return
            if HANDOFF:
                restart=True
                LEVEL.editor_request_end_play()
            else:
                state.clear()
            return
        x,y,z=state['route'][state['index']];loc=p.get_actor_location();d=math.hypot(x-loc.x,y-loc.y)
        assert now-state['since']<8,('stuck',state['index'],loc,(x,y,z))
        assert -20<loc.z-90<450,('fell or floated',loc)
        if d<4 and movement.is_moving_on_ground():
            assert abs(loc.z-90-z)<45,('wrong route height',loc,(x,y,z))
            movement.stop_movement_immediately();state['reached'].append([x,y,round(loc.z-90,2)])
            state.update(index=state['index']+1,since=now)
        elif d>.1:p.add_movement_input(V((x-loc.x)/d,(y-loc.y)/d,0),min(1,max(.1,d/55)),True)
    except Exception:finish(traceback.format_exc())
if STAGE=='review':
    refs=ROOT/'AI/references/mansion-upstairs'
    sources=json.loads((refs/'sources.json').read_text(encoding='utf-8'))
    assert len(sources)>=5 and all((refs/r['file']).stat().st_size>10000 for r in sources)
    assert all((refs/f).stat().st_size>10000 for f in ('compare_01.jpg','before_after.jpg'))
callback=unreal.register_slate_post_tick_callback(tick);LEVEL.editor_request_begin_play()
