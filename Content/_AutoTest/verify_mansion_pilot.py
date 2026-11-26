"""Verify the pilot's seams and walk both stairs both ways with the real pawn."""
import json
import math
from pathlib import Path
import re
import traceback
import unreal

AI=Path(unreal.Paths.project_dir())/'AI'
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V=unreal.Vector
RUN=re.search(r'-PilotCheck=(\d+)',unreal.SystemLibrary.get_command_line())[1]
output={'run':int(RUN),'joints':0,'stairs':[],'door_passes':0}
state={}


def finish(error=None):
    outcome='PASS' if error is None else 'FAIL'
    output.update(passed=not error,error=error)
    (AI/f'test_runs/mansion_pilot_{RUN}.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[MansionPilotQA] {outcome} run {RUN}: {output}')
    if 'callback' in globals():
        unreal.unregister_slate_post_tick_callback(callback)
        LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def trace(world, start, end, ignored=()):
    return unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(*start),V(*end),'Pawn',True,list(ignored),unreal.DrawDebugTrace.NONE,True)


def require_hit(world,start,end,label,ignored=()):
    hit=trace(world,start,end,ignored)
    assert hit, f'{label} gap from {start} to {end}'
    return hit.to_tuple()


def audit(world,player):
    actors=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    actors=[actor for actor in actors if 'MansionPilot' in [str(t) for t in actor.tags]]
    assert len(actors)>=35, len(actors)
    for actor in actors:
        scale=actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1,1,1),actor.get_name()
        c=actor.get_component_by_class(unreal.StaticMeshComponent)
        mesh=c.get_editor_property('static_mesh')
        assert mesh.get_num_triangles(0)>12, mesh.get_name()
        assert all(c.get_material(i) and c.get_material(i).get_name() not in ('WorldGridMaterial','DefaultMaterial')
                   for i in range(c.get_num_materials())),mesh.get_name()
    output['unit_scale_meshes']=len(actors)
    for lo,hi in ((-360,0),(0,380),(380,740)):
        for z in (lo+1,hi-26):
            for x in range(12,852,25):
                require_hit(world,(x,12,z),(x,-42,z),'South joint',[player])
                require_hit(world,(x,668,z),(x,722,z),'North joint',[player])
                output['joints']+=2
            for y in range(12,668,25):
                require_hit(world,(12,y,z),(-42,y,z),'West joint',[player])
                require_hit(world,(848,y,z),(907,y,z),'East joint',[player])
                output['joints']+=2
        for z in range(lo+10,hi-26,25):
            for x,y,sx,sy in ((0,0,-1,-1),(860,0,1,-1),(860,680,1,1),(0,680,-1,1)):
                require_hit(world,(x-sx*8,y-sy*8,z),(x+sx*30,y+sy*30,z),'Corner seam',[player])
                output['joints']+=1
    for z in (1,354):
        for x in (15,40,65,90,115,225,250,275,300,325,350,375):
            require_hit(world,(x,365,z),(x,422,z),'Partition seam',[player])
            output['joints']+=1
    for x in (82,278):
        for z in range(45,259,25):
            require_hit(world,(x,12,z),(x,-42,z),'Window jamb',[player])
            output['joints']+=1
    for x in range(96,275,25):
        for z in (42,258):
            require_hit(world,(x,12,z),(x,-42,z),'Window sill or head',[player])
            output['joints']+=1
    glass=require_hit(world,(149,12,150),(149,-42,150),'Glazing',[player])
    assert 'WindowCenteredLarge' in glass[10].get_editor_property('static_mesh').get_name(),glass
    output['glazing_blocks_pawn']=True
    for x in range(440,841,100):
        for y in range(-655,-54,100):
            terrace=require_hit(world,(x,y,20),(x,y,-5),'Terrace surface',[player])
            assert abs(terrace[5].z+1)<.6,(x,y,terrace[5])
            footer=require_hit(world,(x,y,-400),(x,y,-330),'Terrace foundation',[player])
            assert abs(footer[5].z+385)<.6,(x,y,footer[5])
            output['joints']+=2
    door_parts={}
    for actor in actors:
        tags=[str(tag) for tag in actor.tags]
        for part in ('Frame','Leaf','Hardware'):
            if 'Door' in tags and part in tags:
                door_parts[part]=actor
    assert set(door_parts)=={'Frame','Leaf','Hardware'}
    parts=[door_parts[k] for k in ('Leaf','Hardware')]
    for part in parts:
        assert part.get_actor_rotation().yaw > 90
        part.get_component_by_class(unreal.StaticMeshComponent).set_mobility(unreal.ComponentMobility.MOVABLE)
        assert part.set_actor_rotation(unreal.Rotator(yaw=0),True)
    return parts


def audit_closed_door(world,player,parts):
    door_hit=require_hit(world,(170,350,110),(170,428,110),'Closed door',[player])
    assert door_hit[9]==parts[0],door_hit
    b=parts[0].get_actor_bounds(False)
    output['closed_door_center']=[round(i,2) for i in (b[0].x,b[0].y,b[0].z)]
    for part in parts:
        assert part.set_actor_rotation(unreal.Rotator(yaw=110),True)


def audit_open_door(world,player):
    assert not trace(world,(170,350,110),(170,428,110),[player]), 'Open aperture stays blocked'
    output['door_states']=['closed blocks','open center free']

    for base,rise,steps in ((-360,360,20),(0,380,22)):
        for step in range(steps//2-1):
            for y,boundary,sign,level in ((113,400,1,base),(286,700,-1,base+rise/2)):
                x=boundary+sign*(step+.5)*300/(steps//2-1)
                expected=level+(step+1)*rise/steps
                hit=require_hit(world,(x,y,expected+15),(x,y,expected-8),'Tread top',[player])
                assert abs(hit[5].z-expected)<1,(x,y,expected,hit[5])
                output['joints']+=1
        for x,y,z in ((399,286,base+rise),(730,113,base+rise/2),(730,286,base+rise/2),(398,113,base)):
            hit=require_hit(world,(x,y,z+12),(x,y,z-10),'Landing',[player])
            assert abs(hit[5].z-z)<.6,(x,y,z,hit[5])
            output['joints']+=1


route = [
    ('door lineup',170,310,0),('door out',170,450,0),('door back',170,310,0),
    ('upper start',350,113,0),('upper turn one',755,113,190),('upper turn two',755,286,190),
    ('upper reached',320,286,380),('upper turn down one',755,286,190),
    ('upper turn down two',755,113,190),('ground from upper',320,113,0),
    ('lower start',350,286,0),('lower turn down one',755,286,-180),
    ('lower turn down two',755,113,-180),('basement reached',320,113,-360),
    ('lower turn up one',755,113,-180),('lower turn up two',755,286,-180),
    ('ground from basement',320,286,0),
]


def tick(delta):
    try:
        world=EDITOR.get_game_world()
        if not world:
            return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<.7:
            return
        player=unreal.GameplayStatics.get_player_character(world,0)
        assert player and player.get_class().get_name()=='EchoTraversalCharacter'
        capsule=player.get_component_by_class(unreal.CapsuleComponent)
        movement=player.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            assert capsule.get_scaled_capsule_half_height()==90 and capsule.get_scaled_capsule_radius()==42
            assert movement.is_moving_on_ground(), player.get_actor_location()
            parts=audit(world,player)
            state.update(index=0,at=now,path=[],door_parts=parts,phase='closing')
            return
        if state['phase']=='closing' and now-state['at']>.22:
            audit_closed_door(world,player,state['door_parts'])
            state.update(at=now,phase='opening')
            return
        if state['phase']=='opening' and now-state['at']>.22:
            audit_open_door(world,player)
            state.update(at=now,phase='walking')
            return
        if state['phase']!='walking':
            return
        if state['index']==len(route):
            output['reached']=state['path']
            finish()
            return
        label,x,y,z=route[state['index']]
        here=player.get_actor_location()
        horizontal=math.hypot(x-here.x,y-here.y)
        feet=here.z-90
        assert feet>=-374, f'Fell below pilot at {here}'
        assert now-state['at']<5, f'Stuck at {label}: current {here}; target {(x,y,z)}'
        if horizontal<8 and abs(feet-z)<7 and movement.is_moving_on_ground():
            movement.stop_movement_immediately()
            state['path'].append([label,round(feet,1)])
            state.update(index=state['index']+1,at=now)
            if label in ('door out','door back'):
                output['door_passes']+=1
            if label in ('upper reached','ground from upper','basement reached','ground from basement'):
                output['stairs'].append(label)
        elif horizontal>.15:
            travel=V((x-here.x)/horizontal,(y-here.y)/horizontal,0)
            player.add_movement_input(travel,min(.85,max(.15,horizontal/85)),True)
    except Exception:
        finish(traceback.format_exc())


LEVELS.editor_request_begin_play()
callback=unreal.register_slate_post_tick_callback(tick)
