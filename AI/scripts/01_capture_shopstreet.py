"""Capture six fixed views of the current Unreal level."""
from pathlib import Path

import os

import unreal

SHOTS = {
    "Shot_01": ((800, -610, 170), (0, 90), 85),
    "Shot_02": ((325, 200, 170), (-4, 0), 75),
    "Shot_03": ((1550, -200, 470), (-14, 166), 80),
    "Shot_04": ((1050, -80, 50), (4, -133), 85),
    "Shot_05": ((-470, -470, 170), (0, 45), 75),
    "Shot_06": ((800, -2500, 2500), (-45, 90), 80),
}
shopstreet = os.getenv("FAULTLINE_SHOT_MAP") == "shopstreet"
if shopstreet:
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not levels.load_level("/Game/Maps/L_Xinyi_ShopStreet"):
        raise RuntimeError("Cannot open the Shop Street map.")
    SHOTS = {
        "Shot_01": ((1060, 3010, 170), (2, 10), 85),
        "Shot_02": ((690, 3660, 170), (-4, -111), 80),
        "Shot_03": ((4200, 3640, 790), (-21, -109), 85),
        "Shot_04": ((1080, 3130, 50), (4, 5), 82),
        "Shot_05": ((1900, 3300, 170), (0, 45), 75),
        "Shot_06": ((3900, -480, 2500), (-45, 90), 108),
    }

editor = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = editor.get_all_level_actors()
folders = {str(actor.get_folder_path()).strip("/").split("/")[-1] for actor in actors}
if not shopstreet and not {"House_A", "House_B"} <= folders:
    raise RuntimeError("Open the existing starter sample level containing House_A and House_B.")
existing = {}
for name in SHOTS:
    matches = [actor for actor in actors if actor.get_actor_label() == name]
    if len(matches) > 1 or (matches and (
        not isinstance(matches[0], unreal.CameraActor)
        or str(matches[0].get_folder_path()) != "AI_Shots"
    )):
        raise RuntimeError(f"Conflicting actor label: {name}")
    if matches:
        existing[name] = matches[0]

cameras = {}
with unreal.ScopedEditorTransaction("Prepare six baseline graphics cameras"):
    for name, (position, (pitch, yaw), fov) in SHOTS.items():
        location = unreal.Vector(*position)
        rotation = unreal.Rotator(pitch=pitch, yaw=yaw)
        camera = existing.get(name) or editor.spawn_actor_from_class(unreal.CameraActor, location, rotation)
        if camera is None:
            raise RuntimeError(f"Could not create {name}")
        camera.modify()
        camera.set_actor_label(name)
        camera.set_folder_path("AI_Shots")
        camera.set_actor_hidden_in_game(True)
        camera.set_actor_location(location, False, False)
        camera.set_actor_rotation(rotation, False)
        component = camera.get_component_by_class(unreal.CameraComponent)
        component.modify()
        component.set_field_of_view(fov)
        component.set_editor_property("aspect_ratio", 16 / 9)
        cameras[name] = camera

out = Path(unreal.Paths.project_dir()) / ("AI/screenshots/shopstreet/iter_00" if shopstreet else "AI/screenshots/iter_00")
out.mkdir(parents=True, exist_ok=True)
queue = iter(cameras.items())
state = {"task": None, "busy": False}


def capture_next(dt):
    if state['busy']:
        return
    state['busy'] = True
    try:
        if state["task"] is not None:
            state["elapsed"] += dt
            file = state["file"]
            if not (state["task"].is_task_done() and file.is_file()
                    and file.stat().st_mtime_ns != state["previous_stamp"]):
                if state["elapsed"] > 60:
                    raise RuntimeError(f"Timed out writing {file}. Keep the Perspective viewport active.")
                return
            with file.open("rb") as screenshot:
                header = screenshot.read(24)
            if (header[:8] != b"\x89PNG\r\n\x1a\n"
                    or int.from_bytes(header[16:20], "big") != 1920
                    or int.from_bytes(header[20:24], "big") != 1080):
                raise RuntimeError(f"Unexpected screenshot format or resolution: {file}")
            unreal.log(f"[Graphics baseline] {file}")

        entry = next(queue, None)
        if entry is None:
            unreal.unregister_slate_post_tick_callback(handle)
            unreal.log("[Graphics baseline] Six shots captured. Save the map to retain the cameras.")
            return
        name, camera = entry
        file = out / (name + ".png")
        previous_stamp = file.stat().st_mtime_ns if file.exists() else 0
        task = unreal.AutomationLibrary.take_high_res_screenshot(
            1920, 1080, str(file), camera, delay=2.0)
        if task is None:
            raise RuntimeError(f"Unreal did not start the screenshot for {name}")
        state.update(task=task, file=file, elapsed=0.0, previous_stamp=previous_stamp)
    except Exception as exc:
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.log_error(f"[Graphics baseline] {exc}")
    finally:
        state["busy"] = False


handle = unreal.register_slate_post_tick_callback(capture_next)
