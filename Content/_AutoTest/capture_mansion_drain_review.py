"""Capture the approved mansion map from two standing drainage viewpoints."""

from pathlib import Path

import unreal


ROOT=Path(unreal.Paths.project_dir())/'AI/references'
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V=unreal.Vector
assert EDITOR.get_editor_world().get_name()=='L_EchoProtocol_Mansion_Landscape'
SHOTS=(
    (ROOT/'mansion-culvert-pipe/match_culvert_apron.png',(5349,1618,-197),(5055,1560,-258)),
    (ROOT/'mansion-ditch/match_open_channel.png',(5570,1460,4),(5225,1750,-304)),
)
for path,_,_ in SHOTS:path.unlink(missing_ok=True)
camera=ACTORS.spawn_actor_from_class(unreal.CameraActor,V(*SHOTS[0][1]))
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(81.)
index=0
elapsed=0.
queued=False


def tick(dt):
    global index,elapsed,queued
    elapsed+=dt
    path,position,target=SHOTS[index]
    if elapsed>(8 if index==0 else 3) and not queued:
        location=V(*position)
        camera.set_actor_location(location,False,False)
        camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(location,V(*target)),False)
        unreal.AutomationLibrary.take_high_res_screenshot(1440,810,str(path),camera,delay=.5)
        queued=True
    if path.is_file():
        index+=1
        elapsed=0.
        queued=False
    if index==len(SHOTS) or elapsed>60:
        unreal.unregister_slate_post_tick_callback(callback)
        unreal.SystemLibrary.quit_editor()


callback=unreal.register_slate_post_tick_callback(tick)
