"""Walk the quiet route in PIE and check navigation from all three entries."""
from pathlib import Path
import json
import unreal

levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert levels.load_level("/Game/Maps/L_EchoProtocol_Facility")
hooks=json.loads((Path(unreal.Paths.project_dir())/"Layouts/facility_hooks.json").read_text())
levels.editor_request_begin_play()
# Landings are extended past the final tread so the pawn can clear the rail before turning.
route=[
    (195,1500,-400),(195,375,-400),(990,375,0),
    (990,549,0),(205,549,400),(205,375,400),(990,375,800),
    (945,1500,800),(3700,1500,800),(3700,2500,860),
    (3700,1500,800),(945,1500,800),(990,549,800),(205,549,1200),
    (205,1500,1200),(1350,1500,1200),
]
state={"wait":0,"elapsed":0,"step":0,"begun":False}
def tick(dt):
    try:
        world=editor.get_game_world()
        if not world:
            return
        pawn=unreal.GameplayStatics.get_player_character(world,0)
        if not pawn:
            return
        if not state["begun"]:
            state["wait"]+=dt
            if state["wait"]<4:
                return
            nav_class=unreal.load_class(None,"/Script/NavigationSystem.RecastNavMesh")
            nav_data=unreal.GameplayStatics.get_all_actors_of_class(world,nav_class)
            unreal.log(f"[EchoQA] Registered navigation actors: {len(nav_data)}")
            if nav_data:
                for key,start in (("Lobby",(2430,-800,20)),("Loading",(5510,1450,20)),("Drain",(-2300,1500,-380))):
                    for row in hooks:
                        if not any(t.startswith(("Objective:","Extraction:")) for t in row["tags"]):
                            continue
                        x,y,z=row["position_cm"]
                        path=unreal.NavigationSystemV1.find_path_to_location_synchronously(
                            pawn,unreal.Vector(*start),unreal.Vector(x,y,z+20),nav_data[0])
                        status=bool(path and path.is_valid() and not path.is_partial())
                        unreal.log(f"[EchoQA] Nav {key} -> {row['name']}: {status}")
            pawn.set_actor_location(unreal.Vector(-2300,1500,-302),False,True)
            movement=pawn.get_component_by_class(unreal.CharacterMovementComponent)
            movement.set_editor_property("max_walk_speed", 500)
            state["begun"]=True
            return
        state["elapsed"]+=dt
        pos=pawn.get_actor_location()
        x,y,z=route[state["step"]]
        delta=unreal.Vector(x-pos.x,y-pos.y,0)
        assert state["elapsed"] < 50, (state["step"],pos)
        if delta.length()<26 and abs(pos.z-z-98)<38:
            unreal.log(f"[EchoQA] Leg {state['step']+1} {state['elapsed']:.2f}s {pos}")
            state["step"]+=1
            if state["step"]==len(route):
                unreal.log(f"[EchoQA] Flash route {'PASS' if state['elapsed']<40 else 'FAIL'} {state['elapsed']:.2f}s at 500 cm/s")
                unreal.unregister_slate_post_tick_callback(handle)
                levels.editor_request_end_play()
            return
        if delta.length()>1:
            pawn.add_movement_input(delta/delta.length(),1,True)
    except Exception as exc:
        unreal.log_error(f"[EchoQA] FAIL {exc!r}")
        unreal.unregister_slate_post_tick_callback(handle)
        levels.editor_request_end_play()

handle=unreal.register_slate_post_tick_callback(tick)
