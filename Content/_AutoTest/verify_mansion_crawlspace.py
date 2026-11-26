"""Ensure the real player can crouch through a fitted mansion passage both ways."""
import json
import math
from pathlib import Path
import re
import runpy
import sys
import traceback

import unreal


ROOT=Path(unreal.Paths.project_dir())
sys.path.insert(0,str(ROOT/'AI/scripts'))
from mansion_service_crawlspaces import CRAWLSPACES

COMMAND=unreal.SystemLibrary.get_command_line()
KEY=re.search(r'-MansionCrawlspace=(\w+)',COMMAND)[1]
FINAL_RUN='-MansionCrawlspaceFinal' in COMMAND
SITE=CRAWLSPACES[KEY]
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V=unreal.Vector
RUNS=[]
STATE={}
RESTART=False


def trace(world,a,b,player):
    hit=unreal.SystemLibrary.line_trace_single_by_profile(world,V(*a),V(*b),'Pawn',True,[player],unreal.DrawDebugTrace.NONE,True)
    return hit.to_tuple() if hit else None


def record_map(world,player):
    x,z=SITE.center,SITE.floor
    route=(SITE.approaches[0],SITE.face[0]-40,*SITE.face,SITE.face[-1]+40,SITE.approaches[-1])
    for depth in route:
        surface=trace(world,SITE.position(x,depth,z+6),SITE.position(x,depth,z-12),player)
        assert surface and abs(surface[5].z-z)<5,('Open floor joint or stair under the passage',depth,surface)
    floor_level=SITE.face[0]+(SITE.face[1]-SITE.face[0])*.5
    sides=[trace(world,SITE.position(x,floor_level,z+58),SITE.position(x+side*72,floor_level,z+58),player)
           for side in (-1,1)]
    assert all(sides) and 119.25<(sides[1][5]-sides[0][5]).length()<120.75,('Wrong sleeve width',sides)
    for cross in (-44,0,44):
        for height in (10,40,80,110):
            hit=trace(world,SITE.position(x+cross,SITE.face[0]-18,z+height),
                            SITE.position(x+cross,SITE.face[-1]+18,z+height),player)
            assert not hit,('Passage blocked',cross,height,hit)
        top=trace(world,SITE.position(x+cross,floor_level,z+120),SITE.position(x+cross,floor_level,z+138),player)
        assert top and 121<top[5].z-z<125,('Sleeve head contains a gap',cross,top)
    for cross in (-75,75):
        for height in range(1,270,25):
            assert trace(world,SITE.position(x+cross,SITE.face[0]-12,z+height),
                               SITE.position(x+cross,SITE.face[-1]+12,z+height),player),('Wall joint missing beside the sleeve',cross,height)
    before=SITE.position(x,SITE.approaches[0],z+92)
    after=SITE.position(x,SITE.approaches[-1],z+92)
    assert unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(*before),V(*after),42.,90.,'Pawn',True,
        [player],unreal.DrawDebugTrace.NONE,True),'Standing capsule fits inside the crawlspace'
    before=SITE.position(x,SITE.face[0]-55,z+60.2)
    after=SITE.position(x,SITE.face[-1]+55,z+60.2)
    crouch_hit=unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(*before),V(*after),42.,58.,'Pawn',True,
        [player],unreal.DrawDebugTrace.NONE,True)
    assert not crouch_hit,('Crouched capsule hits a piece at the opening',crouch_hit.to_tuple()[9] if crouch_hit else None)
    return (*route,*route[-2::-1])


def finish(error=None):
    tag='_final' if FINAL_RUN else ''
    (ROOT/f'AI/test_runs/mansion_crawlspace_{KEY}{tag}.json').write_text(json.dumps(
        dict(step=KEY,passed=error is None,runs=RUNS,error=error),indent=2)+'\n',encoding='utf-8')
    if error:unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(_dt):
    global RESTART
    try:
        world=EDITOR.get_game_world()
        if RESTART:
            if world is None:
                STATE.clear()
                RESTART=False
                LEVEL.editor_request_begin_play()
            return
        if world is None:return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1:return
        p=unreal.GameplayStatics.get_player_character(world,0)
        assert p and p.get_class().get_name()=='EchoTraversalCharacter'
        c=p.get_component_by_class(unreal.CapsuleComponent)
        move=p.get_component_by_class(unreal.CharacterMovementComponent)
        if not STATE:
            assert c.get_scaled_capsule_radius()==42 and c.get_scaled_capsule_half_height()==90
            route=record_map(world,p)
            assert p.set_actor_location(V(*SITE.position(SITE.center,route[0],SITE.floor+92)),False,True)
            move.stop_movement_immediately()
            p.set_crouching(True)
            STATE.update(route=route,index=0,at=now)
            return
        assert now-STATE['at']<4,('The player stopped',p.get_actor_location(),STATE['index'])
        if c.get_scaled_capsule_half_height()!=58:return
        x,y,_=SITE.position(SITE.center,STATE['route'][STATE['index']],SITE.floor)
        here=p.get_actor_location()
        dx,dy=x-here.x,y-here.y
        length=math.hypot(dx,dy)
        assert abs(here.z-SITE.floor-58)<8,('Player fell or rose in the passage',here)
        if length<6 and move.is_moving_on_ground():
            move.stop_movement_immediately()
            STATE.update(index=STATE['index']+1,at=now)
            if STATE['index']==len(STATE['route']):
                p.set_crouching(False)
                RUNS.append(dict(run=len(RUNS)+1,clear_height_cm=123,clear_width_cm=120,stops=STATE['index']))
                if not FINAL_RUN:
                    previous=sys.argv
                    try:
                        sys.argv=['checklist','--checks-passed',str(len(RUNS))]
                        runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'),run_name='__main__')
                    finally:
                        sys.argv=previous
                if len(RUNS)==5:finish()
                else:
                    RESTART=True
                    LEVEL.editor_request_end_play()
        elif length>.1:
            p.add_movement_input(V(dx/length,dy/length,0),min(1.,max(.19,length/50.)),True)
    except Exception:
        finish(traceback.format_exc())


TOKEN=unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
