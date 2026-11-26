"""Capture the measured driveway footprint from two fixed cameras."""

import json
from pathlib import Path

import unreal


V = unreal.Vector
AI = Path(unreal.Paths.project_dir())/'AI'
FOLDER = AI/'references/mansion-driveway'
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CANDIDATE = json.loads((AI/'mansion_drive_bed_trials.json').read_text(encoding='utf-8'))['best'][0]
SAVED = '-DriveGroundSaved' in unreal.SystemLibrary.get_command_line()
VIEWS = [
    ('street',V(1050,-3460,-661),V(1000,-1400,-665)),
    ('overview',V(2700,-3100,730),V(1000,-1800,-740)),
]
SHOTS = [('in_game', *row) for row in VIEWS] if SAVED else [
    (phase,*row) for phase in ('before','trial') for row in VIEWS]
camera = SCENE.spawn_actor_from_class(unreal.CameraActor, VIEWS[0][1])
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(88)
candidate = None
index = 0
elapsed = 0.
queued = False


def tick(delta):
    global candidate,index,elapsed,queued
    elapsed += delta
    phase,angle,eye,look = SHOTS[index]
    file = FOLDER/f'drive_ground_{phase}_{angle}.png'
    if elapsed>(8 if index==0 else 4) and not queued:
        if phase=='trial' and candidate is None:
            spec = CANDIDATE
            candidate = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,V(*spec['location_cm']),
                                                    unreal.Rotator(**spec['angles']))
            component = candidate.get_component_by_class(unreal.StaticMeshComponent)
            assert component.set_static_mesh(unreal.EditorAssetLibrary.load_asset(spec['path']))
        camera.set_actor_location(eye,False,False)
        camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(eye,look),False)
        file.unlink(missing_ok=True)
        unreal.AutomationLibrary.take_high_res_screenshot(1280,720,str(file),camera,delay=.5)
        queued = True
    if queued and file.is_file():
        unreal.log(f'[DriveGroundView] Captured {file.name}.')
        index += 1
        elapsed = 0.
        queued = False
    if index==len(SHOTS) or elapsed>30:
        unreal.unregister_slate_post_tick_callback(callback)
        if candidate:
            SCENE.destroy_actor(candidate)
        SCENE.destroy_actor(camera)
        unreal.SystemLibrary.quit_editor()


callback = unreal.register_slate_post_tick_callback(tick)
