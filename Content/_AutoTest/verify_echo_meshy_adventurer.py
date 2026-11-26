"""Five independent player sessions verify peaceful wandering and the library aisle."""
import json, traceback, math
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir())
LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
V=unreal.Vector
SHOT=ROOT/'AI/references/meshy-adventurer/player.png'
SHOT.parent.mkdir(parents=True,exist_ok=True)
RUNS=[]
STATE={}
RESTART=False

def finish(error=None):
    (ROOT/'AI/test_runs/echo_game_meshy_adventurer.json').write_text(json.dumps(dict(passed=error is None,runs=RUNS,error=error),indent=2)+'\n',encoding='utf8')
    if error: unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()

def tick(delta):
    global RESTART
    try:
        world=EDITOR.get_game_world()
        if RESTART:
            if not world:
                STATE.clear(); RESTART=False; LEVEL.editor_request_begin_play()
            return
        if not world: return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1: return
        npc,=unreal.GameplayStatics.get_all_actors_with_tag(world,'MeshyAmbientAdventurer')
        player=unreal.GameplayStatics.get_player_character(world,0)
        pc=unreal.GameplayStatics.get_player_controller(world,0)
        assert npc.get_class().get_name()=='EchoAmbientAdventurer' and npc.get_controller()
        pos=npc.get_actor_location()
        if 'start' not in STATE:
            component=npc.get_component_by_class(unreal.SkeletalMeshComponent)
            assert component.get_material(0).get_name()=='MI_Meshy_Adventurer',component.get_material(0)
            STATE.update(start=pos,last=pos,distance=0.0,walking=False,grounded_samples=0,arrivals=0)
            assert player.set_actor_location(V(2000,1140,92),False,True)
            pc.set_control_rotation(unreal.Rotator(yaw=-90))
            unreal.SystemLibrary.execute_console_command(world,'Input.+key W',pc)
            STATE['player_moved']=False
            # The existing door and library aisle must remain open even with the resident.
            assert not unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(2000,1140,92),V(2000,660,92),42,90,'Pawn',True,[player,npc],unreal.DrawDebugTrace.NONE,True)
        if player.get_actor_location().y<=670 and not STATE['player_moved']:
            unreal.SystemLibrary.execute_console_command(world,'Input.-key W',pc)
            STATE['player_moved']=True
        last=STATE['last']
        STATE['distance']+=math.dist((pos.x,pos.y,pos.z),(last.x,last.y,last.z))
        STATE['last']=pos
        STATE['walking'] |= bool(npc.get_editor_property('walking'))
        assert 70<pos.z<83,('bad height',pos)
        assert npc.get_movement_component().is_moving_on_ground(),pos
        STATE['grounded_samples']+=1
        assert 1700<pos.x<2400 and 100<pos.y<950,pos
        STATE['arrivals']=npc.get_editor_property('arrivals')
        if now>17:
            assert STATE['distance']>90 and STATE['walking'] and STATE['arrivals']>=1 and STATE['player_moved'], STATE
        if not (STATE['distance']>90 and STATE['walking'] and STATE['arrivals']>=1 and STATE['player_moved']): return
        if not RUNS:
            if 'shot' not in STATE:
                options=[V(2000,840,92),V(1930,350,92),V(2200,600,92),V(1830,650,92)]
                choice=None
                for q in options:
                    if math.hypot(q.x-pos.x,q.y-pos.y)<210: continue
                    ray=unreal.SystemLibrary.line_trace_single_by_profile(world,q+V(0,0,71),pos+V(0,0,25),'Pawn',True,[player,npc],unreal.DrawDebugTrace.NONE,True)
                    if not ray: choice=q;break
                assert choice,'No open camera view of the adventurer'
                player.set_actor_location(choice,False,True)
                STATE['shot']=now
                return
            cm=unreal.GameplayStatics.get_player_camera_manager(world,0)
            pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cm.get_camera_location(),pos+V(0,0,15)))
            if now<STATE['shot']+.65: return
            if 'captured' not in STATE:
                SHOT.unlink(missing_ok=True)
                unreal.SystemLibrary.execute_console_command(world,f'shot -nosuffix filename="{SHOT.as_posix()}"',pc)
                STATE['captured']=True
                return
            if not SHOT.exists(): return
        RUNS.append(dict(run=len(RUNS)+1,distance_cm=round(STATE['distance'],1),arrivals=STATE['arrivals'],grounded_samples=STATE['grounded_samples'],walking_animation=STATE['walking'],player_entered_library=STATE['player_moved']))
        if len(RUNS)==5: finish()
        else:
            RESTART=True; LEVEL.editor_request_end_play()
    except Exception: finish(traceback.format_exc())

TOKEN=unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
