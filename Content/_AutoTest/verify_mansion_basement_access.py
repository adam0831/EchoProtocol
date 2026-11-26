"""Walk from the real lobby spawn through the basement and back in five fresh games."""

import json
import math
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
COMMAND_LINE = unreal.SystemLibrary.get_command_line()
BASEMENT_FINISHES = '-MansionBasementFinishes' in COMMAND_LINE
PLANT_ROOF_ACCESS = BASEMENT_FINISHES or '-MansionPlantRoofAccess' in COMMAND_LINE
SERVICE_ROOF_ACCESS = PLANT_ROOF_ACCESS or '-MansionServiceRoofAccess' in COMMAND_LINE
SOUTH_ROOF_ACCESS = SERVICE_ROOF_ACCESS or '-MansionSouthRoofAccess' in COMMAND_LINE
FAMILY_ROOF_ACCESS = SOUTH_ROOF_ACCESS or '-MansionFamilyRoofAccess' in COMMAND_LINE
FULL_ROOF_WALK_ACCESS = FAMILY_ROOF_ACCESS or '-MansionFullRoofWalkAccess' in COMMAND_LINE
SERVICE_TERRACE_ACCESS = FULL_ROOF_WALK_ACCESS or '-MansionServiceTerraceAccess' in COMMAND_LINE
SAFE_ROOM_ACCESS = SERVICE_TERRACE_ACCESS or '-MansionSafeRoomAccess' in COMMAND_LINE
UPPER_ROOMS_ACCESS = SAFE_ROOM_ACCESS or '-MansionUpperRoomsAccess' in COMMAND_LINE
UPPER_SERVICE_ACCESS = UPPER_ROOMS_ACCESS or '-MansionUpperServiceAccess' in COMMAND_LINE
ROOF_STAIR_ACCESS = UPPER_SERVICE_ACCESS or '-MansionRoofStairAccess' in COMMAND_LINE
GROUND_LIFT_ACCESS = ROOF_STAIR_ACCESS or '-MansionGroundLiftAccess' in COMMAND_LINE
UPPER_STAIR_ACCESS = GROUND_LIFT_ACCESS or '-MansionUpperStairAccess' in COMMAND_LINE
LIFT_LANDING_ACCESS = UPPER_STAIR_ACCESS or '-MansionLiftLandingAccess' in COMMAND_LINE
SERVICE_WING_ACCESS = LIFT_LANDING_ACCESS or '-MansionBasementServiceWing' in COMMAND_LINE
AMENITIES_ACCESS = SERVICE_WING_ACCESS or '-MansionWellnessAmenities' in COMMAND_LINE
WELLNESS_ACCESS = AMENITIES_ACCESS or '-MansionWellnessAccess' in COMMAND_LINE
STAFF_ACCESS = WELLNESS_ACCESS or '-MansionStaffAccess' in COMMAND_LINE
MEDIA_ACCESS = STAFF_ACCESS or '-MansionMediaAccess' in COMMAND_LINE
REPORT = ('mansion_basement_finishes_circulation' if BASEMENT_FINISHES else
          'mansion_plant_roof_circulation' if PLANT_ROOF_ACCESS else
          'mansion_service_roof_circulation' if SERVICE_ROOF_ACCESS else
          'mansion_south_roof_circulation' if SOUTH_ROOF_ACCESS else
          'mansion_family_roof_circulation' if FAMILY_ROOF_ACCESS else
          'mansion_full_roof_walk_circulation' if FULL_ROOF_WALK_ACCESS else
          'mansion_service_terrace_circulation' if SERVICE_TERRACE_ACCESS else
          'mansion_safe_room_circulation' if SAFE_ROOM_ACCESS else
          'mansion_upper_rooms_circulation' if UPPER_ROOMS_ACCESS else
          'mansion_upper_service_circulation' if UPPER_SERVICE_ACCESS else
          'mansion_roof_service_circulation' if ROOF_STAIR_ACCESS else
          'mansion_ground_lift_circulation' if GROUND_LIFT_ACCESS else
          'mansion_vertical_circulation_access' if UPPER_STAIR_ACCESS else
          'mansion_lift_landing_access' if LIFT_LANDING_ACCESS else
          'mansion_basement_service_wing_access' if SERVICE_WING_ACCESS else
          'mansion_wellness_amenities_access' if AMENITIES_ACCESS else
          'mansion_wellness_access' if WELLNESS_ACCESS else
          'mansion_staff_room_access' if STAFF_ACCESS else
          'mansion_media_store_access' if MEDIA_ACCESS else 'mansion_basement_access')
REPORT_OVERRIDE = re.search(r'-MansionRouteReport=([a-z0-9_]+)\b', COMMAND_LINE)
OUTPUT = ROOT / 'AI/test_runs' / f'{REPORT_OVERRIDE[1] if REPORT_OVERRIDE else REPORT}.json'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
VECTOR = unreal.Vector

ENTRY = [
    ('front hall', 940, 330, 0), ('front hall north', 940, 620, 0),
    ('gallery doorway', 1000, 910, 0), ('guest gallery', 1000, 1150, 0),
    ('staff doorway', 2270, 1150, 0), ('staff corridor', 2514, 1150, 0),
    ('lower stair landing', 2514, 1255, 0), ('lower stair start', 2514, 1310, 0),
    ('first flight', 2514, 1725, -180), ('turn landing', 2687, 1725, -180),
    ('second flight', 2687, 1350, -360), ('lower service hall', 2687, 1190, -360),
]
WEST = [
    ('west side of lower service hall', 2500, 1150, -360),
    ('wide basement doorway', 2398, 1150, -358), ('wellness hall', 2190, 1150, -360),
    ('cinema approach', 500, 1150, -360), ('inside cinema', 500, 908, -360),
]
MEDIA = [
    ('media room approach', 1850, 1150, -360), ('media room threshold', 1850, 1000, -360),
    ('inside media room', 1850, 670, -360), ('media room exit', 1850, 1000, -360),
    ('back in wellness hall', 1850, 1150, -360),
]
STAFF = [
    ('staff room approach', 2250, 1150, -360), ('staff room threshold', 2250, 1000, -360),
    ('inside basement staff room', 2250, 670, -360), ('staff room exit', 2250, 1000, -360),
    ('back in the hall from staff room', 2250, 1150, -360),
]
STAFF_BATH = [
    ('staff seating aisle from hallway', 2250, 919, -360),
    ('staff seating aisle toward washroom', 2650, 919, -360),
    ('staff bathroom approach', 2720, 700, -360), ('staff bathroom threshold', 2800, 700, -360),
    ('inside staff bathroom', 2960, 700, -360), ('staff bathroom exit', 2800, 700, -360),
    ('back in staff room from bathroom', 2720, 700, -360),
    ('staff seating aisle from washroom', 2650, 919, -360),
    ('staff seating aisle toward hallway', 2250, 919, -360), STAFF[2],
]
WELLNESS = [
    ('pool room approach', 800, 1150, -360), ('pool room threshold', 800, 1300, -360),
    ('inside pool room', 800, 1670, -360), ('pool room exit', 800, 1300, -360),
    ('back in the hall from pool room', 800, 1150, -360),
    ('gym approach', 1400, 1150, -360), ('gym threshold', 1400, 1300, -360),
    ('inside gym', 1400, 1650, -360), ('gym exit', 1400, 1300, -360),
    ('back in the hall from gym', 1400, 1150, -360),
]
CHANGING_ROOM = [
    ('pool-side changing approach', 800, 2400, -360),
    ('changing room threshold', 1100, 2400, -360),
    ('inside pool changing room', 1450, 2400, -360),
    ('changing room exit', 1100, 2400, -360),
    ('back on pool deck', 800, 2400, -360), WELLNESS[2],
]
TREATMENT_ROOMS = [
    ('treatment room approach', 2050, 1150, -360),
    ('treatment room threshold', 2050, 1300, -360),
    ('inside treatment room', 2050, 1650, -360),
    ('spa store approach', 2000, 1960, -360),
    ('spa store threshold', 2000, 2100, -360),
    ('inside spa store', 2000, 2250, -360),
    ('spa store exit', 2000, 2100, -360),
    ('back in treatment room from spa store', 2000, 1960, -360),
    ('align with treatment room exit', 2050, 1650, -360),
    ('treatment room exit', 2050, 1300, -360),
    ('back in wellness hall from treatment room', 2050, 1150, -360),
]
LINEN = [
    ('linen store approach', 3350, 1150, -360), ('linen store threshold', 3350, 1000, -360),
    ('inside linen store', 3350, 670, -360), ('linen store exit', 3350, 1000, -360),
    ('back in service hall from linen store', 3350, 1150, -360),
]
EAST = [
    ('mechanical room approach', 3340, 1150, -360), ('beyond the service room entrance', 3340, 1440, -360),
    ('drain alignment', 3440, 1560, -360), ('inside the drain', 3800, 1560, -360),
    ('drain culvert center', 4480, 1560, -362), ('drain portal', 5100, 1560, -364),
]
SERVICE_WING = [
    ('inside mechanical room', 3350, 1680, -360),
    ('monitoring room threshold', 3350, 1850, -360),
    ('inside monitoring room', 3350, 2100, -360),
    ('back service hall threshold', 3100, 2100, -360),
    ('inside back service hall', 2950, 2100, -360),
    ('workshop approach', 2730, 2190, -360),
    ('maintenance workshop threshold', 2730, 2350, -360),
    ('inside maintenance workshop', 2730, 2550, -360),
    ('storage room approach', 2950, 2550, -360),
    ('secure storage threshold', 3100, 2550, -360),
    ('inside secure storage', 3350, 2550, -360),
]
LIFT_LANDING = [
    ('lower hall lift approach', 2910, 1180, -360),
    ('lift south threshold', 2910, 1300, -360),
    ('inside basement lift landing', 2910, 1405, -360),
    ('east aisle in lift landing', 3010, 1405, -360),
    ('lift rear approach', 3010, 1740, -360),
    ('lift north threshold', 3010, 1850, -360),
    ('back hall from lift landing', 3010, 2010, -360),
]
UPPER_STAIRS = [
    ('staff corridor upstairs approach',2687.5,1160,0),
    ('ground floor upper stair threshold',2687.5,1245,0),
    ('first upward flight start',2687.5,1348,0),
    ('upper stair east turn',2687,1725,190),
    ('upper stair west turn',2514,1725,190),
    ('upstairs stair landing',2514,1322,380),
    ('inside upstairs staff hall from stair',2514,1202,380),
]
ROOF_STAIRS = [
    ('upstairs approach to roof stair',2687.5,1160,380),
    ('upstairs roof stair frame',2687.5,1245,380),
    ('roof flight start',2687.5,1348,380),
    ('roof stair east turn',2687,1725,560),
    ('roof stair west turn',2514,1725,560),
    ('roof stair exit threshold',2514,1322,740),
    ('inside guarded roof path',2514,1135,740),
]
if FULL_ROOF_WALK_ACCESS:
    ROOF_STAIRS.extend((
        ('roof walk west join',2190,1135,740), ('roof walk west lane',1400,1135,740),
        ('roof walk west end',110,1135,740), ('roof walk west return',1330,1135,740),
        ('roof walk center crossing',2514,1135,740), ('roof walk east join',3000,1135,740),
        ('roof walk east end',3500,1135,740),
    ))
if FAMILY_ROOF_ACCESS:
    index=next(i for i,stop in enumerate(ROOF_STAIRS) if stop[0]=='roof walk center crossing')
    ROOF_STAIRS[index:index]=[
        ('family roof approach',2000,1135,740), ('family roof terrace threshold',2000,1300,740),
        ('family roof near floor',2000,1450,740), ('family roof east floor',2200,2050,740),
        ('family roof deck above the patio',2110,2680,740), ('family roof return to threshold',2000,1450,740),
        ('roof walk from family terrace',2000,1135,740),
    ]
if SOUTH_ROOF_ACCESS:
    index=next(i for i,stop in enumerate(ROOF_STAIRS) if stop[0]=='family roof approach')
    ROOF_STAIRS[index:index]=[
        ('south roof west approach',340,1135,740), ('south roof west threshold',340,1000,740),
        ('south roof west beside skylight',340,655,740), ('south roof west return',340,1135,740),
        ('south roof east approach',1700,1135,740), ('south roof east threshold',1700,1000,740),
        ('south roof east near edge',1700,825,740), ('south roof east beside skylight',1395,440,740),
        ('south roof east return',1700,1135,740),
    ]
if SERVICE_ROOF_ACCESS:
    index=next(i for i,stop in enumerate(ROOF_STAIRS) if stop[0]=='family roof return to threshold')
    ROOF_STAIRS[index:index]=[
        ('service roof approach',2215,2350,740), ('service roof threshold',2380,2350,740),
        ('service roof near side',2500,2350,740), ('service roof inner walk',2980,2550,740),
        ('service roof return',2500,2350,740), ('family terrace from service roof',2200,2350,740),
    ]
if PLANT_ROOF_ACCESS:
    index=next(i for i,stop in enumerate(ROOF_STAIRS) if stop[0]=='service roof return')
    ROOF_STAIRS[index:index]=[
        ('east roof approach',2980,2210,740), ('east roof terrace threshold',3110,2210,740),
        ('east roof inner walk',3350,2210,740), ('east roof north run',3350,2620,740),
        ('east roof approach to plant',3350,2025,740), ('roof plant north threshold',3350,1892,740),
        ('inside roof plant room',3350,1650,740), ('roof plant south threshold',3350,1305,740),
        ('main roof walk from plant',3350,1150,740), ('roof plant south return',3350,1305,740),
        ('roof plant on return',3350,1650,740), ('roof plant north return',3350,1892,740),
        ('east roof from plant',3350,2210,740), ('service roof from east',2980,2210,740),
    ]
UPPER_LIFT = [
    ('upper lift approach',2910,1180,380), ('upper lift south sill',2910,1304,380),
    ('upper lift landing',2910,1410,380), ('upper lift side aisle',3010,1410,380),
    ('upper lift rear approach',3010,1745,380), ('upper lift rear sill',3010,1848,380),
    ('inside rear service gallery',3010,1955,380),
]
if UPPER_SERVICE_ACCESS:
    UPPER_LIFT.extend((
        ('upper laundry approach from gallery',3010,2000,380),
        ('upper laundry threshold',2800,2000,380),
        ('inside upper laundry',2565,2000,380),
        ('upper laundry return to gallery',3010,2000,380),
        ('middle of the upper gallery',3010,2325,380),
        ('north end of the upper gallery',3010,2690,380),
    ))
if UPPER_ROOMS_ACCESS:
    UPPER_LIFT[-1:-1] = [
        ('housekeeping approach',3010,2600,380),
        ('housekeeping threshold',2800,2600,380),
        ('inside housekeeping',2565,2600,380),
        ('housekeeping return to gallery',3010,2600,380),
    ]
if SERVICE_TERRACE_ACCESS:
    index=next(index for index,stop in enumerate(UPPER_LIFT) if stop[0]=='housekeeping approach')
    UPPER_LIFT[index:index] = [
        ('service terrace entrance',3010,2480,380), ('new service terrace threshold',3100,2480,380),
        ('east terrace return',3520,2480,380), ('north terrace return',3520,2690,380),
        ('west terrace return',3190,2690,380), ('terrace entry return',3190,2480,380),
        ('hallway from terrace',3010,2480,380),
    ]
GROUND_LIFT = [
    ('ground lift approach',2910,1180,0), ('ground lift frame',2910,1292,0),
    ('ground lift landing',2910,1410,0), ('right of the lift guard',3020,1410,0),
    ('past the lift guard',3020,1750,0),
]
SAFE_ROOM = [
    ('upper vestibule approach',3350,1190,380), ('upper vestibule entrance',3350,1304,380),
    ('upper vestibule inside',3350,1450,380), ('safe room approach',3350,1750,380),
    ('safe room frame',3350,1850,380), ('safe room near edge',3350,1935,380),
    ('safe room interior',3350,2120,380),
]
if BASEMENT_FINISHES:
    WEST[-1:]=[('cinema doorway aisle',500,908,-360),('cinema turn between rows',610,908,-360),
              ('inside cinema',610,620,-360)]
WEST_RETURN = WEST[-2::-1]
hall_return=next(index+1 for index,stop in enumerate(WEST_RETURN) if stop[0]=='cinema approach')
if BASEMENT_FINISHES:
    WEST_RETURN[hall_return:hall_return] = [
        ('wine cellar approach',1300,1150,-360), ('wine cellar threshold',1300,1000,-360),
        ('wine cellar near aisle',1300,875,-360), ('wine cellar by west shelving',1200,620,-360),
        ('wine cellar tasting table',1410,525,-360), ('wine cellar return',1300,900,-360),
        ('wine cellar exit',1300,1000,-360), ('wellness hall outside the wine cellar',1300,1150,-360),
    ]
if WELLNESS_ACCESS:
    STAFF[3:3] = STAFF_BATH
if MEDIA_ACCESS:
    WEST_RETURN[hall_return:hall_return] = MEDIA + (STAFF if STAFF_ACCESS else [])
if WELLNESS_ACCESS:
    if AMENITIES_ACCESS:
        WELLNESS[3:3] = CHANGING_ROOM
        WELLNESS.extend(TREATMENT_ROOMS)
    WEST_RETURN[hall_return:hall_return] = WELLNESS
eastbound = EAST
if SERVICE_WING_ACCESS:
    eastbound = EAST[:2] + SERVICE_WING + SERVICE_WING[-2::-1] + EAST[1:]
if LIFT_LANDING_ACCESS:
    eastbound = LIFT_LANDING + LIFT_LANDING[-2::-1] + eastbound
ROUTE = ENTRY + WEST + WEST_RETURN + [ENTRY[-1]] + (LINEN if WELLNESS_ACCESS else []) + eastbound + EAST[-2::-1] + ENTRY[::-1]
if UPPER_STAIR_ACCESS:
    roof_detour=(UPPER_LIFT+UPPER_LIFT[-2::-1]+ROOF_STAIRS+ROOF_STAIRS[-2::-1]+[UPPER_STAIRS[-1]]
                 if ROOF_STAIR_ACCESS else [])
    if SAFE_ROOM_ACCESS:
        roof_detour.extend(SAFE_ROOM+SAFE_ROOM[-2::-1]+[UPPER_STAIRS[-1]])
    ROUTE[6:6] = UPPER_STAIRS + roof_detour + UPPER_STAIRS[-2::-1] + [ENTRY[5]]
if GROUND_LIFT_ACCESS:
    ROUTE[6:6] = GROUND_LIFT + GROUND_LIFT[-2::-1] + [ENTRY[5]]

runs = []
state = {}
restart = False


def finish(error=None):
    result = dict(passed=error is None, runs=runs, error=error, stopped_at=state.get('index'))
    OUTPUT.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    unreal.log('[BasementAccess] ' + ('PASS' if error is None else 'FAIL\n' + error))
    unreal.unregister_slate_post_tick_callback(callback)
    LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(_delta):
    global restart
    try:
        world = EDITOR.get_game_world()
        if restart:
            if world is None:
                restart = False
                state.clear()
                LEVELS.editor_request_begin_play()
            return
        if world is None:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now < 1:
            return
        player = unreal.GameplayStatics.get_player_character(world, 0)
        assert player and player.get_class().get_name() == 'EchoTraversalCharacter'
        move = player.get_component_by_class(unreal.CharacterMovementComponent)
        here = player.get_actor_location()
        if not state:
            start, = [actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.PlayerStart)
                      if str(actor.get_editor_property('player_start_tag')) == 'Lobby']
            assert (here - start.get_actor_location()).length() < 20, here
            assert math.hypot(here.x - 940, here.y - 110) < 2, here
            support = unreal.SystemLibrary.line_trace_single_by_profile(world, VECTOR(here.x, here.y, 10),
                VECTOR(here.x, here.y, -20), 'Pawn', True, [player], unreal.DrawDebugTrace.NONE, True)
            assert support, 'The spawn has no colliding floor in the game.'
            support_hit = support.to_tuple()
            support_actor = support_hit[9]
            assert support_actor.static_mesh_component.static_mesh.get_name() == 'SM_Mansion_FrontHallSlab', support_actor
            capsule = player.get_component_by_class(unreal.CapsuleComponent)
            assert capsule.get_scaled_capsule_radius() == 42 and capsule.get_scaled_capsule_half_height() == 90
            player.set_sprinting(False)
            player.set_crouching(False)
            state.update(index=0, at=now, reached=[], start=[here.x, here.y, here.z])
        index = state['index']
        if index == len(ROUTE):
            runs.append(dict(run=len(runs)+1, passed=True, spawn=state['start'], reached=state['reached']))
            if len(runs) == 5:
                finish()
            else:
                LEVELS.editor_request_end_play()
                restart = True
            return
        name, x, y, target_height = ROUTE[index]
        previous_height = ROUTE[index-1][3] if index else 0
        foot = here.z - 90
        assert min(target_height, previous_height)-43 < foot < max(target_height, previous_height)+48, (name, here)
        assert now-state['at'] < 12, ('stuck', name, here, (x, y, target_height))
        distance = math.hypot(x-here.x, y-here.y)
        if distance < 4 and abs(foot-target_height) < 27 and move.is_moving_on_ground():
            move.stop_movement_immediately()
            state['reached'].append([name, round(here.x, 1), round(here.y, 1), round(foot, 1)])
            state.update(index=index+1, at=now)
        elif distance > .1:
            player.add_movement_input(VECTOR((x-here.x)/distance, (y-here.y)/distance, 0),
                                      min(.85, max(.13, distance/65)), True)
    except Exception:
        finish(traceback.format_exc())


callback = unreal.register_slate_post_tick_callback(tick)
LEVELS.editor_request_begin_play()
