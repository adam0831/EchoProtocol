"""Capture the same site views before and after grading."""

from pathlib import Path
import re
import runpy
import unreal

stage = re.search(r'-OuterCapture=(before|after)',unreal.SystemLibrary.get_command_line())[1]
folder = Path(unreal.Paths.project_dir())/'AI/references/mansion-outer-ground'
folder.mkdir(parents=True,exist_ok=True)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
camera = actors.spawn_actor_from_class(unreal.CameraActor,unreal.Vector())
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(75)
views = [
    ('helipad',(3650,4000,520),(5170,4775,-28)),
    ('storm',(5425,2060,80),(5060,2280,-370)),
    ('receiver',(4530,2530,-112),(4740,2400,-399)),
    ('north_hills',(5150,5010,165),(2850,16300,550)),
    ('west_hills',(-1520,3970,165),(-12500,8400,500)),
]
frames = [folder/f'{stage}_{row[0]}.png' for row in views]
for frame in frames:
    frame.unlink(missing_ok=True)
elapsed = 0.
index = 0
waiting = False


def tick(delta):
    global elapsed,index,waiting
    elapsed += delta
    if elapsed<5:
        return
    if waiting and frames[index].is_file():
        index += 1
        waiting = False
    if index==len(views) or elapsed>93:
        unreal.log(f'[OuterGroundShots] Captured {index} of {len(views)}')
        unreal.unregister_slate_post_tick_callback(callback)
        try:
            if stage=='after' and index==len(views):
                inventory = folder.parent.parent/'export_asset_manifest.py'
                runpy.run_path(str(inventory),run_name='__main__')
        finally:
            unreal.SystemLibrary.quit_editor()
    elif not waiting:
        _, a, b = views[index]
        a,b = unreal.Vector(*a),unreal.Vector(*b)
        camera.set_actor_location(a,False,True)
        camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a,b),False)
        waiting = True
        unreal.AutomationLibrary.take_high_res_screenshot(1440,900,str(frames[index]),camera,delay=1.25)


callback = unreal.register_slate_post_tick_callback(tick)
