"""Capture matched 1.65 metre views of the entrance and the first room."""

from pathlib import Path
import re

import unreal


stage = re.search(r'-FrontHallStage=(study|floor|south|door|window|east|west|north|ceiling|walkthrough)', unreal.SystemLibrary.get_command_line())[1]
folder = Path(unreal.Paths.project_dir())/'AI/references/mansion-front-hall'
folder.mkdir(parents=True, exist_ok=True)
views = [
    ('approach', (970, -785, 165), (1090, 0, 178)),
    ('threshold', (940, -205, 165), (1070, 730, 135)),
    ('interior', (1190, 810, 165), (960, 10, 84)),
]
if stage in ('west','north','ceiling','walkthrough'):
    views.append(('study', (1100, 405, 165), (560, 400, 115)))
if stage in ('north','ceiling','walkthrough'):
    views.append(('gallery', (1030, 335, 165), (1020, 1010, 135)))
if stage in ('ceiling','walkthrough'):
    views.append(('soffit', (1110, 255, 165), (1395, 600, 385)))
files = [folder/f'{stage}_{name}.png' for name,*_ in views]
for file in files:
    file.unlink(missing_ok=True)

camera = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(
    unreal.CameraActor, unreal.Vector())
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(78)
index = 0
elapsed = 0.
waiting = False


def tick(delta):
    global index, elapsed, waiting
    elapsed += delta
    if elapsed < 5:
        return
    if waiting and files[index].is_file():
        index += 1
        waiting = False
    if index == len(views) or elapsed > 80:
        unreal.log(f'[FrontHallShots] {stage} {index} of {len(views)}')
        unreal.unregister_slate_post_tick_callback(callback)
        unreal.SystemLibrary.quit_editor()
        return
    if not waiting:
        _, location, target = views[index]
        a, b = unreal.Vector(*location), unreal.Vector(*target)
        camera.set_actor_location(a, False, True)
        camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a, b), False)
        waiting = True
        unreal.AutomationLibrary.take_high_res_screenshot(1440, 900, str(files[index]), camera, delay=1.25)


callback = unreal.register_slate_post_tick_callback(tick)
