"""Five fresh PIE sessions: validate the imported spy clip without adding a permanent actor."""
import json, math, traceback
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir())
LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LIB=unreal.EditorAssetLibrary
FOLDER='/Game/Assets/Meshy/Inbox/ObserverSpy'
MESH=LIB.load_asset(FOLDER+'/SK_Meshy_ObserverSpy')
CLIP=LIB.load_asset(FOLDER+'/ObserverSpy_Anim')
RUNS=[]
RESTART=False

def finish(error=None):
    (ROOT/'AI/test_runs/echo_game_meshy_spy.json').write_text(json.dumps(dict(passed=error is None,runs=RUNS,error=error),indent=2)+'\n',encoding='utf8')
    if error: unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()

def quat_distance(a,b):
    dot=abs(a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w)
    return math.degrees(2*math.acos(max(0,min(1,dot))))

def tick(delta):
    global RESTART
    try:
        world=EDITOR.get_game_world()
        if RESTART:
            if not world:
                RESTART=False
                LEVEL.editor_request_begin_play()
            return
        if not world or unreal.GameplayStatics.get_time_seconds(world)<1: return
        mesh=MESH
        clip=CLIP
        assert isinstance(mesh,unreal.SkeletalMesh) and isinstance(clip,unreal.AnimSequence),(mesh,clip)
        assert clip.get_editor_property('skeleton')==mesh.get_editor_property('skeleton')
        duration=clip.get_play_length()
        assert 4.8<duration<5.2,duration
        library=unreal.AnimationLibrary
        angles=[]
        poses=[library.get_bone_pose_for_time(clip,'head',duration*f,False).rotation for f in (0,.25,.75,1)]
        assert quat_distance(poses[0],poses[1])>20 and quat_distance(poses[1],poses[2])>40
        assert quat_distance(poses[0],poses[3])<2,quat_distance(poses[0],poses[3])
        mats=mesh.get_editor_property('materials')
        assert all(m.material_interface for m in mats)
        RUNS.append(dict(run=len(RUNS)+1,duration_seconds=duration,turn_left_deg=round(quat_distance(poses[0],poses[1]),2),turn_right_deg=round(quat_distance(poses[0],poses[2]),2),loop_difference_deg=round(quat_distance(poses[0],poses[3]),3),valid_skeleton=True,materials_valid=True))
        if len(RUNS)==5: finish()
        else:
            RESTART=True
            LEVEL.editor_request_end_play()
    except Exception: finish(traceback.format_exc())

TOKEN=unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
