"""Render the oak on an approved preview mesh in a disposable editor session."""
import json
from pathlib import Path

import unreal

root = Path(unreal.Paths.project_dir())/'AI'
manifest = json.loads((root/'asset_manifest.json').read_text(encoding='utf-8'))['assets']
row = next(item for item in manifest if item['id']=='modern_coffee_table_01_1k' and item['size_cm'])
assert row['source']=='https://polyhaven.com/a/modern_coffee_table_01'
mesh = unreal.EditorAssetLibrary.load_asset(row['path'])
setting = json.loads((root/'mansion_oak_finish.json').read_text(encoding='utf-8'))
material = unreal.EditorAssetLibrary.load_asset(setting['path'])
assert material and mesh
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V = unreal.Vector
origin = V(5640,1475,-135)
sample = actors.spawn_actor_from_class(unreal.StaticMeshActor,origin)
sample.set_actor_label('Temporary oak material preview')
component = sample.get_component_by_class(unreal.StaticMeshComponent)
assert component.set_static_mesh(mesh)
for slot in range(component.get_num_materials()):
    component.set_material(slot,material)
bounds = mesh.get_bounding_box()
centre = origin+(bounds.min+bounds.max)*.5
camera_pos = V(centre.x+36,centre.y,origin.z+bounds.max.z+100)
camera = actors.spawn_actor_from_class(unreal.CameraActor,camera_pos,unreal.Rotator(pitch=-71,yaw=180))
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(75)
output = root/'references/mansion-oak/sample.png'
output.unlink(missing_ok=True)
time = 0.0
requested = False


def tick(dt):
    global time,requested
    time += dt
    if time>8 and not requested:
        requested = True
        unreal.AutomationLibrary.take_high_res_screenshot(1440,810,str(output),camera,delay=.5)
    if time>40 or output.is_file():
        unreal.unregister_slate_post_tick_callback(callback)
        if output.is_file():
            unreal.log('[MansionOak] Captured the temporary preview mesh without saving it to the map')
        else:
            unreal.log_error('Oak preview screenshot timed out')
        unreal.SystemLibrary.quit_editor()


callback = unreal.register_slate_post_tick_callback(tick)
