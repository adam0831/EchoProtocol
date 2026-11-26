"""Remove the source cart's optional untextured mug cluster."""
import json
from pathlib import Path

import unreal

ai = Path(unreal.Paths.project_dir()) / 'AI'
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
scene = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert world.get_name() == 'L_EchoProtocol_Operations'
label = 'Staff coffee service · CoffeeCart_01_mugs'
actors = [actor for actor in scene.get_all_level_actors() if actor.get_actor_label() == label]
assert len(actors) == 1
assert actors[0].get_component_by_class(unreal.StaticMeshComponent).get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION
assert scene.destroy_actor(actors[0])
assert level.save_current_level()
path = ai / 'asset_recovery_placement.json'
records = json.loads(path.read_text(encoding='utf-8'))
records['actions'].append(dict(actor=label, room='L2/Break room / kitchenette',
                               status='removed after source audit',
                               reason='The optional source mugs use a constant color and no provider texture. The original textured cart and other fittings are installed.'))
path.write_text(json.dumps(records, indent=2) + '\n', encoding='utf-8')
unreal.log('[EchowellSource] Removed the optional untextured mug cluster')
unreal.SystemLibrary.quit_editor()
