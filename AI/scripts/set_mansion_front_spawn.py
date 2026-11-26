"""Place the default player at the entrance defined on the current mansion plan."""

import json
from pathlib import Path
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
V = unreal.Vector


def place():
    world = EDITOR.get_editor_world()
    assert world.get_name() == MAP.rsplit('/', 1)[-1], world.get_name()
    plan = json.loads((ROOT / 'docs/floorplans/mansion_design.json').read_text(encoding='utf-8'))
    _, x, y = next(row for row in plan['hooks']['G'] if row[0] == 'E1')
    x, y = x * 100, y * 100
    starts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
    spawn, = [actor for actor in starts if str(actor.get_editor_property('player_start_tag')) == 'Lobby']
    slab, = [actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor)
            if actor.static_mesh_component.static_mesh
            and actor.static_mesh_component.static_mesh.get_name() == 'SM_Mansion_FrontHallSlab']
    origin, extent = slab.get_actor_bounds(False)
    assert abs(x - origin.x) < extent.x and abs(y - origin.y) < extent.y
    assert abs(origin.z + extent.z) < .65, (origin, extent)
    assert spawn.set_actor_location(V(x, y, origin.z + extent.z + 93), False, True)
    assert spawn.set_actor_rotation(unreal.Rotator(yaw=90), True)
    spawn.set_actor_label('Lobby player start')
    spawn.set_folder_path('Mansion/Front hall')
    assert unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)
    unreal.log(f'[FrontSpawn] Saved the planned point X{x:g} Y{y:g}')


try:
    place()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
