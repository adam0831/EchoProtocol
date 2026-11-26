"""Capture matching views of the paint and its transition into the hills."""

from pathlib import Path
import re
import unreal

phase = re.search(r'-FinishCapture=(before|lawn|garden|hills)',unreal.SystemLibrary.get_command_line())[1]
folder = Path(unreal.Paths.project_dir())/'AI/references/mansion-ground-finish'
folder.mkdir(parents=True,exist_ok=True)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
camera = actors.spawn_actor_from_class(unreal.CameraActor,unreal.Vector())
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(80)
all_views = {
    'lawn': [('lawn',(-1760,1330,166),(-280,2230,-2)),
             ('north_lawn',(2500,3850,161),(200,4950,-5))],
    'garden': [('garden',(-1880,3010,167),(1720,3240,-50)),
               ('beds',(-1400,3100,455),(-710,3490,-5)),
               ('service',(4370,1110,137),(5580,1370,-173))],
    'hills': [('north_hills',(5150,5010,167),(2850,16300,380)),
              ('west_hills',(-1520,3970,166),(-12500,8400,340)),
              ('foothill',(8050,4725,65),(18600,6000,870))],
}
views = sum(all_views.values(),[]) if phase=='before' else all_views[phase]
paths = [folder/f'{phase}_{name}.png' for name,*_ in views]
for path in paths:
    path.unlink(missing_ok=True)
time = 0.
index = 0
pending = False


def tick(delta):
    global time,index,pending
    time += delta
    if time<5:
        return
    if pending and paths[index].is_file():
        index += 1
        pending = False
    if index==len(views) or time>96:
        unreal.log(f'[GroundFinishShots] {phase} {index} of {len(views)}')
        unreal.unregister_slate_post_tick_callback(callback)
        unreal.SystemLibrary.quit_editor()
        return
    if not pending:
        _, position, target = views[index]
        a,b = unreal.Vector(*position),unreal.Vector(*target)
        camera.set_actor_location(a,False,True)
        camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a,b),False)
        pending = True
        unreal.AutomationLibrary.take_high_res_screenshot(1400,875,str(paths[index]),camera,delay=1.4)


callback = unreal.register_slate_post_tick_callback(tick)
