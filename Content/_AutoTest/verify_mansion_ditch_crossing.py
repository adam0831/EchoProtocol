"""Verify water passage, bedding and the nearby footpath in the Landscape review map."""
import json
import math
from pathlib import Path
import re
import traceback
import unreal

AI=Path(unreal.Paths.project_dir())/'AI'
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
cmd=unreal.SystemLibrary.get_command_line()
run=re.search(r'-DitchCheck=(\d+)',cmd)[1]
plan=json.loads((AI/'mansion_ditch_outlet.json').read_text(encoding='utf-8'))
fit=json.loads((AI/'mansion_ditch_crossing_fit.json').read_text(encoding='utf-8'))
V=unreal.Vector
result={'run':int(run),'bed_probes':0,'cradle_probes':0,'pipe_probes':0,'reached':[]}
state={}


def finish(error=None):
    result.update(passed=not error,error=error)
    (AI/f'test_runs/mansion_ditch_crossing_{run}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[DitchCrossingQA] {result}')
    unreal.unregister_slate_post_tick_callback(callback)
    levels.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def cast(world,start,end,ignored=()):
    hit=unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(*start),V(*end),'Pawn',True,list(ignored),unreal.DrawDebugTrace.NONE,True)
    return hit.to_tuple() if hit else None


def landscape_height(world,x,y,skip):
    hit=cast(world,(x,y,120),(x,y,-680),skip)
    assert hit and isinstance(hit[9],unreal.Landscape),(x,y,hit)
    return hit[5].z


def audit(world,player):
    all_parts=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    parts=[a for a in all_parts if 'MansionDitchCrossing' in [str(t) for t in a.tags]]
    pipes=[a for a in parts if 'WaterPipe' in [str(t) for t in a.tags]]
    assert len(parts)==4 and len(pipes)==3,(len(parts),len(pipes))
    for a in parts:
        scale=a.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1,1,1),a.get_name()
    field_skip=[player,*parts]
    for point in plan['bed']:
        x,y=point['xy']
        floor=cast(world,(x,y,120),(x,y,-680),field_skip)
        assert floor,('Missing channel bed',x,y)
        surface=floor[9]
        if not isinstance(surface,unreal.Landscape):
            assert isinstance(surface,unreal.StaticMeshActor) and surface.static_mesh_component.static_mesh.get_name()=='SM_Mansion_E3_Lining',(
                'Unexpected piece in the channel',x,y,surface)
            # Authored apron footprint from the culvert fit, including its
            # north shoulder before the open Landscape channel takes over.
            assert 5110<=x<=5300 and 1410<=y<=1750,('Culvert apron extends past its fitted footprint',x,y)
            below=landscape_height(world,x,y,[*field_skip,surface])
            assert floor[5].z-32<=below<=floor[5].z+1,('Culvert apron is unsupported or buried',x,y,below,floor[5].z)
        h=floor[5].z
        assert abs(h-point['bed_z'])<5,(x,y,h,point['bed_z'])
        result['bed_probes']+=1
    sections=fit['pieces']
    for a,b in zip(sections,sections[1:]):
        assert math.dist(a['end_cm'],b['start_cm'])<.01,(a,b)
    start=sections[0]['start_cm']
    end=sections[-1]['end_cm']
    assert abs(math.dist(start,end)-379.24)<.1
    gradient=(end[2]-start[2])/(end[0]-start[0])
    assert abs(gradient-.02)<.0001,gradient
    for height in (-11.5,0,12):
        first=(start[0]+2,start[1],start[2]+height)
        last=(end[0]-2,end[1],end[2]+height)
        assert not cast(world,first,last,[player]),(height,first,last)
        result['pipe_probes']+=1
    for x in range(4800,5151,10):
        invert=-389.24+(x-4800)*.02
        support=cast(world,(x,2360,invert+6),(x,2360,invert-10),[player,*pipes])
        assert support,(x,invert)
        delta=support[5].z-invert
        assert -1.15<=delta<=1.25,(x,delta,support[9].get_name())
        lining=cast(world,(x,2360,invert+10),(x,2360,invert-8),
                    [player,*[a for a in parts if a not in pipes],
                     *unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Landscape)])
        assert lining and lining[9] in pipes and abs(lining[5].z-invert)<1.,(x,invert,lining)
        result['cradle_probes']+=1
    route=[(5640,1475),(5450,1230),(5130,1010),(4830,1050),(4550,1075)]
    waypoints=[]
    for x,y in route:
        surface=cast(world,(x,y,120),(x,y,-680),[player])
        assert surface,('Missing footpath surface',x,y)
        actor=surface[9]
        top=surface[5].z
        if not isinstance(actor,unreal.Landscape):
            assert isinstance(actor,unreal.StaticMeshActor) and actor.static_mesh_component.static_mesh.get_name()=='SM_Mansion_ServiceFootpath',(
                'Unexpected piece on the walking route',x,y,actor)
            base=landscape_height(world,x,y,[player,actor])
            assert -1.<=top-base<19.,('The 19 cm path slab is floating or buried',x,y,base,top)
            result['paving_contacts']=result.get('paving_contacts',0)+1
        waypoints.append((x,y,top))
    return waypoints


def tick(delta):
    try:
        world=editor.get_game_world()
        if not world:
            return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<.8:
            return
        p=unreal.GameplayStatics.get_player_character(world,0)
        assert p and p.get_class().get_name()=='EchoTraversalCharacter'
        move=p.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            cap=p.get_component_by_class(unreal.CapsuleComponent)
            assert cap.get_scaled_capsule_radius()==42 and cap.get_scaled_capsule_half_height()==90
            route=audit(world,p)
            state.update(route=route+list(reversed(route[:-1])),index=0,at=now)
            x,y,z=route[0]
            p.set_actor_location(V(x,y,z+93),False,True)
            return
        if state['index']==len(state['route']):
            finish()
            return
        x,y,h=state['route'][state['index']]
        loc=p.get_actor_location()
        distance=math.hypot(x-loc.x,y-loc.y)
        assert now-state['at']<5,(loc,(x,y,h))
        if distance<10 and abs(loc.z-90-h)<7 and move.is_moving_on_ground():
            move.stop_movement_immediately()
            result['reached'].append([x,y,round(loc.z-90,1)])
            state.update(index=state['index']+1,at=now)
        elif distance>.1:
            p.add_movement_input(V((x-loc.x)/distance,(y-loc.y)/distance,0),min(.8,max(.17,distance/85)),True)
    except Exception:
        finish(traceback.format_exc())


levels.editor_request_begin_play()
callback=unreal.register_slate_post_tick_callback(tick)
