"""Add source-backed light fixtures to both occupied fire-stair landings."""
import json
from pathlib import Path

import unreal

root = Path(unreal.Paths.project_dir())
report_path = root / 'AI/echowell_build.json'
report = json.loads(report_path.read_text(encoding='utf-8'))
scene = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_name() == 'L_EchoProtocol_Operations'
V = unreal.Vector
source = next(row for row in report['placements'] if row['key'] == 'fluorescent')
mesh = unreal.EditorAssetLibrary.load_asset(source['asset'])
assert mesh
bounds = mesh.get_bounding_box()
center = (bounds.min + bounds.max) / 2.0
fixtures = []
for floor, z in (('B1', -400), ('Ground', 0), ('L2', 400), ('L3', 800)):
    for name, x, y in (('Stair A', 150, 625), ('Stair B', 3000, 2780)):
        ceiling = z + 375
        has_deck = any(
            item['name'] == 'Structural deck'
            and lo[2] == ceiling
            and lo[0] <= x - 46 <= x + 46 <= hi[0]
            and lo[1] <= y - 3 <= y + 3 <= hi[1]
            for item in report['geometry'] for lo, hi in (item['entry'],)
        )
        assert has_deck, f'No deck supports the {floor} {name} fixture'
        fixtures.append((floor,name,x,y,ceiling))

labels = {actor.get_actor_label() for actor in scene.get_all_level_actors()}
for floor, name, x, y, ceiling in fixtures:
    label = f'Ceiling fixture · {floor} {name} landing'
    if label in labels:
        continue
    folder = f'Echowell Operations/{floor}/Fire stairs'
    fixture = scene.spawn_actor_from_class(unreal.StaticMeshActor, V(x-center.x,y-center.y,ceiling-bounds.max.z))
    fixture.set_actor_label(label)
    fixture.set_folder_path(folder)
    comp = fixture.get_component_by_class(unreal.StaticMeshComponent)
    assert comp.set_static_mesh(mesh)
    comp.set_collision_profile_name('BlockAll')
    lamp = scene.spawn_actor_from_class(unreal.PointLight, V(x,y,ceiling-22))
    lamp.set_actor_label(f'Fixture lamp · {floor} {name} landing')
    lamp.set_folder_path(folder)
    lamp.tags = [unreal.Name('Circuit:' + ('Basement' if floor == 'B1' else floor))]
    comp = lamp.get_component_by_class(unreal.PointLightComponent)
    comp.set_editor_property('mobility', unreal.ComponentMobility.MOVABLE)
    comp.set_editor_property('intensity', 150.0)
    comp.set_editor_property('attenuation_radius', 620.0)
    comp.set_editor_property('use_temperature', True)
    comp.set_editor_property('temperature', 3900.0 if floor == 'B1' else 4300.0)
    comp.set_editor_property('cast_shadows', True)
    report['placements'].append(dict(source, room=folder, label=label, position_cm=[x,y,ceiling]))

assert levels.save_current_level()
report['visual_review'].append('Mounted eight provider fixtures at verified structural ceilings near the fire-stair landings and wired the light sources to their floor circuits.')
report_path.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
unreal.log('[EchowellEgress] Saved eight fitted and supported fire-stair lights')
unreal.SystemLibrary.quit_editor()
