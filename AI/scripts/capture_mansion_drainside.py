"""Repeat the original 170 cm shot and take a second view of the terrain join."""
import json
import re
from pathlib import Path

import unreal

root = Path(unreal.Paths.project_dir())/'AI'
receipt = json.loads((root/'mansion_fresh_level.json').read_text(encoding='utf-8'))
folder = root/'references/mansion-drainage'
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert editor.get_editor_world().get_name() == 'L_EchoProtocol_Mansion'
start = unreal.Vector(*receipt['start_cm']) + unreal.Vector(0,0,80)
revision = re.search(r'-MansionDrainageRevision=(\d+)',unreal.SystemLibrary.get_command_line())[1]
shots = [
    (folder/f'game_{revision}.png', start, unreal.Rotator(pitch=-6,yaw=receipt['start_yaw'])),
    (folder/f'join_{revision}.png', start + unreal.Vector(120,0,0), unreal.Rotator(pitch=-13,yaw=20)),
]
camera = actors.spawn_actor_from_class(unreal.CameraActor,start,shots[0][2])
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(90)
elapsed = 0.0
queued = False
index = 0
for file,_,_ in shots:
    file.unlink(missing_ok=True)


def tick(delta):
    global elapsed, queued, index
    elapsed += delta
    file, position, rotation = shots[index]
    if elapsed > (7 if index == 0 else 2) and not queued:
        queued = True
        camera.set_actor_location(position, False, False)
        camera.set_actor_rotation(rotation, False)
        unreal.AutomationLibrary.take_high_res_screenshot(1440,810,str(file),camera,delay=.5)
    if file.is_file():
        unreal.log(f'[MansionDrainside] Captured {file.name}')
        elapsed = 0.0
        queued = False
        index += 1
    if index == len(shots) or elapsed > 40:
        unreal.unregister_slate_post_tick_callback(callback)
        if index != len(shots):
            unreal.log_error(f'The drainage capture timed out on {file.name}')
        unreal.SystemLibrary.quit_editor()


callback = unreal.register_slate_post_tick_callback(tick)
