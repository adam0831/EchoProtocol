"""Place and walk the mansion's existing entry and extraction markers."""

import json
import math
from pathlib import Path
import re
import runpy
import sys
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
COMMAND = unreal.SystemLibrary.get_command_line()
KEY = re.search(r'-MansionMarker=(\w+)', COMMAND)[1]
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V = unreal.Vector
SITES = {
    'enter_front': ('E1', 'Entry', 'Front hall squad start', (940, 110, 0), 90,
                    ((940, -155, 0), (940, 0, 0), (940, 300, 0))),
    'enter_service': ('E2', 'Entry', 'Staff entrance squad start', (4100, 1150, -16), 180,
                      ((3930, 1150, -9), (3830, 1150, -6), (3660, 1150, 0), (3520, 1150, 0))),
    'enter_drain': ('E3', 'Entry', 'Drain entrance squad start', (5290, 1560, -365), 180,
                    ((5160, 1560, -365), (5090, 1560, -365), (4470, 1560, -363))),
    'enter_roof': ('E4', 'Entry', 'Roof walk entry', (2305, 1150, 740), 180,
                   ((2000, 1135, 740), (2000, 1250, 740), (2000, 1350, 740), (2000, 1440, 740))),
    'enter_balcony': ('E5', 'Entry', 'Family terrace entry', (2150, 2430, 380), -90,
                      ((2150, 2360, 380), (2150, 2280, 380), (2150, 2160, 380))),
    'exit_pad': ('X1', 'Extraction', 'Helipad extraction', (5100, 4700, -26), 60,
                 ((4420, 4400, -26), (4800, 4538, -26), (5500, 4970, -26))),
    'exit_drain': ('X5', 'Extraction', 'Culvert extraction at outdoor apron', (5160, 1560, -365), 0,
                   ((4470, 1560, -363), (5090, 1560, -365), (5290, 1560, -365))),
    'exit_garage': ('X4', 'Extraction', 'Central garage apron exit', (3000, -150, -2.03), -90,
                    ((3020, 220, 0), (3000, 110, 0), (3000, 12, 0), (3000, -230, -2.03))),
    'exit_garden': ('X2', 'Extraction', 'Garden stair route from the upstairs terrace', (2250, 2760, 380), 90,
                   ((2150, 2460, 380), (2210, 2570, 380), (2250, 2690, 380), (2265, 2880, 380))),
    'safe_vip': ('H1', 'Hold', 'Safe room waiting spot', (3450, 2110, 380), -90,
                 ((3350, 1720, 380), (3350, 1845, 380), (3350, 1970, 380), (3420, 2030, 380))),
    'fallback_point': ('H2', 'Hold', 'Upper vestibule fallback spot', (3480, 1710, 380), -90,
                       ((3350, 1180, 380), (3350, 1305, 380), (3350, 1440, 380), (3350, 1600, 380), (3350, 1765, 380))),
    'reinforce_spot': ('G2', 'Gate', 'Upper gallery door interaction point', (2340, 1150, 380), 0,
                       ((2190, 1150, 380), (2280, 1150, 380), (2415, 1150, 380), (2510, 1150, 380))),
}
code, kind, label, point, yaw, stops = SITES[KEY]
tag = 'MansionMissionPoint.' + code
rows = []
state = {}
restarting = False


def height(world, sample, ignored):
    x, y, z = sample
    starts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world, V(x, y, z + 35), V(x, y, z - 65), 'Pawn', True,
        [*ignored, *starts], unreal.DrawDebugTrace.NONE, True)
    assert hit, f'Missing walking surface at {sample}'
    result = hit.to_tuple()[5].z
    assert abs(result - z) < 12, (sample, result)
    return result


def install():
    world = EDITOR.get_editor_world()
    assert world.get_name() == MAP.rsplit('/', 1)[-1]
    actors = [actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag(tag)]
    assert len(actors) <= 1 and all(isinstance(actor, unreal.TargetPoint) for actor in actors)
    # The plan heights come from prior physics runs. The editor can trace the
    # landscape below a shallow slab before its game collision is initialized.
    center = V(*point[:2], point[2] + 2.)
    rotation = unreal.Rotator(yaw=yaw)
    if actors:
        marker, = actors
        assert marker.set_actor_rotation(rotation, True)
    else:
        marker = ACTORS.spawn_actor_from_class(unreal.TargetPoint, center, rotation)
    assert marker.set_actor_location(center, False, True)
    unreal.log(f'[MansionMarker] {code} saved at {marker.get_actor_location()}')
    marker.set_actor_label(f'{code} {label}')
    marker.set_folder_path('Mansion/Mission Points/' + kind)
    marker.tags = [tag, 'MansionMissionPoint', 'MansionMissionPoint.' + kind]
    assert unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)
    unreal.SystemLibrary.quit_editor()


def finish(error=None):
    report = ROOT / f'AI/test_runs/mansion_marker_{KEY}.json'
    report.write_text(json.dumps(dict(step=KEY, code=code, label=label, runs=rows, passed=error is None,
                                      error=error), indent=2) + '\n', encoding='utf-8')
    unreal.log('[MansionMarker] ' + KEY + (' PASS' if error is None else ' FAIL\n' + error))
    unreal.unregister_slate_post_tick_callback(callback)
    LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(_delta):
    global restarting
    try:
        world = EDITOR.get_game_world()
        if restarting:
            if world is None:
                state.clear()
                restarting = False
                LEVELS.editor_request_begin_play()
            return
        if world is None:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now < 1.0:
            return
        player = unreal.GameplayStatics.get_player_character(world, 0)
        assert player and player.get_class().get_name() == 'EchoTraversalCharacter'
        movement = player.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            caps = player.get_component_by_class(unreal.CapsuleComponent)
            assert caps.get_scaled_capsule_radius() == 42. and caps.get_scaled_capsule_half_height() == 90.
            marker, = [actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.TargetPoint)
                       if actor.actor_has_tag(tag)]
            assert marker.actor_has_tag('MansionMissionPoint.' + kind)
            marker_at = marker.get_actor_location()
            assert (marker_at.x, marker_at.y) == point[:2]
            ground = height(world, point, [player, marker])
            assert abs(marker_at.z - ground - 2.) < 3., (marker_at, ground)
            standing = V(marker_at.x, marker_at.y, ground + 92.7)
            starts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
            assert not unreal.SystemLibrary.capsule_trace_single_by_profile(
                world, standing, standing + V(0, 0, .2), 42., 90., 'Pawn', False,
                [player, marker, *starts], unreal.DrawDebugTrace.NONE, True), 'Marker obstructed at player height'
            if kind == 'Entry' and KEY != 'enter_front':
                route = (point, *stops)
            else:
                route = (*stops[:-1], point, stops[-1])
            if KEY == 'enter_front':
                route = (stops[0], stops[1], point, stops[2])
            route = [(x, y, height(world, (x, y, z), [player, marker])) for x, y, z in route]
            x, y, z = route[0]
            assert player.set_actor_location(V(x, y, z + 93), False, True)
            movement.stop_movement_immediately()
            state.update(route=route, start=now, index=0, reached=[], marker=[marker_at.x, marker_at.y, marker_at.z])
            return
        if state['index'] == len(state['route']):
            rows.append(dict(run=len(rows) + 1, passed=True, reached=state['reached'], marker_cm=state['marker']))
            previous = sys.argv
            try:
                sys.argv = ['checklist', '--checks-passed', str(len(rows))]
                runpy.run_path(str(ROOT / 'AI/scripts/mansion_live_checklist.py'), run_name='__main__')
            finally:
                sys.argv = previous
            if len(rows) == 5:
                finish()
            else:
                restarting = True
                LEVELS.editor_request_end_play()
            return
        x, y, z = state['route'][state['index']]
        here = player.get_actor_location()
        dx, dy = x - here.x, y - here.y
        distance = math.hypot(dx, dy)
        assert now - state['start'] < 6., f'{code}: player stuck at {here}, trying {(x, y, z)}'
        assert here.z > z - 10, f'{code}: player fell below route at {here}'
        if distance < 6. and abs(here.z - 90. - z) < 6. and movement.is_moving_on_ground():
            movement.stop_movement_immediately()
            state['reached'].append([x, y, round(here.z - 90., 2)])
            state.update(index=state['index'] + 1, start=now)
        elif distance > .1:
            player.add_movement_input(V(dx / distance, dy / distance, 0), min(1., max(.17, distance / 60.)), True)
    except Exception:
        finish(traceback.format_exc())


if '-InstallMansionMarker' in COMMAND:
    try:
        install()
    except Exception:
        unreal.log_error(traceback.format_exc())
        unreal.SystemLibrary.quit_editor()
else:
    callback = unreal.register_slate_post_tick_callback(tick)
    LEVELS.editor_request_begin_play()
