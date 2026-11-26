"""Exercise each Echo stair and ladder and log AI MoveTo and physical traversal separately."""
import json
from pathlib import Path
import unreal
ed=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
lv=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
root=Path(unreal.Paths.project_dir())
assert ed.get_editor_world().get_name()=="L_EchoProtocol_Facility"
lv.editor_request_begin_play()
V=unreal.Vector
routes=[]
for floor,z in (("Basement",-400),("Ground",0),("L2",400),("L3",800)):
    reverse=floor in ("Ground","L3")
    for label,x,y in (("Main",300,375),("Emergency",300,2635),("Fire escape",1752,3355)):
        if label=="Fire escape" and floor=="Basement": continue
        y+=174 if reverse else 0
        start=(x+685 if reverse else x-68,y,z)
        end=(x-68 if reverse else x+685,y,z+400)
        routes.append((f"{floor} {label} up",start,end,None))
        routes.append((f"{floor} {label} down",end,start,None))
routes.extend([
  ("Front entry", (2430,-640,0),(2430,330,0),None),
  ("Loading entry", (5550,1450,0),(4370,1450,0),None),
  ("Storm entry", (-2300,1500,-400),(190,1500,-400),None),
  ("Storm extraction", (190,1500,-400),(-2300,1500,-400),None),
  ("Roof helipad extraction", (260,1450,1200),(1350,1500,1200),None),
  ("Fire escape discharge", (2070,3530,0),(2070,4080,0),None),
  ("Elevator pit extraction", (3860,2620,-400),(4225,2580,-400),None),
  ("Elevator ladder up", (4225,2510,-400),(3980,2605,400),"Elevator maintenance ladder"),
  ("Elevator ladder down", (3980,2605,400),(4225,2510,-400),"Elevator maintenance ladder"),
  ("Roof ladder up", (4930,2290,800),(4670,2200,1320),"Roof service ladder"),
  ("Roof ladder down", (4670,2200,1320),(4930,2290,800),"Roof service ladder"),
])
state=dict(age=0.0,index=0,active=False,results=[])
def vector(vals):return V(*vals)
def finish():
    unreal.unregister_slate_post_tick_callback(h)
    (root/"AI/echo_traversal_routes.json").write_text(json.dumps(state["results"],indent=2)+"\n",encoding="utf-8")
    unreal.log(f"[EchoRoutes] Physical reached {sum(r['reached'] for r in state['results'])}/{len(state['results'])}")
    lv.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()

def tick(dt):
    try:
        world=ed.get_game_world()
        if not world:return
        player=unreal.GameplayStatics.get_player_character(world,0)
        if not player:return
        state["age"]+=dt
        if "pawn" not in state:
            if state["age"]<1:return
            mode=unreal.GameplayStatics.get_game_mode(world)
            pawn=mode.spawn_route_pawn(V(500,-600,300))
            state["mode"]=mode
            controller=pawn.get_controller()
            state.update(pawn=pawn,controller=controller,age=0)
        if state["index"]==len(routes):
            finish()
            return
        pawn=state["pawn"]
        ai=state["controller"]
        name,start,end,ladder=routes[state["index"]]
        goal=vector(end)
        movement=pawn.get_component_by_class(unreal.CharacterMovementComponent)
        if not state["active"]:
            ai.stop_movement()
            pawn.set_traversal_input(0,0)
            pawn.set_actor_location(vector(start)+V(0,0,92),False,True)
            movement.stop_movement_immediately()
            movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
            state.update(active=True,age=0,ai_status=None,attached=False)
            if ladder:
                cls=unreal.load_class(None,"/Script/Faultline.EchoLadder")
                anchor=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(world,cls) if a.get_actor_label()==ladder)
                facing=anchor.get_editor_property("facing")
                turn=unreal.MathLibrary.make_rot_from_x(facing)
                ai.set_control_rotation(turn)
                pawn.set_actor_rotation(turn,False)
                state["attached"]=pawn.attach_ladder(anchor)
                if state["attached"]:pawn.set_traversal_input(1 if end[2]>start[2] else -1,0)
            else:
                response=state["mode"].request_route_move(pawn,goal+V(0,0,12))
                state["ai_status"]=str(response)
            return
        position=pawn.get_actor_location()-V(0,0,90)
        reached=(position-goal).length()<62 and not pawn.is_climbing()
        if not reached and not ladder and (state["age"]>(0.4 if name=="Front entry" else 1.5) or "FAILED" in str(state["ai_status"]).upper()):
            ai.stop_movement()
            delta=goal-position
            planar=V(delta.x,delta.y,0)
            if planar.length()>9:pawn.add_movement_input(planar/planar.length(),1,True)
        if state["age"]>=(8 if "Storm" in name else 4.5) or reached:
            row=dict(route=name,reached=reached,ai_request=state["ai_status"],ladder_attached=state["attached"],
                     end_measured_cm=[position.x,position.y,position.z])
            state["results"].append(row)
            unreal.log(f"[EchoRoutes] {row}")
            state["index"]+=1
            state["active"]=False
    except Exception as ex:
        state["results"].append(dict(route="harness error",reached=False,error=repr(ex)))
        finish()

h=unreal.register_slate_post_tick_callback(tick)
