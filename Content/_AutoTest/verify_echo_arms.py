"""Check the first-person equipment in real Windows play sessions."""
import contextlib
import io
import json
from pathlib import Path
import re
import runpy
import sys
import traceback

import unreal

ROOT=Path(unreal.Paths.project_dir())
CMD=unreal.SystemLibrary.get_command_line()
LABEL=re.search(r'-EchoGameCheck=(arms_\w+)',CMD)[1]
_, TOPIC, PHASE=LABEL.split('_')
OLD=PHASE=='reference'
CAPTURE='-EchoCaptureProof' in CMD
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V=unreal.Vector
RUNS=[]
STATE={}
RESTART=False

def finish(error=None):
    path=ROOT/'AI/test_runs'/f'echo_game_{LABEL}.json'
    path.write_text(json.dumps(dict(passed=not error,runs=RUNS,error=error),indent=2)+'\n',encoding='utf8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(HANDLE)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()

def record(**result):
    global RESTART
    RUNS.append(dict(run=len(RUNS)+1,**result))
    if PHASE in ('reference','build','compare'):
        previous=sys.argv
        try:
            sys.argv=['mansion_live_checklist.py','--checks-passed',str(len(RUNS))]
            with contextlib.redirect_stdout(io.StringIO()):
                runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'),run_name='__main__')
        finally:
            sys.argv=previous
    if len(RUNS)==5:
        finish()
    else:
        RESTART=True
        LEVEL.editor_request_end_play()

def event(world,pc,key,pressed):
    sign='+' if pressed else '-'
    unreal.SystemLibrary.execute_console_command(world,f'Input.{sign}key {key}',pc)

def shot(world,pc,label):
    if not CAPTURE or RUNS:
        return True
    if label not in STATE:
        target=ROOT/'AI/references'/f'weapon-{TOPIC}'/f'{PHASE}_{label}.png'
        target.unlink(missing_ok=True)
        unreal.SystemLibrary.execute_console_command(world,f'shot -nosuffix filename="{target.as_posix()}"',pc)
        STATE[label]=target
    return STATE[label].is_file()

def step(elapsed,target):
    if elapsed<target or target in STATE:
        return False
    STATE[target]=True
    return True

def check_aim(world,pc,equipment,elapsed):
    assert equipment and equipment.is_visible() and equipment.get_skeletal_mesh_asset()
    camera=unreal.GameplayStatics.get_player_camera_manager(world,0)
    if step(elapsed,1.85):
        STATE['base_fov']=camera.get_fov_angle()
        STATE['base_pose']=equipment.get_editor_property('relative_location')
        event(world,pc,'RightMouseButton',True)
    if elapsed<2.45:
        return
    if 'aim_view' not in STATE:
        STATE['aim_fraction']=equipment.get_aim_fraction()
        STATE['aim_fov']=camera.get_fov_angle()
        assert (STATE['aim_fraction']>.98)!=OLD, STATE['aim_fraction']
        assert (STATE['base_fov']-STATE['aim_fov']>8)!=OLD, (STATE['base_fov'],STATE['aim_fov'])
        if not shot(world,pc,'player'):
            return
        event(world,pc,'RightMouseButton',False)
        STATE['aim_view']=elapsed
    if elapsed-STATE['aim_view']>.57:
        remaining=equipment.get_aim_fraction()
        fov=camera.get_fov_angle()
        assert remaining<.02 and abs(fov-STATE['base_fov'])<.3, (remaining,fov)
        assert (equipment.get_editor_property('relative_location')-STATE['base_pose']).length()<.7
        if shot(world,pc,'released'):
            record(aim_blended=not OLD,base_fov=round(STATE['base_fov'],2),aim_fov=round(STATE['aim_fov'],2),
                   released_fov=round(fov,2),seconds_to_restore=.57)

def check_feedback(world,pc,equipment,elapsed):
    assert equipment and equipment.is_visible() and equipment.get_skeletal_mesh_asset()
    camera=unreal.GameplayStatics.get_player_camera_manager(world,0)
    if 'clicks' not in STATE:
        STATE['clicks']=[]
    if len(STATE['clicks'])==1 and step(elapsed,2.60):
        event(world,pc,'RightMouseButton',True)
    click_at=1.85 if not STATE['clicks'] else 3.20
    if elapsed<click_at:
        return
    if step(elapsed,click_at):
        pose=equipment.get_editor_property('relative_location')
        assert equipment.get_aim_fraction() > .98 if STATE['clicks'] else equipment.get_aim_fraction() < .02
        # Unreal can expose a live view of a UPROPERTY struct. Take a value snapshot.
        STATE.update(base_pose=V(pose.x,pose.y,pose.z), camera_pitch=camera.get_camera_rotation().pitch,
                     control_pitch=pc.get_control_rotation().pitch, peak_view=0., peak_rendered_view=0., peak_model=0.)
        event(world,pc,'LeftMouseButton',True)
        STATE['release']='LeftMouseButton'
    pose=equipment.get_editor_property('relative_location')
    max_pose=(pose-STATE['base_pose']).length()
    pitch=abs(camera.get_camera_rotation().pitch-STATE['camera_pitch'])
    STATE['peak_view']=max(STATE['peak_view'],equipment.get_camera_kick())
    STATE['peak_rendered_view']=max(STATE['peak_rendered_view'],pitch)
    STATE['peak_model']=max(STATE['peak_model'],STATE['base_pose'].x-pose.x)
    if not STATE['clicks'] and not OLD and equipment.get_camera_kick()>.75:
        shot(world,pc,'kick')
    assert abs(pc.get_control_rotation().pitch-STATE['control_pitch'])<.01, 'Feedback moved the player aim input'
    if elapsed>=click_at+.50:
        count=equipment.get_feedback_count()
        assert count==(0 if OLD else len(STATE['clicks'])+1), count
        assert (STATE['peak_view']>.7)!=OLD, STATE['peak_view']
        assert (STATE['peak_rendered_view']>.7)!=OLD, STATE['peak_rendered_view']
        assert (STATE['peak_model']>1.1)!=OLD, STATE['peak_model']
        assert equipment.get_camera_kick()==0 and max_pose<.2 and pitch<.02, (pitch,max_pose)
        if CAPTURE and not RUNS and not STATE['clicks']:
            if not OLD:
                assert STATE.get('kick') and STATE['kick'].is_file(), 'No rendered frame during the kick'
            if not shot(world,pc,'settled'):
                return
        STATE['clicks'].append(dict(pose='aimed' if STATE['clicks'] else 'ready',
                                    camera_degrees=round(STATE['peak_rendered_view'],3),
                                    model_cm=round(STATE['peak_model'],3)))
        if len(STATE['clicks'])==2:
            event(world,pc,'RightMouseButton',False)
            ready, aimed=STATE['clicks']
            record(input_accepted=count==2, peak_camera_degrees=ready['camera_degrees'],
                   peak_model_cm=ready['model_cm'], aimed=aimed, fully_settled=True)

def inspect(world,pc,pawn,elapsed):
    equipment=next((c for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent)
                    if c.get_name()=='EquipmentView'),None)
    if elapsed>.08 and elapsed<.12:
        assert not equipment or not equipment.is_visible(), 'Equipment appeared during free walk'
    for at,key in ((.14,'M'),(.38,'A'),(.62,'One'),(.86,'Enter')):
        if step(elapsed,at):
            event(world,pc,key,True)
            STATE['release']=key
    if elapsed<1.40:
        return
    assert pc.get_echo_operation().get_phase_code()==1, 'Attack did not deploy from briefing'
    if step(elapsed,1.40):
        assert pawn.set_actor_location(V(900,330,92),False,True)
        pc.set_control_rotation(unreal.Rotator(yaw=71,pitch=-3))
    if TOPIC=='feedback' and 1.7<=elapsed<1.85:
        shot(world,pc,'ready')
    if elapsed<1.85:
        return
    if PHASE=='face':
        guard=next(a for a in unreal.GameplayStatics.get_all_actors_with_tag(world,'EchoEstateGuard')
                   if str(a.get_guard_route())=='Hall')
        body=guard.get_component_by_class(unreal.SkeletalMeshComponent)
        material=body.get_material(0)
        assert material.get_name()=='M_EstateGuardMasked', (material.get_path_name(),body.get_skeletal_mesh_asset().get_path_name())
        assert material.get_editor_property('blend_mode')==unreal.BlendMode.BLEND_MASKED
        assert material.get_editor_property('used_with_skeletal_mesh'), 'The guard needs a skeletal mesh shader.'
    if TOPIC=='aim':
        check_aim(world,pc,equipment,elapsed)
        return
    if TOPIC=='feedback':
        check_feedback(world,pc,equipment,elapsed)
        return
    visible=bool(equipment and equipment.is_visible() and equipment.get_skeletal_mesh_asset())
    assert visible != OLD, ('Equipment visibility failed',visible)
    labels=[]
    if visible:
        STATE['progress_seen']=max(STATE.get('progress_seen',0.0),equipment.get_position())
        bounds=equipment.get_skeletal_mesh_asset().get_bounds().box_extent
        assert 15<max(bounds.x,bounds.y,bounds.z)<105, ('Equipment fitted outside the viewmodel scale',bounds)
        labels=[str(label) for label in equipment.get_material_slot_names()]
        assert len(labels)>=2 and all(equipment.get_material(i) for i in range(len(labels))), labels
    if 'hall_view' not in STATE:
        if shot(world,pc,'player'):
            STATE['hall_view']=elapsed
            assert pawn.set_actor_location(V(664,260,92),False,True)
            pc.set_control_rotation(unreal.Rotator(yaw=170,pitch=-3))
        return
    if elapsed-STATE['hall_view']>.32 and shot(world,pc,'near_wall'):
        assert OLD or STATE['progress_seen']>.12, 'The idle clip never advanced'
        record(inside_attack=True,equipment_visible=visible,material_slots=labels,
               idle_progress_observed=round(STATE.get('progress_seen',0.0),3))

def tick(_delta):
    global RESTART
    try:
        world=EDITOR.get_game_world()
        if RESTART:
            if world is None:
                RESTART=False
                STATE.clear()
                LEVEL.editor_request_begin_play()
            return
        if world is None:
            return
        time=unreal.GameplayStatics.get_time_seconds(world)
        if time<1:
            return
        pc=unreal.GameplayStatics.get_player_controller(world,0)
        pawn=unreal.GameplayStatics.get_player_character(world,0)
        assert pawn and pawn.get_class().get_name()=='EchoTraversalCharacter'
        STATE.setdefault('start',time)
        if key:=STATE.pop('release',None):
            event(world,pc,key,False)
        elapsed=time-STATE['start']
        assert elapsed<14, str(STATE)[:1200]
        inspect(world,pc,pawn,elapsed)
    except Exception:
        finish(traceback.format_exc())

HANDLE=unreal.register_slate_post_tick_callback(tick)
try:
    if TOPIC=='feedback' and PHASE!='release':
        runpy.run_path(str(ROOT/'Content/_AutoTest/stage_echo_feedback.py'))['setup'](not OLD)
    elif TOPIC!='regression' and (TOPIC!='hold' or not OLD) and PHASE!='release':
        runpy.run_path(str(ROOT/'Content/_AutoTest/set_echo_arms.py'))['setup'](
            aim=TOPIC=='feedback' or (TOPIC=='aim' and not OLD), feedback=TOPIC=='feedback' and not OLD)
    LEVEL.editor_request_begin_play()
except Exception:
    finish(traceback.format_exc())
