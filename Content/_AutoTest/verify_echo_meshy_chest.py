"""Five independent player sessions check the saved chest and library walkway."""
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
RECEIPT = ROOT / "AI/test_runs/echo_game_meshy_chest.json"
SHOT = ROOT / "AI/references/meshy-treasure-chest/player.png"
V = unreal.Vector
STATE = {}
RUNS = []
RESTART = False


def finish(error=None):
    RECEIPT.write_text(json.dumps(dict(passed=error is None,runs=RUNS,error=error),indent=2)+"\n",encoding="utf8")
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def key(world,controller,name,down):
    unreal.SystemLibrary.execute_console_command(world,f'Input.{"+" if down else "-"}key {name}',controller)


def checks(world,pawn,actor):
    component=actor.static_mesh_component
    mesh=component.static_mesh
    assert mesh.get_num_triangles(0)==976
    assert component.get_material(0).get_name()=="MI_Meshy_TreasureChest"
    assert str(component.get_collision_profile_name())=="BlockAll"
    scale=actor.get_actor_scale3d()
    assert all(abs(v-1)<.001 for v in (scale.x,scale.y,scale.z)),scale
    p=actor.get_actor_location()
    floor=[]
    for dx,dy in ((0,0),(-38,-38),(-38,38),(38,-38),(38,38)):
        hit=unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(p.x+dx,p.y+dy,p.z+15),V(p.x+dx,p.y+dy,p.z-15),
            "Pawn",True,[pawn,actor],unreal.DrawDebugTrace.NONE,True)
        assert hit,(dx,dy,"missing floor")
        floor.append(abs(p.z+mesh.get_bounding_box().min.z-hit.to_tuple()[5].z))
    assert max(floor)<1.0,floor
    blocker=unreal.SystemLibrary.line_trace_single_by_profile(
        world,p+V(160,0,50),p+V(0,0,50),"Pawn",True,[pawn],unreal.DrawDebugTrace.NONE,True)
    assert blocker and blocker.to_tuple()[9]==actor,blocker
    route=unreal.SystemLibrary.capsule_trace_single_by_profile(
        world,V(2000,1140,92),V(2000,660,92),42,90,"Pawn",True,[pawn],unreal.DrawDebugTrace.NONE,True)
    assert not route,("library route blocked",route)
    return round(max(floor),3)


def record(actor,pawn):
    global RESTART
    end=pawn.get_actor_location()
    RUNS.append(dict(run=len(RUNS)+1,triangles=976,max_floor_gap_cm=STATE["gap"],collision=True,
                     walked_cm=round(1140-end.y,1),reached_library=True,unique_chest=True))
    prior=sys.argv
    try:
        sys.argv=["mansion_live_checklist.py","--checks-passed",str(len(RUNS))]
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(ROOT/"AI/scripts/mansion_live_checklist.py"),run_name="__main__")
    finally:
        sys.argv=prior
    if len(RUNS)==5:
        finish()
    else:
        RESTART=True
        LEVEL.editor_request_end_play()


def tick(_delta):
    global RESTART
    try:
        world=EDITOR.get_game_world()
        if RESTART:
            if world is None:
                STATE.clear()
                RESTART=False
                LEVEL.editor_request_begin_play()
            return
        if not world:
            return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1:
            return
        assert now<16,STATE
        pawn=unreal.GameplayStatics.get_player_character(world,0)
        pc=unreal.GameplayStatics.get_player_controller(world,0)
        assert pawn and pawn.get_class().get_name()=="EchoTraversalCharacter"
        actor,=unreal.GameplayStatics.get_all_actors_with_tag(world,"MansionLibraryMeshyChest")
        if "place" not in STATE:
            STATE["gap"]=checks(world,pawn,actor)
            assert pawn.set_actor_location(V(2000,1140,92),False,True)
            pc.set_control_rotation(unreal.Rotator(yaw=-90))
            STATE["place"]=now
            return
        if now>STATE["place"]+.2 and "moving" not in STATE:
            key(world,pc,"W",True)
            STATE["moving"]=True
        if STATE.get("moving") and "arrived" not in STATE and pawn.get_actor_location().y<=660:
            key(world,pc,"W",False)
            camera=unreal.GameplayStatics.get_player_camera_manager(world,0)
            target=actor.get_actor_location()+V(0,0,55)
            pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_camera_location(),target))
            STATE["arrived"]=now
            return
        if "arrived" not in STATE or now<STATE["arrived"]+.65:
            return
        assert pawn.get_movement_component().is_moving_on_ground()
        if not RUNS:
            if "shot" not in STATE:
                SHOT.unlink(missing_ok=True)
                unreal.SystemLibrary.execute_console_command(world,f'shot -nosuffix filename="{SHOT.as_posix()}"',pc)
                STATE["shot"]=True
                return
            if not SHOT.is_file():
                return
        record(actor,pawn)
    except Exception:
        finish(traceback.format_exc())


TOKEN=unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
