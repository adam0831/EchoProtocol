"""Capture the blocker work at player height and a closer outlet angle."""
from pathlib import Path
import re
import unreal

mode=re.search(r'-BlockerCapture=(basement|outside)',unreal.SystemLibrary.get_command_line())[1]
out=Path(unreal.Paths.project_dir())/'AI/references/mansion-blockers'
out.mkdir(parents=True,exist_ok=True)
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
camera=scene.spawn_actor_from_class(unreal.CameraActor,unreal.Vector())
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(74)
views={
    'basement':[
        ('wide_door',(2160,1150,-190),(2450,1150,-202)),
        ('walkable_drain',(3780,1560,-190),(5090,1560,-207)),
    ],
    'outside':[
        ('service_entry',(3950,1150,161),(3590,1150,138)),
        ('water_outlet',(5000,2490,-200),(4980,2360,-362)),
    ],
}[mode]
elapsed=0
current=0
waiting=None
for name,_,_ in views:
    (out/f'{name}.png').unlink(missing_ok=True)


def stop():
    unreal.unregister_slate_post_tick_callback(callback)
    unreal.SystemLibrary.quit_editor()


def tick(delta):
    global elapsed,current,waiting
    elapsed+=delta
    if elapsed<7:
        return
    if elapsed>105:
        unreal.log_error('Blocker screenshot capture timed out')
        stop()
        return
    if waiting is not None:
        if not waiting.is_file():
            return
        waiting=None
        current+=1
    if current==len(views):
        unreal.log('[MansionBlockers] Captured all views')
        stop()
        return
    name,a,b=views[current]
    a,b=unreal.Vector(*a),unreal.Vector(*b)
    camera.set_actor_location(a,False,True)
    camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a,b),False)
    waiting=out/f'{name}.png'
    unreal.AutomationLibrary.take_high_res_screenshot(1440,900,str(waiting),camera,delay=1.5)


callback=unreal.register_slate_post_tick_callback(tick)
