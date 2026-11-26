"""Record what covers the basement lightwell and bears on its rear edge."""

import json
from collections import Counter
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
V = unreal.Vector


def sample(x, y, high, low):
    contact = unreal.SystemLibrary.line_trace_single_by_profile(
        WORLD, V(x, y, high), V(x, y, low), 'Pawn', True, [],
        unreal.DrawDebugTrace.NONE, True,
    )
    if not contact:
        return dict(actor=None, z_cm=None)
    hit = contact.to_tuple()
    return dict(actor=hit[9].get_actor_label(), z_cm=round(hit[5].z, 2))


def survey():
    assert WORLD.get_name() == 'L_EchoProtocol_Mansion_Landscape'
    plan = json.loads((ROOT / 'docs/floorplans/mansion_basement_outline.json').read_text(encoding='utf-8'))
    bounds = plan['intentional_cutouts']['lightwell_cm']
    x0, y0, x1, y1 = bounds
    floor = plan['basement_finish_z_cm']
    points = [(x, y) for x in range(x0 + 25, x1, 50) for y in range(y0 + 25, y1 + 401, 50)]
    grid = []
    for x, y in points:
        grid.append(dict(
            x_cm=x, y_cm=y, planned_well=y < y1,
            ground_level=sample(x, y, 100, floor + 20),
            below_deck=sample(x, y, -35, floor - 130),
        ))
    deck = Counter(point['ground_level']['actor'] for point in grid if point['planned_well'])
    rear = Counter(point['ground_level']['actor'] for point in grid if not point['planned_well'])
    result = dict(bounds_cm=bounds, sample_spacing_cm=50, ground_cover=deck, rear_approach=rear, points=grid)
    destination = ROOT / 'AI/mansion_lightwell_survey.json'
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    unreal.log(f'[MansionLightwell] {len(grid)} points. Ground cover {deck}; rear approach {rear}')


try:
    survey()
finally:
    unreal.SystemLibrary.quit_editor()
