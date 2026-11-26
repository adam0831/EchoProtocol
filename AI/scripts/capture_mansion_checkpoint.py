"""Capture stable review angles from the saved joined landscape map."""

from pathlib import Path
import re
import runpy

import unreal


command = unreal.SystemLibrary.get_command_line()
stage = re.search(r'-CheckpointCapture=(before_garden|final)', command)[1]
folder = Path(unreal.Paths.project_dir()) / 'AI/references/mansion-joined'
folder.mkdir(parents=True, exist_ok=True)
scene = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
camera = scene.spawn_actor_from_class(unreal.CameraActor, unreal.Vector())
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(77)
garden = [((2800,3450,160),(-850,3400,-10)),((-550,4050,530),(600,3330,-10))]
views = [(f'{stage}_garden_{i}', *points) for i,points in enumerate(garden, 1)]
if stage == 'final':
    views = [
        ('drain_portal',(5340,1580,-195),(5090,1550,-216)),
        ('drain_from_basement',(4540,1560,-195),(5280,1560,-232)),
        ('stairs_from_basement',(2665,1090,-195),(2640,1690,-140)),
        ('stairs_from_top',(2514,1290,165),(2590,1730,-143)),
    ] + views
for name, _, _ in views:
    (folder/f'{name}.png').unlink(missing_ok=True)
elapsed = 0.
index = 0
wait_for = None


def tick(delta):
    global elapsed, index, wait_for
    elapsed += delta
    if elapsed < 6:
        return
    if wait_for is not None and wait_for.is_file():
        wait_for = None
        index += 1
    if index == len(views) or elapsed > 95:
        unreal.log(f'[MansionJoinedShots] Captured {index} of {len(views)} views')
        unreal.unregister_slate_post_tick_callback(callback)
        try:
            if stage == 'final' and index == len(views):
                inventory = folder.parent.parent / 'export_asset_manifest.py'
                runpy.run_path(str(inventory), run_name='__main__')
        finally:
            unreal.SystemLibrary.quit_editor()
    elif wait_for is None:
        name, position, target = views[index]
        a,b = unreal.Vector(*position),unreal.Vector(*target)
        camera.set_actor_location(a, False, True)
        camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a,b), False)
        wait_for = folder/f'{name}.png'
        unreal.AutomationLibrary.take_high_res_screenshot(1440,900,str(wait_for),camera,delay=1.5)


callback = unreal.register_slate_post_tick_callback(tick)
