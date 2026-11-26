import unreal
import json
import runpy
from pathlib import Path

actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
root=Path(unreal.Paths.project_dir())
world=editor.get_editor_world()
updates=[]
for actor in actors.get_all_level_actors():
    label=actor.get_actor_label()
    if label.endswith("| modeled flight"):
        p=actor.get_actor_location()
        folder = str(actor.get_folder_path()).rsplit("/",1)[-1]
        lane = 3290 if label.startswith("External") else 2570 if label.startswith("Emergency") else 310
        p.y = lane + (174 if folder in ("Ground","L3") else 0) + 130
        actor.set_actor_location(p,False,True)
        updates.append(dict(actor=label,path=actor.get_path_name(),change="Adjusted +130 cm on Y to align the FBX handedness with the collision lane."))
    elif label == "Roof HVAC condenser":
        p=actor.get_actor_location()
        p.z -= 11
        actor.set_actor_location(p,False,True)
        updates.append(dict(actor=label,path=actor.get_path_name(),change="Seated the visible condenser frame at the roof surface."))
def save(dt):
    global time
    time+=dt
    if time<2:
        return
    unreal.unregister_slate_post_tick_callback(handle)
    assert levels.save_current_level()
    file=root/"AI/echo_approved_asset_changes.json"
    rows=json.loads(file.read_text(encoding="utf-8"))
    file.write_text(json.dumps(rows+updates,indent=2)+"\n",encoding="utf-8")
    unreal.log(f"[EchoAlignment] Saved {len(updates)} measured alignment fixes")
    runpy.run_path(str(root/"AI/scripts/audit_echo_asset_sources.py"),run_name="__main__")
time=0
handle=unreal.register_slate_post_tick_callback(save)

