import json
import math
from pathlib import Path
import unreal

root = Path(unreal.Paths.project_dir()).resolve()
manifest = json.loads((root/'AI'/'asset_manifest.json').read_text(encoding='utf-8'))
catalog = {row.get('original_name', row['desc']): row for row in manifest['assets'] if row['size_cm']}
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert levels.load_level('/Game/Maps/L_Xinyi_CivicPlaza')
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
placed = {actor.get_actor_label(): actor for actor in actors.get_all_level_actors()}
director = placed['Mission | Rain Aftermath']
mesh_editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

def mesh_for(name):
    row = catalog[name]
    assert row['size_cm'][2] > 0
    mesh = unreal.load_asset(row['path'])
    assert isinstance(mesh, unreal.StaticMesh), row['path']
    return mesh

def install(label, name, x, y, floor, yaw=0, solid=True):
    mesh = mesh_for(name)
    bounds = mesh.get_bounding_box()
    local = (bounds.min + bounds.max) * 0.5
    angle = math.radians(yaw)
    position = unreal.Vector(x - local.x*math.cos(angle) + local.y*math.sin(angle),
                             y - local.x*math.sin(angle) - local.y*math.cos(angle),
                             floor - bounds.min.z)
    rotation = unreal.Rotator(pitch=0, yaw=yaw, roll=0)
    actor = placed.get(label) or actors.spawn_actor_from_class(unreal.StaticMeshActor, position, rotation)
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(mesh) or component.get_editor_property('static_mesh') == mesh
    for slot in range(component.get_num_materials()):
        component.set_material(slot, None)
    actor.set_actor_scale3d(unreal.Vector(1,1,1))
    actor.set_actor_location(position, False, False)
    actor.set_actor_rotation(rotation, False)
    actor.set_actor_label(label)
    actor.set_folder_path('Environment/Poly Haven')
    component.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
    if solid and name.startswith('concrete_road_barrier'):
        body = mesh.get_editor_property('body_setup')
        body.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    return actor

covers = list(director.get_editor_property('covers'))
for index in range(1, 5):
    label = f'Road barrier {index:02d}'
    old = placed[label]
    p = old.get_actor_location()
    extension = placed.get(label + ' extension')
    if extension:
        left_center = old.get_actor_bounds(False)[0]
        right_center = extension.get_actor_bounds(False)[0]
        p = (left_center + right_center) * 0.5
    for n, offset in enumerate((-83, 83)):
        part = install(label if n == 0 else label+' extension', 'concrete_road_barrier_02_1k', p.x+offset,p.y,5)
        if part not in covers:
            covers.append(part)

for i,(x,y) in enumerate([(-4420,-7200),(-2800,-7100),(-1100,-6800),(-900,-1200),(1350,-1200),(2800,2800),(5300,4500)]):
    install(f'Plaza | Street lamp {i+1}', 'street_lamp_02_1k', x,y,5, 90 if i%2 else -90, False)
for i,(x,y) in enumerate([(-1300,-1800),(1400,-1800),(2100,2700)]):
    install(f'Plaza | Bench {i+1} seat', 'seat', x,y,49,solid=False)
    for sign in (-1,1):
        install(f'Plaza | Bench {i+1} support {sign}', 'legs_single', x+sign*83,y,5,solid=False)

# Assemble the street-facing entrance from full-size 3 m modules.
# Keep the existing building footprint behind the facade as the gameplay boundary.
for level in range(2):
    for bay in range(-5,6):
        door = level == 0 and bay in (-1,0,1)
        shell = 'wall_door_centered_large_01' if door else 'wall_window_centered_double_01'
        inset = 'door_centered_large_01' if door else 'window_centered_double_01'
        x,y,z = 2370, -6100+bay*300, 5+level*300
        install(f'Mall Entrance | L{level} bay {bay} shell', shell,x,y,z,90,False)
        install(f'Mall Entrance | L{level} bay {bay} glazing', inset,x-8,y,z+(0 if door else 52),90,False)

# The imported kit is a facade, so retain the collision footprint and remove its front-facing proxy from view.
mall = placed['Mall mass | west']
mall.set_actor_hidden_in_game(True)
mall.set_actor_location(unreal.Vector(3360,-6100,950),False,False)
mall.set_actor_scale3d(unreal.Vector(19,33,19))
# Keep the proxy from casting shadows through the new frontage.
mall.get_component_by_class(unreal.StaticMeshComponent).set_cast_shadow(False)
director.set_editor_property('covers', covers)
director.rebuild_mission_navigation()
assert levels.save_current_level()
unreal.log('[PlazaArt] Saved natural-scale facade, street furniture and replacement cover')

