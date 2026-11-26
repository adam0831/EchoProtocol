"""Five-session test of the real E2 route through the new facade bay."""
import json
import math
from pathlib import Path
import re
import traceback
import unreal

AI=Path(unreal.Paths.project_dir())/'AI'
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
RUN=re.search(r'-DitchCheck=(\d+)',unreal.SystemLibrary.get_command_line())[1]
V=unreal.Vector
result={'run':int(RUN),'surface_probes':0,'roof_contacts':0,'reached':[]}
state={}


def finish(error=None):
    result.update(passed=not error,error=error)
    (AI/f'test_runs/mansion_service_door_{RUN}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[MansionE2QA] {result}')
    unreal.unregister_slate_post_tick_callback(callback)
    LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def cast(world,start,end,ignore=()):
    hit=unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(*start),V(*end),'Pawn',True,list(ignore),unreal.DrawDebugTrace.NONE,True)
    return hit.to_tuple() if hit else None


def ground(world,x,y,ignore):
    hit=cast(world,(x,y,30),(x,y,-95),ignore)
    assert hit,(x,y)
    return hit


def audit(world,player):
    visible=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    parts=[a for a in visible if 'MansionE2Fit' in [str(t) for t in a.tags]]
    assert len(parts)==5,len(parts)
    assert len([a for a in visible if 'MansionDitchCrossing' in [str(t) for t in a.tags]])==4
    models={}
    for a in parts:
        size=a.get_actor_scale3d()
        assert (size.x,size.y,size.z)==(1,1,1)
        mesh=a.get_component_by_class(unreal.StaticMeshComponent).get_editor_property('static_mesh')
        models[mesh.get_name().removeprefix('SM_Mansion_')]=a
    leaves=[models['WideDoorLeft'],models['WideDoorRight']]
    slab=models['E2_Landing']
    bay=models['E2_FacadeBay']
    frame=models['WideDoorFrame']
    for x in range(3412,3913,25):
        for y in (1100,1150,1200):
            hit=ground(world,x,y,[player,frame,*leaves])
            expected=-max(x-3670,0)*8.35/250
            assert hit[9]==slab and abs(hit[5].z-expected)<.6,(x,y,hit[5],expected)
            result['surface_probes']+=1
    for y in (1100,1150,1200):
        sill=ground(world,3587,y,[player,*leaves])
        assert sill[9]==frame and 0<=sill[5].z<=2.1,(y,sill[5])
        result['surface_probes']+=1
    for y in (1090,1120,1150,1180,1210):
        a=ground(world,3918,y,[player])
        b=ground(world,3923,y,[player])
        assert a[9]==slab and isinstance(b[9],unreal.Landscape) and abs(a[5].z-b[5].z)<1.5,(y,a[5],b[5])
        result['surface_probes']+=2
    for x in range(3415,3606,25):
        for y in (998,1301):
            head=cast(world,(x,y,348),(x,y,297),[player])
            assert head and head[9]==bay and abs(head[5].z-325)<.3,(x,y,head)
            result['roof_contacts']+=1
    starts=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.PlayerStart)
    names={str(a.get_editor_property('player_start_tag')):a for a in starts}
    assert set(names)=={'Lobby','E2'},list(names)
    pos=names['E2'].get_actor_location()
    assert (pos-V(4100,1150,75)).length()<.01,pos
    assert abs(pos.z-90-ground(world,pos.x,pos.y,[player])[5].z)<4,pos
    points=[(4100,1150),(3930,1150),(3830,1150),(3660,1150),(3520,1150),(3330,1150)]
    route=[(x,y,ground(world,x,y,[player,*leaves])[5].z) for x,y in points]
    return leaves,route


def check_closed(world,p,leaves):
    for y,leaf in zip((1110,1190),leaves):
        hit=cast(world,(3700,y,106),(3510,y,106),[p])
        assert hit and hit[9]==leaf,(y,hit)
    result['both_leaves_block']=True


def check_open(world,p):
    values=[]
    for x in (3598,3600,3603,3569):
        for z in (40,105,165):
            a,b=(cast(world,(x,1150,z),(x,y,z),[p]) for y in (1020,1280))
            if a and b:
                values.append(b[5].y-a[5].y)
    assert len(values)>=9 and min(values)>=135,values
    result['door_clear_cm']=round(min(values),2)


def tick(delta):
    try:
        world=EDITOR.get_game_world()
        if not world:
            return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<.8:
            return
        p=unreal.GameplayStatics.get_player_character(world,0)
        assert p and p.get_class().get_name()=='EchoTraversalCharacter'
        movement=p.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            cap=p.get_component_by_class(unreal.CapsuleComponent)
            assert cap.get_scaled_capsule_radius()==42 and cap.get_scaled_capsule_half_height()==90
            leaves,route=audit(world,p)
            for leaf in leaves:
                assert leaf.set_actor_rotation(unreal.Rotator(yaw=90),True)
            state.update(leaves=leaves,route=route+list(reversed(route[:-1])),phase='closing',at=now,index=0)
            return
        if state['phase']=='closing':
            if now-state['at']>.24:
                check_closed(world,p,state['leaves'])
                for leaf,yaw in zip(state['leaves'],(180,0)):
                    assert leaf.set_actor_rotation(unreal.Rotator(yaw=yaw),True)
                state.update(phase='opening',at=now)
            return
        if state['phase']=='opening':
            if now-state['at']>.24:
                check_open(world,p)
                loc=state['route'][0]
                p.set_actor_location(V(loc[0],loc[1],loc[2]+93),False,True)
                state.update(phase='walking',at=now)
            return
        if state['index']==len(state['route']):
            finish()
            return
        x,y,z=state['route'][state['index']]
        loc=p.get_actor_location()
        distance=math.hypot(x-loc.x,y-loc.y)
        assert now-state['at']<5,(loc,(x,y,z))
        if distance<8 and abs(loc.z-90-z)<7 and movement.is_moving_on_ground():
            movement.stop_movement_immediately()
            result['reached'].append([x,y,round(loc.z-90,1)])
            state.update(index=state['index']+1,at=now)
        elif distance>.1:
            p.add_movement_input(V((x-loc.x)/distance,(y-loc.y)/distance,0),min(.8,max(.19,distance/85)),True)
    except Exception:
        finish(traceback.format_exc())


LEVELS.editor_request_begin_play()
callback=unreal.register_slate_post_tick_callback(tick)
