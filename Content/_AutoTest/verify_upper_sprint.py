import json,traceback,math
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir()); ED=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
rows=[];state={}; phases=('walk','run','release','crouch','stand')
def quit(error=None):
    (ROOT/'AI/test_runs/upper_sprint.json').write_text(json.dumps(dict(passed=error is None,runs=rows,error=error),indent=2))
    unreal.log('[UpperQA] sprint '+('PASS' if error is None else 'FAIL '+error))
    unreal.unregister_slate_post_tick_callback(callback);LEVEL.editor_request_end_play();unreal.SystemLibrary.quit_editor()
def tick(delta):
    try:
        world=ED.get_game_world()
        if not world:return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1:return
        p=unreal.GameplayStatics.get_player_character(world,0);assert p.get_class().get_name()=='EchoTraversalCharacter'
        m=p.get_component_by_class(unreal.CharacterMovementComponent)
        if not state or state.get('next'):
            phase=phases[state.get('index',0)]
            p.set_crouching(phase=='crouch');p.set_sprinting(phase in ('run','crouch'))
            m.stop_movement_immediately();p.set_actor_location(unreal.Vector(900,200,93),False,True)
            unreal.GameplayStatics.get_player_controller(world,0).set_control_rotation(unreal.Rotator(yaw=90))
            p.set_traversal_input(1.,0.)
            state.update(next=False,phase=phase,start=now)
            return
        p.add_movement_input(unreal.Vector(0,1,0),1.,True)
        if now-state['start']<.8:return
        phase=state['phase'];speed=math.hypot(p.get_velocity().x,p.get_velocity().y)
        target=750 if phase=='run' else 235 if phase=='crouch' else p.get_editor_property('walk_speed')
        assert abs(speed-target)<8,(phase,speed,target)
        assert m.is_moving_on_ground() and 55<p.get_actor_location().z<110
        row=dict(phase=phase,measured_speed_cm_s=round(speed,2),expected_cm_s=target,passed=True)
        state.setdefault('phases',[]).append(row)
        if state.get('index',0)==4:
            rows.append(dict(run=len(rows)+1,passed=True,checks=state['phases']))
            lines=['# Hold Shift sprint — five physical trials','','| Run | Walk | Sprint | Release | Crouch | Result |','|---:|---:|---:|---:|---:|---|']
            for r in rows:lines.append('| '+str(r['run'])+' | '+' | '.join(str(c['measured_speed_cm_s']) for c in r['checks'][:4])+' | PASS |')
            (ROOT/'AI/test_runs/upper_sprint.md').write_text('\n'.join(lines)+'\n')
            if len(rows)==5:quit();return
            state.clear();return
        state.update(index=state.get('index',0)+1,next=True)
    except Exception:quit(traceback.format_exc())
cfg=(ROOT/'Config/DefaultInput.ini').read_text(encoding='utf-8');assert 'ActionName="EchoSprint"' in cfg and 'Key=LeftShift' in cfg
callback=unreal.register_slate_post_tick_callback(tick);LEVEL.editor_request_begin_play()
