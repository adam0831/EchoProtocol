"""Capture comparable native Unreal views of the sample at player eye height."""
from pathlib import Path
import unreal

AI=Path(unreal.Paths.project_dir())/'AI'
out=AI/'references/mansion-free-pilot'
out.mkdir(parents=True,exist_ok=True)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
camera=scene.spawn_actor_from_class(unreal.CameraActor,unreal.Vector())
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(78)
views=[
    ('01_door',(282,165,170),(171,394,144)),
    ('02_window',(345,170,170),(178,-19,133)),
    ('03_upper_stair',(260,129,170),(647,165,280)),
    ('04_lower_stair',(775,121,-10),(392,270,-90)),
]
elapsed=0.0
waiting=None
index=0
for name,_,_ in views:
    (out/f'{name}.png').unlink(missing_ok=True)


def finish():
    unreal.unregister_slate_post_tick_callback(callback)
    unreal.SystemLibrary.quit_editor()


def tick(delta):
    global elapsed,waiting,index
    elapsed += delta
    if elapsed>135:
        unreal.log_error('Pilot screenshot timeout')
        finish()
        return
    if elapsed<7:
        return
    if waiting is not None:
        if not waiting.is_file():
            return
        waiting=None
        index+=1
    if index==len(views):
        unreal.log('[MansionPilot] Captured four review angles')
        finish()
        return
    name,eye,target=views[index]
    a,b=unreal.Vector(*eye),unreal.Vector(*target)
    camera.set_actor_location(a,False,True)
    camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a,b),False)
    waiting=out/f'{name}.png'
    unreal.AutomationLibrary.take_high_res_screenshot(1440,900,str(waiting),camera,delay=1.5)


callback=unreal.register_slate_post_tick_callback(tick)
