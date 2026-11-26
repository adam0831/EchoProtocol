"""Render the old camera positions and re-established eye height where grade changed."""

import json
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
STUDY = ROOT/'AI/references/mansion-landscape'
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert WORLD.get_name()=='L_EchoProtocol_Mansion_Landscape'
V = unreal.Vector
VIEWS = (
    ('outlet_approach',(4845,1810,-138),(4975,2375,-400)),
    ('outlet_bank',(4695,2360,-233),(5000,2360,-396)),
    ('drive_overview',(2700,-3100,730),(1000,-1800,-740)),
    ('drive_street',(1050,-3460,-661),(1000,-1400,-665)),
)
camera = SCENE.spawn_actor_from_class(unreal.CameraActor,V(*VIEWS[0][1]))
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(88)
shots = []
checks = []
for key,coordinate,target in VIEWS:
    eye = V(*coordinate)
    rotation = unreal.MathLibrary.find_look_at_rotation(eye,V(*target))
    ray = unreal.SystemLibrary.line_trace_single_by_profile(
        WORLD,V(eye.x,eye.y,4600),V(eye.x,eye.y,-1800),'Pawn',False,[],
        unreal.DrawDebugTrace.NONE,True)
    assert ray, coordinate
    floor = ray.to_tuple()[5].z
    shots.append((f'after_exact_{key}',eye,rotation))
    entry = dict(view=key,old_eye_cm=coordinate,landscape_z_cm=round(floor,2),
                 old_camera_underground=eye.z<floor)
    if eye.z-floor<140:
        restored = V(eye.x,eye.y,floor+170.)
        shots.append((f'after_eye_{key}',restored,rotation))
        entry['restored_eye_cm'] = [restored.x,restored.y,round(restored.z,2)]
    checks.append(entry)
additional_eye = V(3620,-7900,3460)
shots.append(('after_estate_overview',additional_eye,
              unreal.MathLibrary.find_look_at_rotation(additional_eye,V(2100,1400,-50))))
position = 0
elapsed = 0.
queued = False


def tick(delta):
    global position,elapsed,queued
    elapsed += delta
    label,eye,rotation = shots[position]
    file = STUDY/f'{label}.png'
    if not queued and elapsed>(15 if position==0 else 3):
        camera.set_actor_location(eye,False,False)
        camera.set_actor_rotation(rotation,False)
        file.unlink(missing_ok=True)
        unreal.AutomationLibrary.take_high_res_screenshot(1280,720,str(file),camera,delay=.8)
        queued = True
    if queued and file.is_file():
        unreal.log(f'[EstateCapture] {file.name}')
        position += 1
        elapsed = 0.
        queued = False
    if position==len(shots) or elapsed>75:
        unreal.unregister_slate_post_tick_callback(callback)
        if position==len(shots):
            (STUDY/'camera_comparison.json').write_text(
                json.dumps(checks,indent=2)+'\n',encoding='utf-8')
        else:
            unreal.log_error(f'Missing new screenshot {file}')
        SCENE.destroy_actor(camera)
        unreal.SystemLibrary.quit_editor()


callback = unreal.register_slate_post_tick_callback(tick)
