"""Capture matching views of the saved terrain and a temporary outlet footing."""

import json
from pathlib import Path

import unreal


V = unreal.Vector
AI = Path(unreal.Paths.project_dir()) / 'AI'
FOLDER = AI / 'references/mansion-ditch'
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
PLACEMENT = json.loads((AI/'mansion_outlet_support_trials.json').read_text(encoding='utf-8'))
TARGET = PLACEMENT['fits'][0]
COMMAND = unreal.SystemLibrary.get_command_line()
MODE = 'groundwork' if '-OutletSaved' in COMMAND else ('layered' if '-OutletLayered' in COMMAND else 'trial')
SHOTS = [
    ('bank',V(4695,2360,-233),V(5000,2360,-396)),
    ('approach',V(4845,1810,-138),V(4975,2375,-400)),
    ('ground',V(4950,2550,-80),V(4975,2320,-390)),
]
if MODE == 'trial':
    SHOTS = [(f'before_{name}',eye,target) for name,eye,target in SHOTS] + [
        (f'trial_{name}',eye,target) for name,eye,target in SHOTS]
else:
    SHOTS = [(f'{MODE}_{name}',eye,target) for name,eye,target in SHOTS]


def spawn(spec,label):
    actor = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,V(*spec['origin_cm']),unreal.Rotator(yaw=spec['yaw']))
    actor.set_actor_label(label)
    mesh = unreal.EditorAssetLibrary.load_asset(spec['path'])
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(mesh)
    component.set_collision_profile_name('BlockAll')
    return actor


camera = SCENE.spawn_actor_from_class(unreal.CameraActor,SHOTS[0][1])
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(88)
rock = None
fill = None
index = 0
elapsed = 0.0
queued = False


def tick(delta):
    global index,elapsed,queued,rock,fill
    elapsed += delta
    label,eye,target = SHOTS[index]
    file = FOLDER/f'outlet_{label}.png'
    if elapsed>4 and not queued:
        if (MODE=='trial' and label.startswith('trial_') or MODE=='layered') and rock is None:
            rock = spawn(TARGET,'Temporary native rock bed')
        if MODE=='layered' and fill is None:
            trial = json.loads((AI/'mansion_outlet_subgrade_trials.json').read_text(encoding='utf-8'))
            fill = spawn(trial['best'][0],'Temporary lower bank fill')
        file.unlink(missing_ok=True)
        camera.set_actor_location(eye,False,False)
        camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(eye,target),False)
        unreal.AutomationLibrary.take_high_res_screenshot(1280,720,str(file),camera,delay=.5)
        queued = True
    if queued and file.is_file():
        unreal.log(f'[OutletProof] Captured {file.name}.')
        index += 1
        elapsed = 0.0
        queued = False
    if index==len(SHOTS) or elapsed>25:
        unreal.unregister_slate_post_tick_callback(callback)
        if rock:
            SCENE.destroy_actor(rock)
        if fill:
            SCENE.destroy_actor(fill)
        SCENE.destroy_actor(camera)
        unreal.SystemLibrary.quit_editor()


callback = unreal.register_slate_post_tick_callback(tick)
