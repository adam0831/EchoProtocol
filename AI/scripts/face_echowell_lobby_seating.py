"""Turn both native lobby chairs toward the table without moving their footprints."""
import json
from pathlib import Path

import unreal

root=Path(unreal.Paths.project_dir())
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_name()=='L_EchoProtocol_Operations'
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
changes_path=root/'AI/echowell_approved_changes.json'
changes=json.loads(changes_path.read_text(encoding='utf-8'))
placements=json.loads((root/'AI/echowell_build.json').read_text(encoding='utf-8'))['placements']
chairs={row['label']:row for row in placements if row['key']=='modern_arm_chair_01'}
assert len(chairs)==2
records=[]
for actor in scene.get_all_level_actors():
    label=actor.get_actor_label()
    if label not in chairs:
        continue
    mesh=actor.get_component_by_class(unreal.StaticMeshComponent).get_editor_property('static_mesh')
    bounds=mesh.get_bounding_box()
    midpoint=(bounds.min+bounds.max)/2.0
    x,y,z=chairs[label]['position_cm']
    yaw=actor.get_actor_rotation().yaw
    # The native seat faces its local +Y. Yaw 90 points that axis toward the table.
    actor.set_actor_rotation(unreal.Rotator(yaw=90),False)
    assert actor.set_actor_location(unreal.Vector(x+midpoint.y,y-midpoint.x,z-bounds.min.z),False,True)
    records.append(dict(action='orientation',actor=label,room='Ground/Reception and security',
                        position_cm=[x,y,z],before_yaw=yaw,after_yaw=90,reason='Face the visitor table'))
assert len(records)==2
assert level.save_current_level()
changes_path.write_text(json.dumps(changes+records,indent=2)+'\n',encoding='utf-8')
unreal.log('[ApprovedSeating] Saved two source chairs facing the lounge table')
unreal.SystemLibrary.quit_editor()
