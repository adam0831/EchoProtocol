"""Capture one repeatable eye-height view of each reference room."""
import json
import re
from pathlib import Path

import unreal

root = Path(unreal.Paths.project_dir()) / 'AI/references'
scene = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = editor.get_editor_world()
assert world.get_name() == 'L_EchoProtocol_Operations'
match = re.search(r'-RoomPhotoRound=(\d+)', unreal.SystemLibrary.get_command_line())
round_id = int(match[1]) if match else 1
assert 1 <= round_id <= 5
views = [
    ('lobby', 'Ground reception', (2300,390,167), 63, -2),
    ('office', 'L2 open office', (760,1740,567), 105, -2),
    ('server-hall', 'L3 raised-floor aisle', (430,1830,985), 72, -2),
    ('stairwell', 'B1 northeast fire stair', (3030,2550,-233), 34, 2),
    ('meeting-room', 'L2 meeting room', (1264,1790,567), 72, -2),
    ('break-room', 'L2 staff kitchenette', (3440,150,567), 67, -3),
    ('restrooms', 'Ground stacked restroom', (1940,2452,167), 22, -2),
    ('elevator-lobby', 'Ground passenger lift lobby', (2025,1745,167), 56, 0),
    ('noc', 'L3 network operations control', (1580,2070,967), 90, -2),
    ('plant-room', 'B1 mechanical plant', (710,1790,-233), 102, -2),
    ('utility-tunnel', 'B1 storm access utility tunnel', (-1750,1500,-233), 0, 0),
    ('loading-dock', 'Ground loading dock', (4140,150,167), 65, 0),
    ('roof', 'Roof plant maintenance side', (3780,1360,1367), -76, -4),
    ('exterior', 'South visitor approach', (3250,-3180,151), 98, 1),
]
selected = re.search(r'-RoomPhotoOnly=([\w,-]+)', unreal.SystemLibrary.get_command_line())
detail = '-RoomPhotoAlarmDetail' in unreal.SystemLibrary.get_command_line()
queue = [('stairwell','B1 northeast fire alarm', (3290,2210,-233),90,-16)] if detail else [
    row for row in views if not selected or row[0] in selected[1].split(',')]
assert queue
state = dict(i=0,age=0.0,camera=None,busy=False,frames=[])


def capture(dt):
    if state['busy']:
        return
    state['busy'] = True
    try:
        run(dt)
    finally:
        state['busy'] = False


def run(dt):
    state['age'] += dt
    if state['camera']:
        target = state['target']
        if not target.is_file():
            if state['age'] < 24:
                return
            unreal.log_error(f'[RoomReferences] Capture timed out for {target}')
            unreal.unregister_slate_post_tick_callback(handle)
            unreal.SystemLibrary.quit_editor()
            return
        camera = state['camera']
        state['camera'] = None
        scene.destroy_actor(camera)
        unreal.log(f"[RoomReferences] Captured {target.parent.name}/{target.name}")
    if state['i'] == len(queue):
        if not detail:
            index = root/f'round_{round_id:02d}_camera.json'
            saved = json.loads(index.read_text(encoding='utf-8')) if index.is_file() else []
            updated = {row['room']:row for row in saved+state['frames']}
            index.write_text(json.dumps([updated[v[0]] for v in views if v[0] in updated],indent=2)+'\n',encoding='utf-8')
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.quit_editor()
        return
    if state['age'] < (3.5 if state['i']==0 else 1.25):
        return
    room, area, position, yaw, pitch = queue[state['i']]
    folder = root / room
    folder.mkdir(parents=True, exist_ok=True)
    target = folder/('alarm_detail.png' if detail else f'game_{round_id:02d}.png')
    target.unlink(missing_ok=True)
    camera = scene.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(*position),
        unreal.Rotator(yaw=yaw,pitch=pitch),transient=True)
    assert camera
    state['frames'].append(dict(room=room,area=area,camera_cm=position,yaw=yaw,pitch=pitch,file=target.name))
    state.update(i=state['i']+1,age=0.0,camera=camera,target=target)
    unreal.AutomationLibrary.take_high_res_screenshot(1440,810,str(target),camera,delay=.4)


handle = unreal.register_slate_post_tick_callback(capture)
