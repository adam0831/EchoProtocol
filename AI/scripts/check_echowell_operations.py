"""Exercise the rebuilt map using the real Windows player and runtime NavMesh."""
import json
import math
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir())
plans=json.loads((ROOT/'docs/floorplans/echowell_plan.json').read_text(encoding='utf-8'))['plans']
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert editor.get_editor_world().get_name()=='L_EchoProtocol_Operations'
V=unreal.Vector
routes=[]
for i,base in enumerate((-400,0,400,800)):
    reverse=i%2==1
    for name,x,y in (('West stair',300,375),('East stair',3100,2635),('Fire escape',1752,3355)):
        if base==-400 and name=='Fire escape': continue
        y+=174 if reverse else 0
        low=(x+(685 if reverse else -68),y,base)
        high=(x+(-68 if reverse else 685),y,base+400)
        routes.extend([(f'{name} {base} up',low,high,None),(f'{name} {base} down',high,low,None)])
routes.extend([
    ('Lobby Front',(2430,-520,0),(2430,650,0),None),
    ('Freight Dock',(5520,950,0),(4450,950,0),None),
    ('Receiving to staging',(4450,950,0),(3690,960,0),None),
    ('Drain Entry',(-2300,1500,-400),(240,1500,-400),None),
    ('Drain Escape',(240,1500,-400),(-2300,1500,-400),None),
    ('Roof Extraction',(350,790,1200),(1350,1500,1200),None),
    ('Fire Escape Discharge',(2070,3530,0),(2070,4080,0),None),
    ('West Fire Stair Discharge',(205,240,0),(205,-225,0),None),
    ('East Fire Stair Discharge',(3550,3090,0),(3550,3460,0),None),
    ('Server Hall',(1560,1810,800),(750,1810,818),None),
    ('Secure Room',(2950,1500,400),(2950,810,400),None),
    ('L2 Service Passage',(2770,1850,400),(2770,2580,400),None),
    ('L2 Restrooms',(2770,2580,400),(2320,2580,400),None),
    ('L2 Plumbing and IT',(2770,2950,400),(2320,2950,400),None),
    ('Elevator Ladder Up',(4225,2510,-400),(3980,2605,400),'Elevator maintenance ladder'),
    ('Elevator Ladder Down',(3980,2605,400),(4225,2510,-400),'Elevator maintenance ladder'),
    ('Roof Ladder Up',(4930,2290,800),(4670,2200,1320),'Roof service ladder'),
    ('Roof Ladder Down',(4670,2200,1320),(4930,2290,800),'Roof service ladder'),
])

state={'elapsed':0.0,'index':0,'route_age':0.0,'active':False,'rooms':[],'routes':[],'contact_flags':[],'runtime':{}}
placements=json.loads((ROOT/'AI/echowell_build.json').read_text(encoding='utf-8'))['placements']
levels.editor_request_begin_play()


def room_checks(world,nav):
    for floor in ('B1','Ground','L2','L3'):
        plan=plans[floor];z=plan['z']
        start=V(1210,1505,z+10)
        for room in plan['rooms']:
            x0,y0,x1,y1=room['rect']
            candidates=((.5,.5),(.3,.3),(.7,.65),(.3,.7),(.64,.34))
            proven=None
            for dx,dy in candidates:
                x,y=x0+(x1-x0)*dx,y0+(y1-y0)*dy
                point=V(x,y,z+8+(18 if floor=='L3' and room['key']=='server' else 0))
                projected=unreal.NavigationSystemV1.project_point_to_navigation(world,point,nav,None,V(55,55,50))
                if not projected or not (x0<projected.x<x1 and y0<projected.y<y1) or abs(projected.z-z)>30: continue
                path=unreal.NavigationSystemV1.find_path_to_location_synchronously(world,start,projected,nav)
                if path and path.is_valid() and not path.is_partial():
                    proven=[round(projected.x,1),round(projected.y,1),round(projected.z,1)]
                    break
            row=dict(floor=floor,room=room['title'],reachable=bool(proven),target_cm=proven)
            state['rooms'].append(row)
            if not proven: unreal.log_warning(f'[EchowellQA] Room path unavailable {floor} {room["title"]}')


def contact(world):
    count=0
    actors=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    grouped={}
    for a in actors: grouped.setdefault(a.get_actor_label(),[]).append(a)
    for record in placements:
        choices=grouped.get(record['label'],[])
        where=V(*record['position_cm'])
        if not choices:
            state['contact_flags'].append(dict(item=record['label'],coordinate=record['position_cm'],reason='placed actor unavailable'))
            continue
        a=min(choices,key=lambda a:(a.get_actor_location()-where).length())
        c=a.get_component_by_class(unreal.StaticMeshComponent)
        if c.get_collision_enabled()==unreal.CollisionEnabled.NO_COLLISION:
            state['contact_flags'].append(dict(item=record['label'],coordinate=record['position_cm'],reason='collision disabled'))
            continue
        ceiling=record['key']=='fluorescent'
        direction=1 if ceiling else -1
        if 'wall_normal' in record:
            normal=V(*record['wall_normal'])
            tangent=V(0,1,0) if normal.x else V(1,0,0)
            dx,dz=record.get('wall_extent_cm',(4,6))
            probes=[(where+tangent*u+V(0,0,v)+normal,where+tangent*u+V(0,0,v)-normal)
                    for u,v in ((0,0),(dx,dz),(-dx,-dz),(dx,-dz),(-dx,dz))]
        else:
            probes=[(where+V(dx,dy,-2*direction),where+V(dx,dy,2*direction))
                    for dx,dy in ((0,0),(5,0),(-5,0),(0,5),(0,-5))]
        flags=[unreal.SystemLibrary.line_trace_single_by_profile(world,start,end,'Pawn',False,[a],unreal.DrawDebugTrace.NONE,True)
               for start,end in probes]
        count+=1
        if not (all(flags) if 'wall_normal' in record else any(flags)):
            state['contact_flags'].append(dict(item=record['label'],coordinate=record['position_cm'],room=record['room'],reason='missing expected support at the contact surface'))
    state['runtime']['provider_contacts_checked']=count


def finish():
    unreal.unregister_slate_post_tick_callback(handle)
    state.pop('character',None);state.pop('mode',None)
    (ROOT/'AI/echowell_playtest.json').write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
    unreal.log(f"[EchowellQA] {sum(r['reached'] for r in state['routes'])}/{len(routes)} physical routes, {sum(r['reachable'] for r in state['rooms'])}/{len(state['rooms'])} rooms linked, {len(state['contact_flags'])} provider contact flags")
    levels.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(dt):
    try:
        world=editor.get_game_world()
        if not world: return
        state['elapsed']+=dt
        if 'character' not in state:
            if state['elapsed']<6: return
            player=unreal.GameplayStatics.get_player_character(world,0)
            assert player and player.get_class().get_name()=='EchoTraversalCharacter'
            capsule=player.get_component_by_class(unreal.CapsuleComponent)
            p=player.get_actor_location()
            state['runtime'].update(pawn=player.get_class().get_name(),radius=capsule.get_scaled_capsule_radius(),
                                    height=capsule.get_scaled_capsule_half_height()*2,player_start=[p.x,p.y,p.z])
            mode=unreal.GameplayStatics.get_game_mode(world)
            nav=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.RecastNavMesh))
            room_checks(world,nav)
            contact(world)
            state['mode']=mode
            state['character']=mode.spawn_route_pawn(V(2430,-650,103))
            assert state['character']
            return
        if state['index']>=len(routes): finish();return
        character=state['character']
        name,start,goal,ladder=routes[state['index']]
        ai=character.get_controller() if unreal.SystemLibrary.is_valid(character) else None
        if not ai:
            state['routes'].append(dict(route=name,reached=False,method='fallen',navigation=None,target=goal,end=None))
            unreal.log_warning(f'[EchowellQA] Lost the probe while testing {name} at {start}')
            state['character']=state['mode'].spawn_route_pawn(V(2430,-650,103))
            state['index']+=1;state['active']=False
            return
        movement=character.get_component_by_class(unreal.CharacterMovementComponent)
        goal=V(*goal)
        if not state['active']:
            ai.stop_movement();character.set_traversal_input(0,0)
            character.set_actor_location(V(*start)+V(0,0,92),False,True)
            movement.stop_movement_immediately()
            movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
            state.update(active=True,route_age=0,method='ladder' if ladder else 'nav',requested=None)
            if ladder:
                cls=unreal.load_class(None,'/Script/Faultline.EchoLadder')
                obj=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world,cls) if a.get_actor_label()==ladder)
                facing=unreal.MathLibrary.make_rot_from_x(obj.get_editor_property('facing'))
                ai.set_control_rotation(facing);character.set_actor_rotation(facing,False)
                attached=character.attach_ladder(obj)
                if attached: character.set_traversal_input(1 if goal.z>start[2] else -1,0)
                state['requested']='Attached' if attached else 'Attach failed'
            else: state['requested']=str(state['mode'].request_route_move(character,goal+V(0,0,10)))
            return
        state['route_age']+=dt
        feet=character.get_actor_location()-V(0,0,90)
        reached=(feet-goal).length()<65 and not character.is_climbing()
        if not reached and not ladder and (state['route_age']>2.0 or state['requested']=='Failed'):
            ai.stop_movement();state['method']='direct'
            direction=V(goal.x-feet.x,goal.y-feet.y,0)
            if direction.length()>5: character.add_movement_input(direction/direction.length(),1,True)
        if reached or state['route_age']>9 or state['requested']=='Attach failed':
            record=dict(route=name,reached=reached,method=state['method'],navigation=state['requested'],
                        target=[goal.x,goal.y,goal.z],end=[feet.x,feet.y,feet.z])
            state['routes'].append(record)
            unreal.log(f'[EchowellQA] {record}')
            state['index']+=1;state['active']=False
    except Exception as exc:
        state['error']=repr(exc)
        unreal.log_error(f'[EchowellQA] {state["error"]}')
        finish()


handle=unreal.register_slate_post_tick_callback(tick)
