"""Remove the incompatible lanterns identified in the exterior visual review."""
import json
from pathlib import Path

import unreal

ai = Path(unreal.Paths.project_dir()) / 'AI'
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert world.get_name() == 'L_EchoProtocol_Operations'
fitting_path = ai / 'asset_recovery_placement.json'
layout_path = ai / 'echowell_build.json'
fitting = json.loads(fitting_path.read_text(encoding='utf-8'))
layout = json.loads(layout_path.read_text(encoding='utf-8'))
labels = {item['label'] for item in fitting['installed'] if item['key'] == 'street_lamp_01'}
assert len(labels) == 2
removed = [actor for actor in actors.get_all_level_actors()
           if any(actor.get_actor_label() == label or actor.get_actor_label().startswith(label + ' ·') for label in labels)]
assert len(removed) >= 2
for actor in removed:
    assert actors.destroy_actor(actor)
assert level.save_current_level()

fitting['installed'] = [item for item in fitting['installed'] if item['label'] not in labels]
for label in sorted(labels):
    fitting['actions'].append(dict(actor=label, room='Site/Public plaza and pedestrian approach',
                                   status='removed after visual review',
                                   reason='Ornate cast-iron lantern conflicts with the modern corporate site.'))
layout['placements'] = [item for item in layout['placements'] if item['label'] not in labels]
for path, data in ((fitting_path, fitting), (layout_path, layout)):
    path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
unreal.log(f'[EchowellExterior] Removed {len(labels)} ornate lantern groups')
unreal.SystemLibrary.quit_editor()
