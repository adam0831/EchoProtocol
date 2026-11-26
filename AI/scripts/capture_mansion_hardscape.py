"""Capture fixed review angles before and after fitting the hardscape."""

from pathlib import Path
import re
import unreal

where = re.search(r'-HardscapeCapture=(before|drive|walk|helipad)',unreal.SystemLibrary.get_command_line())[1]
folder = Path(unreal.Paths.project_dir())/'AI/references/mansion-hardscape'
folder.mkdir(parents=True,exist_ok=True)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
camera = actors.spawn_actor_from_class(unreal.CameraActor,unreal.Vector())
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(76)
all_views = {
    'drive':[('gate',(1000,-3830,165),(1010,-2020,0)),('court',(960,-735,205),(1700,-150,0))],
    'walk':[('garden',(-1910,3130,161),(730,3130,-3)),('pool',(-1430,2950,310),(-610,3500,-10)),
            ('terrace',(305,2930,165),(2610,3500,-5)),('service',(4000,1140,156),(5550,1220,-135))],
    'helipad':[('pad',(4170,4390,290),(5330,4870,-27)),('edge',(4030,4380,153),(5100,4700,-27))],
}
views = sum(all_views.values(),[]) if where=='before' else all_views[where]
files = [folder/f'{where}_{name}.png' for name,*_ in views]
for f in files:
    f.unlink(missing_ok=True)
elapsed = 0.
i = 0
waiting = False


def tick(delta):
    global elapsed,i,waiting
    elapsed += delta
    if elapsed<5:
        return
    if waiting and files[i].is_file():
        i += 1
        waiting = False
    if i==len(views) or elapsed>91:
        unreal.log(f'[HardscapeShots] {where} {i} of {len(views)}')
        unreal.unregister_slate_post_tick_callback(callback)
        unreal.SystemLibrary.quit_editor()
    elif not waiting:
        _, pos, target = views[i]
        a,b = unreal.Vector(*pos),unreal.Vector(*target)
        camera.set_actor_location(a,False,True)
        camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a,b),False)
        waiting = True
        unreal.AutomationLibrary.take_high_res_screenshot(1440,900,str(files[i]),camera,delay=1.15)


callback = unreal.register_slate_post_tick_callback(tick)
