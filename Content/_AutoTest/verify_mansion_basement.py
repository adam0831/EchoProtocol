"""Fresh PIE tests of the foundation, continuous walls and native scale stair fit."""
import json
import math
from pathlib import Path
import re
import traceback
import unreal

ROOT=Path(unreal.Paths.project_dir())
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
cmd=unreal.SystemLibrary.get_command_line()
stage=re.search(r'-BasementStage=(floor|wall|drain|door|stair)',cmd)[1]
run=re.search(r'-BasementRun=(\d+)',cmd)[1]
plan=json.loads((ROOT/'docs/floorplans/mansion_basement_outline.json').read_text(encoding='utf-8'))
outline=plan['inside_wall_outline_cm']
z=plan['basement_finish_z_cm']
dl,dh=plan['intentional_cutouts']['drain_entry']['clear_y_cm']
V=unreal.Vector
result={'stage':stage,'run':int(run),'surface_probes':0,'joint_probes':0,'reached':[]}
state={}


def finish(problem=None):
    result.update(passed=not problem,error=problem)
    out=ROOT/f'AI/test_runs/mansion_basement_{stage}_{run}.json'
    out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[MansionBasementQA] {"PASS" if not problem else "FAIL"} {stage} {run}: {result}')
    unreal.unregister_slate_post_tick_callback(callback)
    levels.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def trace(world,a,b,ignored):
    hit=unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(*a),V(*b),'Pawn',True,ignored,unreal.DrawDebugTrace.NONE,True)
    return hit.to_tuple() if hit else None


def check_height(world,x,y,h,skip,expected):
    hit=trace(world,(x,y,h+10),(x,y,h-12),skip)
    assert hit and abs(hit[5].z-h)<.35 and hit[9]==expected,(x,y,h,hit)
    result['surface_probes']+=1


def edge_vectors(a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=int(abs(dx)+abs(dy))
    return dx/length,dy/length,length


def audit(world,player):
    visible=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    assert len(visible)=={'floor':1,'wall':2,'drain':3,'door':7,'stair':20}[stage],len(visible)
    names={}
    for actor in visible:
        assert 'BasementReview' in [str(t) for t in actor.tags],actor.get_name()
        s=actor.get_actor_scale3d()
        assert (s.x,s.y,s.z)==(1,1,1),actor.get_name()
        c=actor.get_component_by_class(unreal.StaticMeshComponent)
        mesh=c.get_editor_property('static_mesh')
        assert mesh and mesh.get_num_triangles(0)>12,actor.get_name()
        assert all(c.get_material(i) and c.get_material(i).get_name() not in ('WorldGridMaterial','DefaultMaterial')
                   for i in range(c.get_num_materials())),mesh.get_name()
        location=actor.get_actor_location()
        leaf_pivot={'SM_Mansion_WideDoorLeft':1075,'SM_Mansion_WideDoorRight':1225}.get(mesh.get_name())
        if leaf_pivot is not None:
            # The centred frame is on the structural grid. Its native hinges are 75 cm from centre.
            assert (location-V(2400,leaf_pivot,-360)).length()<.01,actor.get_name()
        else:
            assert all(abs(v-round(v/10)*10)<.01 for v in (location.x,location.y,location.z)),actor.get_name()
        names[mesh.get_name()]=actor
    assert len(names)==len(visible),list(names)
    floor=names['SM_Mansion_B1_Foundation']
    assert abs(floor.get_actor_bounds(False)[1].z*2-plan['slab_thickness_cm'])<.35
    skip=[player]
    floor_skip=skip+[a for a in visible if a!=floor]
    for x in range(50,3600,100):
        for y in range(450,2800,100):
            if 1700<x<2400 and y>2400:
                assert not trace(world,(x,y,z+10),(x,y,z-12),floor_skip),(x,y)
                continue
            check_height(world,x,y,z,floor_skip,floor)

    edges=list(zip(outline,outline[1:]+outline[:1]))
    for a,b in edges:
        dx,dy,length=edge_vectors(a,b)
        for dist in range(12,length,25):
            x,y=a[0]+dist*dx,a[1]+dist*dy
            # Domain-side floor, midpoint overlap and the void beyond it.
            check_height(world,x+10*dy,y-10*dx,z,floor_skip,floor)
            if 25<=dist<=length-25:
                assert not trace(world,(x+25*dy,y-25*dx,z+10),(x+25*dy,y-25*dx,z-12),
                                 floor_skip),(x,y)
            if stage=='floor':
                continue
            wall=names['SM_Mansion_B1_ExteriorWall']
            for h in (-363,-359,-200,-40):
                is_opening=x==3600 and dl<y<dh and h<z+230
                hit=trace(world,(x-10*dy,y+10*dx,h),(x+50*dy,y-50*dx,h),skip+[floor])
                if is_opening and h<z and stage in ('drain','door','stair'):
                    assert hit and hit[9]==names['SM_Mansion_E3_Lining'],(x,y,h,hit)
                else:
                    assert (not hit) if is_opening else (hit and hit[9]==wall),(x,y,h,hit)
                result['joint_probes']+=1
    if stage=='floor':
        return
    wall=names['SM_Mansion_B1_ExteriorWall']
    for i,p in enumerate(outline):
        ax,ay,_=edge_vectors(outline[i-1],p)
        bx,by,_=edge_vectors(p,outline[(i+1)%len(outline)])
        nx,ny=-ay-by,ax+bx
        x,y=p
        for h in range(-350,-24,25):
            joint=trace(world,(x+8*nx,y+8*ny,h),(x-51*nx,y-51*ny,h),skip+[floor])
            assert joint and joint[9]==wall,(x,y,h,joint)
            result['joint_probes']+=1
    result['drain_clear_cm']=dh-dl
    if stage in ('drain','door','stair'):
        audit_culvert(world,names['SM_Mansion_E3_Lining'],player)
    if stage=='door':
        return [names[f'SM_Mansion_WideDoor{name}'] for name in ('Left','Right')]
    if stage!='stair':
        return
    for step in range(9):
        for x,begin,sign,base,mesh in (
            (2687,1370,1,-360,'SM_Pilot_Lower_Flight_1'),
            (2514,1670,-1,-180,'SM_Pilot_Lower_Flight_2')):
            y=begin+sign*(step+.5)*300/9
            check_height(world,x,y,base+(step+1)*18,skip,names[mesh])
    check_height(world,2687,1725,-180,skip,names['SM_Pilot_Lower_TurnLanding'])
    check_height(world,2514,1350,0,skip,names['SM_Mansion_G_ServiceLanding'])
    check_height(world,2514,1240,0,skip,names['SM_Mansion_G_ServiceLanding'])
    result['stair_rise_cm']=360


def e3_datum(x):
    return z-5*max(0,x-3640)/1660


def audit_culvert(world,lining,player):
    skip=[player]
    measured=[]
    for x in range(3650,5101,25):
        h=e3_datum(x)
        for y in (dl+5,1560,dh-5):
            check_height(world,x,y,h,skip,lining)
        centre=(x,1560,h+100)
        a=trace(world,centre,(x,dl-35,h+100),skip)
        b=trace(world,centre,(x,dh+35,h+100),skip)
        roof=trace(world,centre,(x,1560,h+260),skip)
        assert all(hit and hit[9]==lining for hit in (a,b,roof)),x
        width=b[5].y-a[5].y
        height=roof[5].z-h
        assert abs(width-240)<.3 and abs(height-230)<.35,(x,width,height)
        measured.append([width,height])
        result['joint_probes']+=3
    for x in (3621,3639,3641,5111,5150,5210,5290):
        check_height(world,x,1560,e3_datum(x),skip,lining)
    for x in (5120,5220):
        assert not trace(world,(x,1560,e3_datum(x)+100),(x,1560,150),skip),x
    result['culvert']={'min_width_cm':round(min(r[0] for r in measured),2),
                        'min_height_cm':round(min(r[1] for r in measured),2),
                        'sections_checked':len(measured)}


def check_wide_closed(world,player,leaves):
    for y,leaf in zip((1110,1190),leaves):
        hit=trace(world,(2320,y,-255),(2490,y,-255),[player])
        assert hit and hit[9]==leaf,(y,hit)
    result['both_leaves_block']=True


def check_wide_open(world,player):
    width=[]
    for x in (2398,2400,2403,2431):
        for h in (-320,-255,-195):
            middle=(x,1150,h)
            sides=[trace(world,middle,(x,y,h),[player]) for y in (1020,1280)]
            if all(sides):
                width.append(sides[1][5].y-sides[0][5].y)
    assert len(width)>=9 and min(width)>=135,width
    for y in (1120,1150,1180):
        assert not trace(world,(2320,y,-255),(2520,y,-255),[player]),y
    result['door_clear_cm']=round(min(width),2)


if stage=='stair':
    route=[
        ('base approach',2687,1350,-360),('climb first flight',2687,1725,-180),
        ('middle landing',2514,1725,-180),('ground level reached',2514,1254,0),
        ('descend second flight',2514,1725,-180),('middle landing return',2687,1725,-180),
        ('basement regained',2687,1190,-360),
    ]
elif stage=='drain':
    route=[
        ('cross basement threshold',3690,1560,e3_datum(3690)),
        ('reach middle of E3',4330,1560,e3_datum(4330)),
        ('reach open outlet apron',5240,1560,e3_datum(5240)),
        ('return through E3',4430,1560,e3_datum(4430)),
        ('cross threshold back',3490,1560,-360),
        ('return to basement start',3180,1560,-360),
    ]
elif stage=='door':
    route=[
        ('line up west of door',2280,1150,-360),
        ('walk east through the door',2540,1150,-360),
        ('line up for return',2530,1160,-360),
        ('walk west through the door',2240,1150,-360),
    ]
else:
    route=[('walk across the slab',3020,1550,-360),('walk toward the inner corner',2895,1490,-360),
           ('return to the start',3130,1550,-360)]


def tick(delta):
    try:
        world=editor.get_game_world()
        if not world:
            return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<.85:
            return
        p=unreal.GameplayStatics.get_player_character(world,0)
        assert p and p.get_class().get_name()=='EchoTraversalCharacter'
        move=p.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            capsule=p.get_component_by_class(unreal.CapsuleComponent)
            assert capsule.get_scaled_capsule_radius()==42 and capsule.get_scaled_capsule_half_height()==90
            assert move.is_moving_on_ground(),p.get_actor_location()
            leaves=audit(world,p)
            state.update(index=0,time=now,phase='walking')
            if stage=='door':
                state.update(phase='closing',leaves=leaves)
                for leaf in leaves:
                    assert leaf.set_actor_rotation(unreal.Rotator(yaw=90),True)
                return
        if state['phase']=='closing':
            if now-state['time']>.25:
                check_wide_closed(world,p,state['leaves'])
                for leaf,yaw in zip(state['leaves'],(0,180)):
                    assert leaf.set_actor_rotation(unreal.Rotator(yaw=yaw),True)
                state.update(phase='opening',time=now)
            return
        if state['phase']=='opening':
            if now-state['time']>.25:
                check_wide_open(world,p)
                state.update(phase='walking',time=now)
            return
        if state['index']==len(route):
            finish()
            return
        name,x,y,h=route[state['index']]
        here=p.get_actor_location()
        distance=math.hypot(x-here.x,y-here.y)
        foot=here.z-90
        assert foot>=-370 and now-state['time']<5,f'{name} at {here}, expected {(x,y,h)}'
        if distance<7 and abs(foot-h)<7 and move.is_moving_on_ground():
            move.stop_movement_immediately()
            result['reached'].append([name,round(foot,1)])
            state.update(index=state['index']+1,time=now)
        elif distance>.1:
            p.add_movement_input(V((x-here.x)/distance,(y-here.y)/distance,0),
                                 min(.78,max(.2,distance/90)),True)
    except Exception:
        finish(traceback.format_exc())


levels.editor_request_begin_play()
callback=unreal.register_slate_post_tick_callback(tick)
