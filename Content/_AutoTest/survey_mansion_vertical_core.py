"""Measure the saved stair and lift core before fitting their landings."""

from collections import Counter
import json
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector


def survey(world):
    assert world.get_name().endswith('L_EchoProtocol_Mansion_Landscape')
    plan = json.loads((ROOT / 'docs/floorplans/mansion_design.json').read_text(encoding='utf-8'))
    actors = []
    for actor in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor):
        component = actor.static_mesh_component
        if not component.static_mesh:
            continue
        center, extent = actor.get_actor_bounds(False)
        low = tuple(round(getattr(center, axis) - getattr(extent, axis), 2) for axis in ('x', 'y', 'z'))
        high = tuple(round(getattr(center, axis) + getattr(extent, axis), 2) for axis in ('x', 'y', 'z'))
        if not all(a <= hi and b >= lo for a, b, lo, hi in zip(low, high, (2350, 1200, -390), (3100, 1920, 780))):
            continue
        actors.append(dict(label=actor.get_actor_label(), mesh=component.static_mesh.get_path_name(),
                           low_cm=low, high_cm=high, collision=str(component.get_collision_profile_name())))

    def support(x, y, z):
        contact = unreal.SystemLibrary.line_trace_single_by_profile(
            world, V(x, y, z + 10), V(x, y, z - 12), 'Pawn', True, [],
            unreal.DrawDebugTrace.NONE, True,
        )
        if not contact:
            return [x, y, None, None]
        hit = contact.to_tuple()
        return [x, y, round(hit[5].z, 2), hit[9].get_actor_label()]

    control = support(3350, 1150, -360)
    assert control[2:] == [-360, 'SM_Mansion_B1_Foundation'], control
    levels = {}
    for level in ('B1', 'G', 'F1', 'R'):
        level_plan = plan['rooms'][level]
        z = round(level_plan['z'] * 100)
        levels[level] = {}
        for key in ('SVC', 'LIFT'):
            room = next(row for row in level_plan['rooms'] if row[0] == key)
            x, y, width, depth = [round(value * 100) for value in room[2:6]]
            grid = [support(a, b, z) for a in range(x + 12, x + width, 25)
                    for b in range(y + 12, y + depth, 25)]
            counts = Counter(row[3] if row[3] else 'clear opening' for row in grid)
            levels[level][key] = dict(z_cm=z, grid=grid, supported_by=counts)
            unreal.log(f'[MansionVerticalCore] {level} {key}: {counts}')
    report = ROOT / 'AI/mansion_vertical_core_survey.json'
    report.write_text(json.dumps(dict(levels=levels, nearby_actors=actors), indent=2) + '\n', encoding='utf-8')
    unreal.log(f'[MansionVerticalCore] Saved measurements for {len(actors)} nearby meshes')


def tick(_delta):
    world = EDITOR.get_game_world()
    if world is None or unreal.GameplayStatics.get_time_seconds(world) < 1:
        return
    unreal.unregister_slate_post_tick_callback(callback)
    try:
        survey(world)
    finally:
        LEVELS.editor_request_end_play()
        unreal.SystemLibrary.quit_editor()


callback = unreal.register_slate_post_tick_callback(tick)
LEVELS.editor_request_begin_play()
