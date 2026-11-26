"""Fit the basement structure into the estate and save the staged grade."""

import json
from pathlib import Path
import re
import runpy
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
BASEMENT = '/Game/EchoProtocol/Mansion/Basement'
PILOT = '/Game/EchoProtocol/Mansion/Pilot'
DOORS = '/Game/Assets/PolyHaven/MansionBasement/Doors'
STAGE = re.search(r'-EstateCheckpoint=(drain|stair|garden)', unreal.SystemLibrary.get_command_line())[1]
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LIB = unreal.EditorAssetLibrary
V = unreal.Vector
world = EDITOR.get_editor_world()
elapsed = 0
applied = False
busy = False


def spawn(cls, position, label, role, rotation=None):
    actor = ACTORS.spawn_actor_from_class(cls, V(*position), rotation or unreal.Rotator())
    assert actor, label
    actor.set_actor_label(label)
    actor.set_folder_path('Mansion/Joined basement' if role == 'EstateBasement' else 'Mansion/Lower service stairs')
    actor.tags = [role]
    return actor


def place(folder, name, position, role, yaw=0, movable=False):
    mesh = LIB.load_asset(f'{folder}/{name}')
    assert mesh and mesh.get_num_triangles(0) > 12, name
    actor = spawn(unreal.StaticMeshActor, position, name, role, unreal.Rotator(yaw=yaw))
    component = actor.static_mesh_component
    assert component.set_static_mesh(mesh), name
    component.set_collision_profile_name('BlockAll')
    if movable:
        component.set_mobility(unreal.ComponentMobility.MOVABLE)
    return actor


def add_parts(stage):
    role = 'EstateBasement' if stage == 'drain' else 'EstateStair'
    for actor in ACTORS.get_all_level_actors():
        if role in [str(tag) for tag in actor.tags]:
            assert ACTORS.destroy_actor(actor)
    source = json.loads((ROOT / 'SourceArt/MansionBasement/geometry.json').read_text(encoding='utf-8'))
    pieces = {
        'drain': ('SM_Mansion_B1_Foundation', 'SM_Mansion_B1_ExteriorWall',
                  'SM_Mansion_E3_Lining', 'SM_Mansion_B1_WideDoorPartition'),
        'stair': ('SM_Mansion_B1_StairCore', 'SM_Mansion_G_ServiceLanding', 'SM_Mansion_G_ServiceLandingGuard'),
    }
    if stage == 'stair':
        approach = runpy.run_path(str(ROOT / 'AI/scripts/fit_mansion_ditch_crossing.py'),
                                  run_name='mansion_approach_components')
        for name in pieces[stage]:
            approach['structure_mesh'](name, 'Plaster' if name.endswith('Guard') else 'Concrete')
    for name in pieces[stage]:
        place(BASEMENT, name, source[name]['origin_cm'], role)
    if stage == 'drain':
        for name, yaw, y in (('Frame', 90, 1150), ('Left', 0, 1075), ('Right', 180, 1225)):
            place(DOORS, 'SM_Mansion_WideDoor' + name, (2400, y, -360), role, yaw, name != 'Frame')
        for x in (3900, 4460, 4820):
            actor = spawn(unreal.PointLight, (x, 1560, -146), f'E3 review light {x}', role)
            light = actor.get_component_by_class(unreal.PointLightComponent)
            light.set_editor_property('intensity', 120.)
            light.set_editor_property('attenuation_radius', 410.)
        start = spawn(unreal.PlayerStart, (5240, 1560, -272), 'E3 drain apron start', role,
                      unreal.Rotator(yaw=180))
        start.set_editor_property('player_start_tag', 'E3')
    else:
        kit = json.loads((ROOT / 'SourceArt/MansionPilot/geometry.json').read_text(encoding='utf-8'))
        parts = [entry for entry in kit if entry['name'].startswith('SM_Pilot_Lower_')]
        assert len(parts) == 10
        for item in parts:
            x, y, z = item['origin_cm']
            place(PILOT, item['name'], (2800-y, 1370+x-400, z), role, 90)
        start = spawn(unreal.PlayerStart, (2687, 1110, -267), 'Service stairs start', role, unreal.Rotator(yaw=90))
        start.set_editor_property('player_start_tag', 'ServiceStairs')


def tick(delta):
    global elapsed, applied, busy
    if busy:
        return
    busy = True
    try:
        elapsed += delta
        if not applied and elapsed >= 4:
            assert world.get_name() == MAP.rsplit('/', 1)[1], world.get_name()
            if STAGE != 'garden':
                add_parts(STAGE)
            assert len(unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Landscape)) == 1
            unreal.SystemLibrary.execute_console_command(world, 'Faultline.EstateRegrade')
            applied = True
            elapsed = 0
        if applied and elapsed >= 6:
            assert unreal.EditorLoadingAndSavingUtils.save_map(world, MAP), 'Could not save joined landscape map'
            unreal.log(f'[MansionCheckpoint] Saved {STAGE}')
            stop()
    except Exception:
        unreal.log_error(traceback.format_exc())
        stop()
    finally:
        busy = False


def stop():
    unreal.unregister_slate_post_tick_callback(callback)
    unreal.SystemLibrary.quit_editor()


callback = unreal.register_slate_post_tick_callback(tick)
