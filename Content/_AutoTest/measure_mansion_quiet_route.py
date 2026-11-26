"""Time the crouched round trip between the fictional drain entrance and goal."""

import json
import math
from pathlib import Path
import runpy
import sys
import traceback

import unreal


ROOT=Path(unreal.Paths.project_dir())
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V=unreal.Vector
INWARD=((5290,1560),(5160,1560),(4900,1560),(4470,1560),(3995,1560),(3630,1560),
        (3530,1560),(3530,1537),(3340,1537),(3340,1603),(3350,1750),(3350,1850),(3350,2020))
ROUTE=(*INWARD,*reversed(INWARD[:-1]))
RUNS=[]
STATE={}
RESTART=False


def finish(error=None):
    report={'passed':error is None,'status':'Measured on Windows using the real crouching character',
            'objective_cm':INWARD[-1],'planned_distance_m':round(sum(math.dist(a,b) for a,b in zip(ROUTE,ROUTE[1:]))*.01,2),
            'runs':RUNS,'error':error}
    path=ROOT/'AI/test_runs/mansion_quiet_drain_roundtrip.json'
    path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    if error:unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def finished_run(player,now):
    global RESTART
    player.set_crouching(False)
    time=now-STATE['started']
    assert time<40,('Crouched run exceeded 40 seconds',time)
    RUNS.append({'run':len(RUNS)+1,'elapsed_seconds':round(time,3),
                 'stops_reached':STATE['index'],'max_speed_cm_s':round(STATE['max_speed'],2)})
    old=sys.argv
    try:
        sys.argv=['mansion_live_checklist.py','--checks-passed',str(len(RUNS))]
        runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'),run_name='__main__')
    finally:
        sys.argv=old
    if len(RUNS)==5:
        finish()
    else:
        RESTART=True
        LEVEL.editor_request_end_play()


def tick(_):
    global RESTART
    world=EDITOR.get_game_world()
    if RESTART:
        if world is None:
            STATE.clear()
            RESTART=False
            LEVEL.editor_request_begin_play()
        return
    if world is None:return
    try:
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1:return
        player=unreal.GameplayStatics.get_player_character(world,0)
        assert player and player.get_class().get_name()=='EchoTraversalCharacter'
        capsule=player.get_component_by_class(unreal.CapsuleComponent)
        movement=player.get_component_by_class(unreal.CharacterMovementComponent)
        if not STATE:
            assert player.set_actor_location(V(*ROUTE[0],-270),False,True)
            movement.stop_movement_immediately()
            player.set_crouching(True)
            STATE.update(index=0,started=None,max_speed=0,waiting_since=now)
            return
        if STATE['started'] is None:
            assert now-STATE['waiting_since']<3,('Could not crouch at the entry surface',player.get_actor_location())
            player.set_crouching(True)
            if capsule.get_scaled_capsule_half_height()>=65 or not movement.is_moving_on_ground():return
            STATE.update(started=now,reached_at=now)
        assert capsule.get_scaled_capsule_radius()==42
        assert capsule.get_scaled_capsule_half_height()==58
        here=player.get_actor_location()
        x,y=ROUTE[STATE['index']]
        dx,dy=x-here.x,y-here.y
        distance=math.hypot(dx,dy)
        assert now-STATE['reached_at']<7,('Stopped or blocked',STATE['index'],here,(x,y))
        assert -387<here.z-58<-330,('Left the basement walk surface',here)
        speed=player.get_velocity()
        STATE['max_speed']=max(STATE['max_speed'],math.hypot(speed.x,speed.y))
        assert STATE['max_speed']<240,('The quiet route triggered a run',STATE['max_speed'])
        if distance<8 and movement.is_moving_on_ground():
            STATE.update(index=STATE['index']+1,reached_at=now)
            if STATE['index']==len(ROUTE):
                movement.stop_movement_immediately()
                finished_run(player,now)
        elif distance>.1:
            player.add_movement_input(V(dx/distance,dy/distance,0),min(1.,max(.24,distance/45.)),True)
    except Exception:
        finish(traceback.format_exc())


TOKEN=unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
