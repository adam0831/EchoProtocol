"""Install one fitted room piece or verify it with the real playable character."""

from contextlib import redirect_stdout
import io
import json
import math
from pathlib import Path
import re
import runpy
import sys
import traceback

import unreal

sys.path.insert(0,str(Path(unreal.Paths.project_dir())/'AI/scripts'))
from mansion_anteroom_plan import (EAST_CANOPY_BEAMS,ENTRY_ROOMS,ENTRY_SKYLIGHTS,ROOMS,SHOWER_SCREEN_Y,SUITE_FLOOR_ROOMS,cinema_screen,cinema_wall_panels,controlled_vestibule_floor,describe_room,dining_piers,east_canopy_neighbors,east_patio_roof_parts,family_patio_roof_parts,front_hall_partition_cap,gallery_floor_structure,master_dressing_lower_structure,
                                  master_lower_structure,roof_route_guards,roof_walk_decks,service_roof_decks,service_terrace_bearing,
                                  service_terrace_decks,skirting,south_roof_decks,suite_a_deck_bearings,suite_a_decks,
                                  suite_b_deck,suite_d_lower_structure,suite_floor_extents,upper_utility_bearing)
from mansion_service_upstairs_plan import garage_deck,staff_hall_bearings
from mansion_pool_basin import (POOL_CLEAR, POOL_DEPTH, POOL_SHELL_NAME, POOL_STEP_RISE, POOL_STEP_RUN, POOL_STEP_X,
                               POOL_WATER_NAME, POOL_WATER_DROP, pool_shell, pool_surface)
from mansion_ground_stair import (GROUND_STARTS, LOWER_GUARD, ROOF_EXIT, ROOF_EXIT_GUARD, ROOF_STAIR_DECK, ROOF_STAIR_DOOR_SURROUND,
                                  ROOF_STAIR_GUARD, UPPER_EXIT, UPPER_GUARD, UPPER_STAIRS_REVISED_GUARD)
import mansion_garden_stair as garden_stair
import mansion_outdoor_pool as outdoor_pool
import mansion_poolhouse as poolhouse
from mansion_lift_landings import ROOF_LIFT_DECK, SHAFT, ground_shaft_guard
from mansion_anteroom_plan import NEARBY_HOUSE_SITES
from mansion_roof_stair import ROOF_STAIR_HOUSE_GUARD,roof_landing_guard
from verify_mansion_service_stair import (GROUND_LANDING_ROUTE, GROUND_TO_UPPER, STAIR_ROUTE, UPPER_LANDING_ROUTE, UPPER_TO_ROOF, audit_f1_wall,
                                         audit_existing_upper_floor, audit_ground_landing, audit_ground_wall, audit_stair,
                                         audit_roof_deck, audit_roof_house, audit_roof_stair, audit_upper_landing, audit_upper_stair)


ROOT=Path(unreal.Paths.project_dir())
MAP='/Game/Maps/L_EchoProtocol_Mansion_Landscape'
COMMAND=unreal.SystemLibrary.get_command_line()
ROOM=re.search(r'-MansionRoom=(\w+)',COMMAND)[1]
STEP=re.search(r'-MansionStep=(\w+)',COMMAND)[1]
RUN=int(re.search(r'-MansionRun=(\d+)',COMMAND)[1])
REGRESSION='-MansionRegression' in COMMAND
batch_match=re.search(r'-MansionBatch=(\d+)',COMMAND)
LAST_RUN=RUN+int(batch_match[1])-1 if batch_match else RUN
RESTART=False
PLAN=json.loads((ROOT/'docs/floorplans/mansion_design.json').read_text(encoding='utf-8'))
DESCRIPTION=describe_room(PLAN,ROOM)
PARTS=DESCRIPTION['parts']
ENTRANCE=DESCRIPTION['entrance']
DOOR_AXIS=0 if ENTRANCE in ('west','east') else 1
OUTWARD=1 if ENTRANCE in ('north','east') else -1
EDGE=DESCRIPTION['room'][DOOR_AXIS+(2 if OUTWARD==1 else 0)]
CROSS_AXIS=1-DOOR_AXIS
ENTRY_STAGED=STEP in {'A_BED':('floor',),'B_BED':('floor',),'D_BED':('floor','north','east'),
                      'MASTER':('floor','north','east'),'F_SPINE':('floor','north','east','south'),
                      'LAUNDRY':('floor','north'),'CLEAN':('floor','north'),
                      'PANIC':('floor','north','east')}.get(ROOM,()) or (
                          ROOM=='PLANT_R' and STEP in ('floor','north','east','south','west','ceiling','edgefloor','edgewalls','edgetop'))
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
LIB=unreal.EditorAssetLibrary
V=unreal.Vector
RESULT={'room':ROOM,'step':STEP,'run':RUN,'probes':0,'gaps':[],'path':[]}
STATE={}
SKYLIGHT_MESH='/Game/Assets/PolyHaven/MansionUpstairs/SM_PH_UpperWindow'
SKYLIGHT_TAG='MansionEntrySkylight'
FINISHES={
    'Marble':'/Game/Assets/PolyHaven/MansionFinishes/GroundFloorMarble/MI_MansionGroundFloorMarble',
    'Oak':'/Game/Assets/PolyHaven/MansionFinishes/BedroomOak/MI_MansionBedroomOak',
    'Tile':'/Game/Assets/PolyHaven/MansionFinishes/BathroomTile/MI_MansionBathroomTile',
    'Rubber':'/Game/Assets/PolyHaven/MansionFinishes/GymRubber/MI_GymRubber',
    'Pavers':'/Game/Assets/PolyHaven/MansionFinishes/TerracePavers/MI_MansionTerracePavers',
    'Concrete':'/Game/Assets/PolyHaven/Commercial/concrete_wall_008/MI_concrete_wall_008',
    'Metal':'/Game/Assets/PolyHaven/MansionFinishes/Pilot/metal_plate_02/MI_PilotMetal',
    'Plaster':'/Game/Assets/PolyHaven/MansionGallery/Finishes/MI_GalleryCeiling' if STEP=='ceiling' else
              '/Game/Assets/PolyHaven/MansionGallery/Finishes/MI_GalleryWalls',
}
FINISH_STEPS=('finishfloor','finishwall','finishceiling','wall_face','benchwall','joinwall','glazing','glazingeast','readingseats','screen','projector','speakers','ceilingfill','basin','water','light','lightcheck','basinlights',
              'cabinetface','primarything','smallthings','pillows','shower','wetwall','vanity','vanitytop','alarm','rail','mirror','cardio','monitor','terraceframe','blind','match')
SERVICE_FLOOR_COLORS={
    'GARAGE':(.28,.30,.30),'MUD':(.39,.37,.34),'PANTRY':(.42,.395,.36),'UTILITY':(.36,.37,.376),
    'SERVICE':(.37,.365,.35),'SCULL':(.42,.42,.40),'LOCKERS':(.40,.395,.38),
}
TUNED_FLOORS=('FOY','PUBLIC','WC_G','COAT','LIB','GUEST','LIVING','DINING','G_BATH','G_DRESS','KITCHEN',
              'F_BACK','LAUNDRY','CLEAN','PLANT_R','F_SPINE','SAFE_HALL','PANIC',*SERVICE_FLOOR_COLORS)
FITTED_TRIM=('WC_G','WC_B','COAT','LIB','LIVING','STAFF','MEDIA','WINE','TOWEL')
FRONT_HALL_CABINET_TAG='MansionFrontHallCabinet'
FRONT_HALL_PLANT_TAG='MansionFrontHallPlant'
SERVICE_STAIR_LIGHT_TAG='MansionBasementStairLight'
WEST_GLAZING={
    'GUEST':('MansionGuestBedroomWindow','MansionGuestBedroomWindowCasing',2),
    'A_BED':('MansionSuiteABedroomWindow','MansionSuiteABedroomWindowCasing',1),
    'D_BED':('MansionSuiteDBedroomWindow','MansionSuiteDBedroomWindowCasing',2),
}
WEST_WINDOW_CENTER_X=-10.1
SUITE_A_BATH_GLAZING='MansionSuiteABathPrivacyWindow'
NORTH_GLAZING={
    'LIVING':('MansionLivingWindow','MansionLivingWindowCasing',2),
    'KITCHEN':('MansionKitchenWindow','MansionKitchenWindowCasing',3),
    'MASTER':('MansionMasterWindow','MansionMasterWindowCasing',2),
}
GUEST_BED_TAG='MansionGuestBedroomBed'
GUEST_BED_MESH='SM_Mansion_GuestBed'
GUEST_DRESS_STORAGE_TAG='MansionGuestDressingStorage'
GUEST_DRESS_LINEN_TAG='MansionGuestDressingLinen'
LAUNDRY_WASHER_TAG='MansionUpperLaundryWasher'
LAUNDRY_BASKET_TAG='MansionUpperLaundryBasket'
LAUNDRY_WASHER_FOLDER='/Game/Assets/Sketchfab/MansionLaundry/Washer'
LAUNDRY_WASHER_SOURCE='https://sketchfab.com/3d-models/washing-machine-a7fc42a0751c4be6a4cc22775b9b2cc5'
GUARD_BOOTH_TAG='MansionGuardBoothStructure'
GUARD_BOOTH_FOLDER='/Game/Assets/Sketchfab/MansionGuard'
GUARD_BOOTH_SOURCE='https://sketchfab.com/3d-models/security-booth-cabina-de-seguridad-b15e6647ee434bcea57b2d965d3a1b30'
GARDEN_PACKAGE='/Game/Assets/PolyHaven/MansionGrounds'
GARDEN_ACCENT_TAG='MansionGardenAccent'
GARDEN_ROCK_SOURCE='https://polyhaven.com/a/namaqualand_boulder_05'
GARDEN_TREE_SOURCE='https://polyhaven.com/a/tree_small_02'
GARDEN_SITES=(('West lawn shade','tree',-990,1330,15),('West lawn far shade','tree',-1700,2140,112),
              ('North lawn west shade','tree',1430,4480,25),('North lawn east shade','tree',2820,4840,161),
              ('West planting bed stone','rock',-650,2650,70),('North planted bank stone','rock',180,4380,-20))
NORTH_TREE_TAG='MansionNorthLawnTree'
NORTH_TREE_SITES=(('North lawn west boundary tree',-240,5260,103),
                  ('North lawn central boundary tree',720,5480,218),
                  ('North lawn east boundary tree',1880,5520,61))
NEARBY_HOUSE_TAG='MansionNearbyHouse'
NEARBY_HOUSE_FOLDER='/Game/Assets/Sketchfab/MansionNearbyHouse'
BOUNDARY_TAG='MansionMasonryBoundary'
DRESS_RAILS={'A_DRESS':('MansionSuiteADressingRail','south',450,0,1),
             'G_DRESS':('MansionGuestDressingRail','north',600,2800,-1)}
DRESS_STORAGE_ROOMS={
    'G_DRESS':('Guest',(759,2580),(444,2535),((444,2500,79.014),(444,2570,116.508)),250,410,790),
    'A_DRESS':('SuiteA',(559,150),(343,150),((343,115,79.014),(343,185,116.508)),165,310,590),
    'B_DRESS':('SuiteB',(2359,726),(2143,853),((2143,818,79.014),(2143,888,116.508)),165,2110,2390),
    'C_DRESS':('SuiteC',(3569,810),(3243,918),((3243,883,79.014),(3243,953,116.508)),270,3210,3600),
    'D_DRESS':('SuiteD',(959,2550),(543,2500),((543,2465,79.014),(543,2535,116.508)),365,510,990),
    'M_DRESS':('Master',(1854,2170),(1643,2650),((1643,2615,79.014),(1643,2685,116.508)),160,1610,1885),
}
TABLETOP_TAG='MansionRoomTabletop'
DINING_FURNITURE_TAG='MansionDiningFurniture'
DINING_TABLE_MESH='SM_Mansion_DiningTable'
DINING_TABLE_SITE=(1820,1665,0)
KITCHEN_ISLAND_SITE=(2410,2570,0)
KITCHEN_ISLAND_TAG='MansionKitchenIsland'
KITCHEN_ISLAND_TRIM='SM_Mansion_KitchenIslandTrim'
GUEST_BED_POSITION=(675,1785,0)
GUEST_BEDSIDE_TAG='MansionGuestBedside'
GUEST_PILLOWS_TAG='MansionGuestBedPillows'
SUITE_A_BED_SITE=(480,655,380)
SUITE_A_BED_TAG='MansionSuiteABed'
SUITE_A_BEDSIDE_TAG='MansionSuiteABedside'
UPSTAIRS_BEDS={
    'A_BED':(SUITE_A_BED_SITE,SUITE_A_BED_TAG,SUITE_A_BEDSIDE_TAG,(537,787),'suite_a_bedside_layout.json'),
    'B_BED':((1980,445,380),'MansionSuiteBBed','MansionSuiteBBedside',(2037,560),'suite_b_bedside_layout.json'),
    'C_BED':((3080,500,380),'MansionSuiteCBed','MansionSuiteCBedside',(3137,374),'suite_c_bedside_layout.json'),
    'D_BED':((880,1690,380),'MansionSuiteDBed','MansionSuiteDBedside',(937,1820),'suite_d_bedside_layout.json'),
    'MASTER':((1480,2050,380),'MansionMasterBed','MansionMasterBedside',(1537,2182),'master_bedside_layout.json'),
}
BED_PILLOWS={
    'GUEST':(GUEST_BED_POSITION,GUEST_PILLOWS_TAG,'guest_bed_pillows_layout.json'),
    **{key:(site,bed_tag+'Pillows',receipt.replace('bedside','bed_pillows'))
       for key,(site,bed_tag,_,_,receipt) in UPSTAIRS_BEDS.items()},
}
GUEST_BATH_WINDOW_TAG='MansionGuestBathPrivacyWindow'
BATH_SHOWER_SITES={
    key:(tag,(('Shower',x,y,90),('ShowerScreen',x,SHOWER_SCREEN_Y[key],0),('ShowerDrain',x-65,y,0)))
    for key,(tag,x,y) in {
        'G_BATH':('MansionGuestBathShower',390,2705),
        'A_BATH':('MansionSuiteAShower',290,75),
        'B_BATH':('MansionSuiteBShower',2390,337),
        'C_BATH':('MansionSuiteCShower',3600,419),
        'D_BATH':('MansionSuiteDShower',490,2710),
        'M_BATH':('MansionMasterShower',1885,1920),
    }.items()
}
LIGHTS={
    'FOY':(5400,4200,((1390,204),(1390,918),(900,332),(900,725))),
    'WC_G':(2700,3800,((150,850),)),
    'COAT':(2500,3600,((450,850),)),
    'LIB':(4600,3900,((1795,280),(2205,280),(1795,730),(2205,730))),
    'GUEST':(4400,3600,((260,1580),(550,1930))),
    'LIVING':(5200,3900,((1040,1740),(1390,1740),(1040,2350),(1390,2350))),
    'DINING':(5000,3850,((2015,1510),(2015,1790),(2015,2080))),
    'G_BATH':(3000,3800,((130,2470),(285,2640))),
    'G_DRESS':(3000,3650,((510,2480),(680,2650))),
    'KITCHEN':(4400,4000,((1830,2545),(2180,2545),(2570,2545))),
}
PENDANT='/Game/Assets/PolyHaven/Props/modern_ceiling_lamp_01/modern_ceiling_lamp_01_2k/StaticMeshes/modern_ceiling_lamp_01_2k'
STRIP='/Game/Assets/PolyHaven/Props/mounted_fluorescent_lights/mounted_fluorescent_lights_1k/StaticMeshes/mounted_fluorescent_lights_a'
TUNED_STRIP_ROOMS=('SEC','WORK','STORE','B_HALL','B_SPINE','MEDIA','TOWEL','GARAGE','WINE')
TASK_LIGHT_AIM={
    'FOY':((-71,166),(-69,-160),(-79,-99),(-73,177)),
    'GUEST':((-67,34),(-54,-43)),
    'G_BATH':((-59,-24),(-69,45)),
    'G_DRESS':((-68,151),(-70,-43)),
    'LIVING':((-65,125),(-44,161),(-21,96),(-21,86)),
    'DINING':((-90,90),(-71,-39),(-88,-7)),
    'KITCHEN':((-69,73),(-84,-92),(-77,-13)),
    'A_BED':((-69,-37),(-76,98),(-76,0),(-67,-130)),
    'A_BATH':((-63,21),(-77,-64)),
    'A_DRESS':((-77,-22),(-75,174)),
    'B_BED':((-78,-40),(-68,5),(-63,-34),(-79,63)),
    'B_BATH':((-71,-20),(-80,57)),
    'B_DRESS':((-69,14),(-72,172)),
    'C_BED':((-72,13),(-79,-64),(-74,4),(-72,52)),
    'D_BED':((-70,50),(-58,7),(-75,115),(-76,-81)),
    'MASTER':((-80,-48),(-72,56),(-68,4),(-76,121),(-74,-9),(-81,-95)),
    'C_BATH':((-75,14),(-80,65)),
    'D_BATH':((-81,10),(-74,144),(-78,14)),
    'C_DRESS':((-72,-27),(-78,98)),
    'D_DRESS':((-77,0),(-77,172),(-80,113)),
    'M_DRESS':((-74,10),(-78,-76),(-82,165)),
    'M_BATH':((-72,-16),(-83,29),(-78,6)),
    'GARAGE':((-89,90),)*9,
    'MUD':((-79,8),(-72,-30)),
    'PANTRY':((-73,15),(-74,24)),
    'UTILITY':((-79,158),(-78,-169)),
    'WC_G':((-67,4),),
    'COAT':((-72,-92),),
    'LIB':((-77,-70),(-86,12),(-77,-112),(-81,0)),
    'B_HALL':((-90,90),)*6,
    'B_SPINE':((-90,90),)*4,
    'PLANT':((-54,153),(-57,-45)),
    'B_BACK':((-90,90),(-70,96)),
    'SEC':((-82,-148),(-65,10)),
    'WORK':((-72,163),(-90,90)),
    'STORE':((-73,-90),(-90,90)),
    'MEDIA':((-57,-61),(-83,-70)),
    'WINE':((-67,177),(-82,-55),(-82,175)),
    'TOWEL':((-82,195),(-79,12)),
    'WC_B':((-64,-79),),
    'CIN':((-78,-100),(-90,90),(-78,100),(-90,90)),
    'SPA':((-84,90),(-78,175),(-81,147),(-90,90),(-86,0),(-82,48)),
    'CHANGE':((-87,123),(-78,40)),
    'GYM':((-79,5),(-83,173)),
    'MASS':((-88,-45),(-82,143)),
    'WELL_STORE':((-87,76),(-57,-85)),
}
TASK_LIGHT_TAG={'WC_B':'MansionWashroomTaskLight','CIN':'MansionCinemaTaskLight','SPA':'MansionPoolTaskLight',
                'FOY':'MansionFrontHallTaskLight',
                'GUEST':'MansionGuestBedroomTaskLight',
                'G_BATH':'MansionGuestBathTaskLight','G_DRESS':'MansionGuestDressingTaskLight',
                'LIVING':'MansionLivingRoomTaskLight',
                'DINING':'MansionDiningRoomTaskLight',
                'KITCHEN':'MansionKitchenTaskLight',
                'A_BED':'MansionSuiteALight',
                'A_BATH':'MansionSuiteABathTaskLight','A_DRESS':'MansionSuiteADressingTaskLight',
                'B_BED':'MansionSuiteBLight','B_BATH':'MansionSuiteBBathTaskLight','B_DRESS':'MansionSuiteBDressingTaskLight',
                'C_BED':'MansionSuiteCLight','D_BED':'MansionSuiteDLight','MASTER':'MansionMasterBedroomLight',
                'C_BATH':'MansionSuiteCBathTaskLight','D_BATH':'MansionSuiteDBathTaskLight',
                'C_DRESS':'MansionSuiteCDressingTaskLight','D_DRESS':'MansionSuiteDDressingTaskLight',
                'M_DRESS':'MansionMasterDressingTaskLight',
                'M_BATH':'MansionMasterBathTaskLight',
                'GARAGE':'MansionGarageBayLight','MUD':'MansionMudroomTaskLight',
                'PANTRY':'MansionPantryTaskLight','UTILITY':'MansionUtilityTaskLight',
                'WC_G':'MansionPowderRoomTaskLight',
                'COAT':'MansionCoatRoomTaskLight','LIB':'MansionLibraryTaskLight',
                'B_HALL':'MansionPoolHallTaskLight','B_SPINE':'MansionLowerHallTaskLight',
                'MEDIA':'MansionMediaTaskLight',
                'WINE':'MansionCellarTaskLight',
                'TOWEL':'MansionLinenTaskLight',
                'PLANT':'MansionPlantTaskLight',
                'B_BACK':'MansionBackHallTaskLight',
                'SEC':'MansionMonitoringTaskLight',
                'WORK':'MansionWorkshopTaskLight',
                'STORE':'MansionStoreTaskLight',
                'CHANGE':'MansionChangingTaskLight','GYM':'MansionGymTaskLight','MASS':'MansionTreatmentTaskLight',
                'WELL_STORE':'MansionSpaStoreTaskLight'}
WORK_ROOMS=('SERVICE','GARAGE','MUD','LOCKERS','SCULL','PANTRY','UTILITY','F_SPINE')
BASEMENT_LIGHTS={
    'B_HALL':(2600,3500,tuple((x,1150) for x in range(200,2400,400))),
    'B_SPINE':(3000,3800,tuple((x,1150) for x in range(2550,3600,300))),
    'CIN':(1500,3400,((225,550),(775,550),(225,850),(775,850))),
    'WINE':(2600,3700,((1265,630),(1430,790))),
    'MEDIA':(3600,4250,((1800,715),(1930,815))),
    'STAFF':(2900,4100,((2230,800),(2510,730),(2630,565))),
    'WC_B':(3400,4000,((2950,670),)),
    'TOWEL':(3000,4000,((3260,660),(3440,790))),
    'SPA':(3700,3900,tuple((x,y) for x in (270,830) for y in (1580,2050,2540))),
    'GYM':(3900,4000,((1400,1530),(1400,1870))),
    'CHANGE':(3300,4000,((1400,2320),(1400,2600))),
    'MASS':(3000,3600,((2050,1540),(2050,1870))),
    'WELL_STORE':(2700,3800,((1880,2250),(2210,2250))),
    'PLANT':(3500,3900,((3300,1450),(3440,1690))),
    'SEC':(2600,4200,((3230,2080),(3460,2190))),
    'B_BACK':(2700,3900,((2600,2080),(2920,2150))),
    'WORK':(3500,4100,((2590,2570),(2900,2570))),
    'STORE':(3000,3900,((3250,2550),(3470,2630))),
    'LIFT':(3400,3800,((3010,1440),(3010,1735))),
    'R_SVC':(2700,3850,((2508,1435),(2598,1730))),
    'F_BACK':(2700,3900,((2950,1990),(2950,2300),(2950,2620))),
    'LAUNDRY':(3200,3900,((2610,1990),(2610,2260))),
    'CLEAN':(3200,3900,((2530,2600),(2690,2600))),
    'SAFE_HALL':(3400,3900,((3340,1475),(3340,1715))),
    'PANIC':(3100,3900,((3260,2025),(3460,2025))),
    'PLANT_R':(4000,4200,((3350,1490),(3350,1730))),
    'R_LIFT':(2200,4100,((2910,1405),(3025,1650))),
    'TER_E':(2350,3700,((3335,2390),(3335,2645))),
}


def door_point(width,depth):
    return (depth,width) if DOOR_AXIS==0 else (width,depth)


def lighting_spec(tuned=False):
    if ROOM=='Y_POOLHOUSE':
        return 3000,4450,((-1710,4435),(-1350,4450),(-995,4435)),STRIP,82.,4.
    if ROOM=='TER_F':
        return 3150,4250,((2150,2440),(2150,2680)),STRIP,82.,4.
    if ROOM=='FOY' and tuned:
        return 5600,4550,LIGHTS[ROOM][2],PENDANT,30.,30.
    if ROOM=='GUEST' and tuned:
        return 4700,4350,LIGHTS[ROOM][2],PENDANT,30.,30.
    if ROOM=='G_BATH' and tuned:
        return 3800,4250,((216,2355),(269,2570)),PENDANT,30.,30.
    if ROOM=='G_DRESS' and tuned:
        return 3500,4225,((548,2505),(670,2610)),PENDANT,30.,30.
    if ROOM=='LIVING' and tuned:
        return 4550,4350,((1040,1740),(1240,1940),(1050,2490),(1400,2490)),PENDANT,42.,36.
    if ROOM=='DINING' and tuned:
        return 4900,4350,((1820,1665),(2040,2040),(2170,1565)),PENDANT,30.,30.
    if ROOM=='KITCHEN' and tuned:
        return 4300,4500,((1840,2470),(2410,2570),(2700,2560)),PENDANT,39.,36.
    if ROOM=='A_BED' and tuned:
        return 3550,4450,((175,485),(185,817),(410,500),(415,830)),PENDANT,36.,36.
    if ROOM=='A_BATH' and tuned:
        return 2050,4350,((132,194),(156,83)),PENDANT,30.,30.
    if ROOM=='A_DRESS' and tuned:
        return 2350,4250,((434,92),(467,227)),PENDANT,30.,30.
    if ROOM=='B_BED' and tuned:
        return 3100,4400,((1815,160),(1815,488),(1815,740),(1885,868)),PENDANT,36.,36.
    if ROOM=='B_BATH' and tuned:
        return 2400,4250,((2275,128),(2275,307)),PENDANT,30.,30.
    if ROOM=='B_DRESS' and tuned:
        return 2550,4250,((2268,555),(2268,842)),PENDANT,30.,30.
    if ROOM=='C_BED' and tuned:
        return 3500,4400,((2630,205),(2920,230),(2800,490),(2750,820)),PENDANT,36.,36.
    if ROOM=='D_BED' and tuned:
        return 3550,4400,((255,1530),(733,1650),(272,1940),(795,1944)),PENDANT,36.,36.
    if ROOM=='MASTER' and tuned:
        return 3000,4450,tuple((x,y) for y in (1490,2045,2585) for x in (1210,1450)),PENDANT,36.,36.
    if ROOM=='C_BATH' and tuned:
        return 2450,4350,((3435,137),(3430,377)),PENDANT,30.,30.
    if ROOM=='D_BATH' and tuned:
        return 2750,4350,((330,2325),(164,2530),(342,2680)),PENDANT,32.,32.
    if ROOM=='C_DRESS' and tuned:
        return 2750,4250,((3410,651),(3410,880)),PENDANT,30.,30.
    if ROOM=='D_DRESS' and tuned:
        return 2850,4250,((748,2280),(708,2500),(763,2690)),PENDANT,30.,30.
    if ROOM=='M_DRESS' and tuned:
        return 2400,4250,((1735,2150),(1740,2438),(1755,2700)),PENDANT,30.,30.
    if ROOM=='M_BATH' and tuned:
        return 2350,4350,((1738,1485),(1739,1692),(1750,1920)),PENDANT,30.,30.
    if ROOM=='GARAGE' and tuned:
        return 4650,4500,tuple((x,y) for x in (2610,3000,3390) for y in (210,510,809)),STRIP,82.,4.
    if ROOM=='MUD' and tuned:
        return 3400,4300,((3340,1450),(3430,1685)),PENDANT,38.,36.
    if ROOM=='PANTRY' and tuned:
        return 3050,4300,((3040,2445),(3040,2670)),STRIP,82.,4.
    if ROOM=='UTILITY' and tuned:
        return 3400,4350,((3370,2450),(3370,2670)),STRIP,82.,4.
    if ROOM=='WC_G' and tuned:
        return 2900,4150,((147,842),),PENDANT,30.,30.
    if ROOM=='COAT' and tuned:
        return 2900,4050,((450,840),),PENDANT,30.,30.
    if ROOM=='LIB' and tuned:
        return 4400,4350,LIGHTS[ROOM][2],PENDANT,30.,30.
    if ROOM=='MEDIA' and tuned:
        return 4300,4350,((1735,620),(1945,790)),STRIP,82.,4.
    if ROOM=='WINE' and tuned:
        return 3250,4000,((1170,620),(1280,820),(1450,540)),STRIP,82.,4.
    if ROOM=='TOWEL' and tuned:
        return 4550,4300,((3260,730),(3445,828)),STRIP,82.,4.
    if ROOM in ('B_HALL','B_SPINE') and tuned:
        return (2850 if ROOM=='B_HALL' else 3050),4250,BASEMENT_LIGHTS[ROOM][2],STRIP,82.,4.
    if ROOM=='WC_B' and tuned:
        return 3400,4300,((2945,630),),STRIP,82.,4.
    if ROOM=='CIN' and tuned:
        return 2300,3850,BASEMENT_LIGHTS[ROOM][2],STRIP,82.,4.
    if ROOM=='SPA' and tuned:
        return 5300,4550,BASEMENT_LIGHTS[ROOM][2],STRIP,82.,4.
    if ROOM=='CHANGE' and tuned:
        return 4400,4350,((1350,2350),(1470,2640)),STRIP,82.,4.
    if ROOM=='GYM' and tuned:
        return 5050,4400,((1515,1840),(1320,1715)),STRIP,82.,4.
    if ROOM=='MASS' and tuned:
        return 3700,3950,((1935,1645),(2115,1900)),STRIP,82.,4.
    if ROOM=='WELL_STORE' and tuned:
        return 3650,4250,((1880,2250),(2220,2310)),STRIP,82.,4.
    if ROOM=='PLANT' and tuned:
        return 3900,4200,((3380,1490),(3480,1690)),STRIP,82.,4.
    if ROOM=='B_BACK' and tuned:
        return 3300,4350,((2650,2050),(2840,2210)),STRIP,82.,4.
    if ROOM=='SEC' and tuned:
        return 3400,4300,((3310,2010),(3440,1955)),STRIP,82.,4.
    if ROOM=='WORK' and tuned:
        return 4100,4350,((2590,2545),(2875,2565)),STRIP,82.,4.
    if ROOM=='STORE' and tuned:
        return 3150,4300,((3330,2495),(3490,2665)),STRIP,82.,4.
    if ROOM in BASEMENT_LIGHTS:
        lumens,kelvin,sites=BASEMENT_LIGHTS[ROOM]
        return lumens,kelvin,sites,STRIP,82.,4.
    if ROOM in LIGHTS:
        lumens,kelvin,sites=LIGHTS[ROOM]
        return lumens,kelvin,sites,PENDANT,30.,30.
    x0,y0,x1,y1=DESCRIPTION['room']
    width,depth=x1-x0,y1-y0
    cols=max(1,min(4,round(width/320)))
    rows=max(1,min(4,round(depth/330)))
    sites=tuple((round(x0+width*(i+.5)/cols),round(y0+depth*(j+.5)/rows))
                for i in range(cols) for j in range(rows))
    if ROOM in WORK_ROOMS:
        return 3400,4000,sites,STRIP,82.,4.
    return (2700 if width*depth<180000 else 3900),3700,sites,PENDANT,30.,30.


def light_mount_parameters(x,lumens,task_angles):
    if ROOM=='FOY' and x<1190:
        return 715,lumens*2,950.
    if ROOM=='GARAGE' and task_angles:
        return DESCRIPTION['ceiling'],lumens,650.
    reach=440. if task_angles and ROOM not in (*TUNED_STRIP_ROOMS,'LIB','FOY') else 600.
    return DESCRIPTION['ceiling'],lumens,reach


def mesh_actor(world,name,approved_material=None):
    result=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            if actor.static_mesh_component.static_mesh and actor.static_mesh_component.static_mesh.get_name()==name]
    if ROOM=='SVC' and name.startswith('SM_Pilot_Lower_'):
        result=[actor for actor in result if not actor.actor_has_tag('MansionRoofServiceStairFlight')]
    assert len(result)==1,(name,len(result))
    actor,=result
    component=actor.static_mesh_component
    scale=actor.get_actor_scale3d()
    assert (scale.x,scale.y,scale.z)==(1.,1.,1.) and str(component.get_collision_profile_name())=='BlockAll'
    for i in range(component.get_num_materials()):
        material=component.get_material(i)
        if material.get_path_name().startswith(('/Game/Assets/PolyHaven/','/Game/Assets/AmbientCG/')):
            continue
        assert material.get_path_name()==approved_material,(name,material.get_path_name())
    return actor


def install():
    if ROOM=='A_BED' and STEP=='blind':
        part=dict(name='SM_Mansion_SuiteAShade',pieces=True)
        install_part(part,'blind',location=(0,620,580))
        save_installed_map()
        return
    if option:=re.search(r'-InstallMansionCrawlspace=(\w+)',COMMAND):
        from mansion_service_crawlspaces import CRAWLSPACES,TRIMS
        step=option[1]
        spec=CRAWLSPACES[step]
        assert ROOM==spec.room
        reimport_shared_structure(dict(name=spec.wall_mesh,folder='Anterooms'))
        part=spec.lining(step)
        install_part(part,'service-sleeve-'+step,location=part['origin'])
        placed=mesh_actor(EDITOR.get_editor_world(),part['name'])
        ids={'vent_b1':'V0','vent_g':'V1','vent_f1':'V2','vent_r':'VR'}
        placed.tags=[*placed.tags,'MansionMissionPoint','MansionMissionPoint.Crawlspace','MansionMissionPoint.'+ids[step]]
        plan_path=ROOT/'docs/floorplans/mansion_design.json'
        PLAN['mansion_active_crawlspaces']=list(dict.fromkeys([*PLAN.get('mansion_active_crawlspaces',[]),step]))
        for key in TRIMS.get(step,()):
            rim=skirting(describe_room(PLAN,key))
            trim=mesh_actor(EDITOR.get_editor_world(),rim['name']).static_mesh_component
            originals={str(slot.material_slot_name):trim.get_material(i)
                       for i,slot in enumerate(trim.static_mesh.get_editor_property('static_materials'))}
            reimport_shared_structure(dict(name=rim['name'],folder='Anterooms'),originals)
        save_installed_map()
        plan_path.write_text(json.dumps(PLAN,indent=2)+'\n',encoding='utf-8')
        return
    if ROOM=='LIVING' and STEP=='terraceframe':
        fit_door(terrace=True)
        return
    if ROOM=='Y_POOLHOUSE' and STEP=='primarything':
        fit_poolhouse()
        return
    if ROOM=='Y_POOLHOUSE' and STEP=='lightcheck':
        finish_lighting()
        return
    if ROOM=='Y_POOLHOUSE' and STEP=='smallthings':
        fit_poolhouse_bench()
        return
    if ROOM=='Y_POOL' and STEP=='finishwall':
        world=EDITOR.get_editor_world()
        tile=room_finish_instance(LIB.load_asset(FINISHES['Tile']),'PoolLining',{
            'UseWorldXY':0.,'FinishColorContrast':.45,'FinishRoughnessMean':.72,
            'FinishNormalContrast':.42,'DirtMaskStrength':.018})
        apply_part_finish(world,outdoor_pool.pool_shell(),tile)
        save_installed_map()
        return
    if ROOM=='Y_POOL' and STEP=='primarything':
        install_outdoor_pool()
        return
    if ROOM=='Y_ROAD' and STEP=='primarything':
        install_service_road()
        return
    if ROOM=='Y_WALL' and STEP=='primarything':
        install_boundary_wall()
        return
    if ROOM=='Y_NEARBY' and STEP=='primarything':
        install_nearby_houses()
        return
    if ROOM=='Y_STEPS':
        if STEP=='primarything':
            fit_garden_stair()
        elif STEP=='bearing':
            reimport_shared_structure(dict(name=garden_stair.SUPPORT_MESH,folder='Anterooms'))
            save_installed_map()
        elif STEP=='walk':
            plan={**PLAN,garden_stair.OPEN_FLAG:True}
            parapet=describe_room(plan,'TER_F')['parts']['edge']
            reimport_shared_structure(parapet)
            save_installed_map()
            (ROOT/'docs/floorplans/mansion_design.json').write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
            PLAN.update(plan)
        return
    if ROOM=='Y_LAWN' and STEP=='primarything':
        fit_north_lawn()
        return
    if ROOM=='R_EAST':
        if STEP=='bearing':
            for part in east_patio_roof_parts():install_part(part,part['name'])
            for part in east_canopy_neighbors(PLAN):reimport_shared_structure(part)
        elif STEP in ('pave','edge'):
            install_part(PARTS[STEP],STEP)
        elif STEP=='walk':
            mesh_actor(EDITOR.get_editor_world(),PARTS['edge']['name'])
            reimport_shared_structure(PARTS['walk'])
        save_installed_map()
        return
    if ROOM=='Y_GUARD' and STEP=='floor':
        fit_guard_booth()
        return
    if ROOM=='Y_GATE' and STEP=='floor':
        fit_driveway_gate()
        return
    if ROOM=='R_DECK':
        if STEP=='pave':
            for part in service_roof_decks(PLAN):reimport_shared_structure(part)
            install_part(PARTS['pave'],'pave')
        elif STEP=='edge':
            install_part(PARTS['edge'],'edge')
        elif STEP=='walk':
            mesh_actor(EDITOR.get_editor_world(),PARTS['edge']['name'])
            reimport_shared_structure(PARTS['walk'])
        save_installed_map()
        return
    if ROOM=='R_SOUTH':
        if STEP=='pave':
            for part in south_roof_decks():install_part(part,part['name'])
        elif STEP=='edge':
            install_part(PARTS['edge'],'edge')
        elif STEP=='walk':
            mesh_actor(EDITOR.get_editor_world(),PARTS['edge']['name'])
            reimport_shared_structure(PARTS['walk'])
        elif STEP=='glazing':
            install_part(PARTS['glazing'],'glazing')
            fit_entry_skylights()
        save_installed_map()
        return
    if ROOM=='R_TERR':
        if STEP=='bearing':
            for part in family_patio_roof_parts():install_part(part,part['name'])
        elif STEP in ('pave','edge'):
            install_part(PARTS[STEP],STEP)
        elif STEP=='walk':
            world=EDITOR.get_editor_world()
            mesh_actor(world,PARTS['edge']['name'])
            reimport_shared_structure(PARTS['walk'])
        save_installed_map()
        return
    if ROOM=='R_WALK':
        if STEP=='pave':
            for part in roof_walk_decks():install_part(part,part['name'])
            reimport_shared_structure({**ROOF_STAIR_DECK,'folder':'Anterooms'})
        elif STEP=='edge':
            install_part(PARTS['edge'],'edge')
            reimport_shared_structure(roof_landing_guard(False))
        elif STEP=='walk':
            world=EDITOR.get_editor_world()
            mesh_actor(world,PARTS['edge']['name'])
            guard=mesh_actor(world,ROOF_STAIR_GUARD['name'])
            reimport_shared_structure(roof_landing_guard(True))
            if not guard.actor_has_tag('MansionRoofWalkConnected'):
                guard.tags=[*guard.tags,'MansionRoofWalkConnected']
        save_installed_map()
        return
    if ROOM=='TER_E':
        if STEP=='light':
            finish_lighting()
            return
        if STEP=='pave':
            for part in service_terrace_decks(PLAN):reimport_shared_structure(part)
            reimport_shared_structure(service_terrace_bearing(PLAN,'PANTRY'))
        elif STEP=='edge':
            install_part(PARTS['edge'],'edge')
            reimport_shared_structure(service_terrace_bearing(PLAN,'LOCKERS'))
        elif STEP=='walk':
            mesh_actor(EDITOR.get_editor_world(),PARTS['edge']['name'])
            reimport_shared_structure(PARTS['walk'])
            fit_door()
        save_installed_map()
        return
    if ROOM=='TER_F':
        if STEP=='lightcheck':
            finish_lighting()
            return
        if STEP=='pave':
            finish_suite_floor_zone()
            return
        if STEP=='edge':
            install_part(PARTS['edge'],'edge')
        if STEP=='walk':
            mesh_actor(EDITOR.get_editor_world(),PARTS['edge']['name'])
            for actor in ACTORS.get_all_level_actors():
                if actor.actor_has_tag('UpperWindow') and actor.get_actor_label()=='Lounge north framed window':
                    assert ACTORS.destroy_actor(actor)
            reimport_shared_structure(dict(name='SM_Mansion_UpperWalls',folder='Upstairs'))
            fit_door()
        save_installed_map()
        return
    if ROOM=='PANIC' and STEP=='south':
        reimport_shared_structure(PARTS['south'])
        save_installed_map()
        return
    if ROOM=='SAFE_HALL' and STEP=='floor':
        for part in controlled_vestibule_floor(PLAN):
            reimport_shared_structure(part)
        save_installed_map()
        return
    if ROOM in ('LAUNDRY','CLEAN') and STEP in ('floor','east'):
        part=upper_utility_bearing(PLAN,ROOM) if STEP=='floor' else PARTS['east']
        reimport_shared_structure(part)
        save_installed_map()
        return
    if ROOM=='F_BACK' and STEP=='floor':
        decks,bearings=gallery_floor_structure(PLAN)
        for part in (*decks,*bearings):
            reimport_shared_structure(part)
        save_installed_map()
        return
    if ROOM=='F1_LIFT' and STEP=='floor':
        for room in ('SCULL','LOCKERS'):
            part=describe_room(PLAN,room)['parts']['south']
            reimport_shared_structure({**part,'folder':'Anterooms'})
        save_installed_map()
        return
    if ROOM=='F1_LIFT' and STEP=='edgefloor':
        part=describe_room(PLAN,'LOCKERS')['parts']['west']
        reimport_shared_structure({**part,'folder':'Anterooms'})
        save_installed_map()
        return
    if ROOM=='F1_LIFT' and STEP=='ceiling':
        install_part(PARTS['ceiling'],'ceiling')
        install_part(ground_shaft_guard(740),'roof_shaft_guard')
        save_installed_map()
        return
    if ROOM=='R_SVC' and STEP=='south':
        reimport_shared_structure(PARTS['south'])
        reimport_shared_structure(ROOF_STAIR_HOUSE_GUARD)
        save_installed_map()
        return
    if ROOM=='F1_SVC' and STEP=='ceiling':
        install_part(PARTS['ceiling'],'ceiling')
        install_part(ROOF_STAIR_GUARD,'roof_guard')
        save_installed_map()
        return
    if ROOM=='F1_SVC' and STEP=='door':
        hall=describe_room(PLAN,'F_SPINE')
        for part in ({**hall['parts']['north'],'folder':'Anterooms'},UPPER_STAIRS_REVISED_GUARD,ROOF_EXIT_GUARD):
            reimport_shared_structure(part)
        install_part(ROOF_STAIR_DOOR_SURROUND,'roof_exit_surround')
        install_service_stair_flights('Lower',740,'MansionRoofServiceStairFlight')
        fit_door()
        return
    if ROOM=='F1_SVC' and STEP=='north':
        ground=describe_room(PLAN,'G_SVC')
        reimport_shared_structure({**ground['parts']['north'],'folder':'Anterooms'})
        install_part(PARTS['north'],'north')
        save_installed_map()
        return
    if ROOM=='F1_SVC' and STEP=='south':
        hall=describe_room(PLAN,'F_SPINE')
        reimport_shared_structure({**hall['parts']['ceiling'],'folder':'Anterooms'})
        install_part(PARTS['south'],'south')
        save_installed_map()
        return
    if ROOM=='F1_SVC' and STEP=='floor':
        hall=describe_room(PLAN,'SERVICE')
        reimport_shared_structure({**hall['parts']['north'],'folder':'Anterooms'})
        save_installed_map()
        return
    if ROOM=='G_LIFT' and STEP=='north':
        for actor in ACTORS.get_all_level_actors():
            if actor.actor_has_tag('MansionRoom_G_LIFT_north'):
                assert part_name(actor)=='SM_Mansion_GroundLiftNorth'
                assert ACTORS.destroy_actor(actor)
        assert unreal.EditorLoadingAndSavingUtils.save_map(EDITOR.get_editor_world(),MAP)
        old='/Game/EchoProtocol/Mansion/Anterooms/SM_Mansion_GroundLiftNorth'
        if LIB.does_asset_exist(old):
            assert not LIB.find_package_referencers_for_asset(old,True),old
            assert LIB.rename_asset(old,'/Game/_ToDelete/SM_Mansion_GroundLiftNorth')
        save_installed_map()
        return
    if ROOM=='G_LIFT' and STEP=='floor':
        install_part(PARTS['floor'],'floor')
        install_part(ground_shaft_guard(),'shaft_guard')
        save_installed_map()
        return
    if ROOM=='G_LIFT' and STEP=='ceiling':
        install_part(PARTS['ceiling'],'ceiling')
        install_part(ground_shaft_guard(380),'upper_shaft_guard')
        save_installed_map()
        return
    if ROOM=='G_SVC' and STEP=='door':
        for key in ('SERVICE','F_SPINE'):
            room=describe_room(PLAN,key)
            reimport_shared_structure({**room['parts']['north'],'folder':'Anterooms'})
        reimport_shared_structure(LOWER_GUARD)
        install_service_stair_flights('Upper',0,'MansionGroundServiceStairFlight')
        fit_door()
        return
    if ROOM=='G_SVC' and STEP=='ceiling':
        install_part(PARTS['ceiling'],'ceiling')
        install_part(UPPER_GUARD,'upper_guard')
        save_installed_map()
        return
    if ROOM=='SVC' and STEP=='door':
        reimport_shared_structure(PARTS['south'])
        fit_door()
        return
    if ROOM=='PLANT' and STEP=='south':
        reimport_shared_structure(PARTS['south'])
        save_installed_map()
        return
    if ROOM=='A_BED' and STEP in ('floor','north'):
        shared=([*suite_a_decks(),*suite_a_deck_bearings()] if STEP=='floor' else
                [dict(name=PARTS['north']['name'],folder='Upstairs'),
                 dict(name='SM_Mansion_GuestGalleryWalls',folder='GuestGallery')])
        for part in shared:reimport_shared_structure(part)
        save_installed_map()
        return
    if ROOM=='B_BED' and STEP in ('floor','north'):
        shared=suite_b_deck() if STEP=='floor' else dict(name=PARTS['north']['name'],folder='Upstairs')
        reimport_shared_structure(shared)
        if STEP=='floor':reimport_shared_structure(dict(name='SM_Mansion_FrontHallEast',folder='FrontHall'))
        save_installed_map()
        return
    if ROOM=='D_BED' and STEP in ('floor','south'):
        if STEP=='floor':
            decks,footings=suite_d_lower_structure(PLAN)
            for part in (*decks,*footings):reimport_shared_structure(part)
        else:
            reimport_shared_structure(dict(name=PARTS['south']['name'],folder='Upstairs'))
        save_installed_map()
        return
    if ROOM=='MASTER' and STEP in ('floor','south'):
        shared=master_lower_structure(PLAN) if STEP=='floor' else [dict(name=PARTS['south']['name'],folder='Upstairs')]
        for part in shared:reimport_shared_structure(part)
        save_installed_map()
        return
    if ROOM=='M_DRESS' and STEP=='floor':
        for part in master_dressing_lower_structure(PLAN):reimport_shared_structure(part)
        save_installed_map()
        return
    if ROOM=='GARAGE' and STEP=='north':
        ceiling=describe_room(PLAN,'SERVICE')['parts']['ceiling']
        reimport_shared_structure({**ceiling,'folder':'Anterooms'})
        save_installed_map()
        return
    if ROOM=='C_BED' and STEP=='west':
        divider=describe_room(PLAN,'B_BATH')['parts']['north']
        reimport_shared_structure({**divider,'folder':'Anterooms'})
        save_installed_map()
        return
    if (ROOM,STEP) in (('C_BED','floor'),('F_SPINE','west')):
        shared=garage_deck(PLAN) if ROOM=='C_BED' else dict(name=PARTS['west']['name'],folder='Upstairs')
        reimport_shared_structure(shared)
        save_installed_map()
        return
    if ROOM in ('PLANT_R','R_LIFT') and STEP=='door':
        route=('R_WALK','R_EAST') if ROOM=='PLANT_R' else ('R_WALK',)
        for guard in roof_route_guards(PLAN,route):reimport_shared_structure(guard)
        fit_door()
        return
    if STEP=='door':
        fit_door()
        return
    if STEP in ('finishfloor','finishceiling'):
        finish_surface()
        return
    if ROOM=='FOY' and STEP=='upperband':
        reimport_shared_structure(PARTS['upperband'])
        save_installed_map()
        return
    if ROOM=='FOY' and STEP=='westjoint':
        original=json.loads((ROOT/'SourceArt/MansionFrontHall/west.json').read_text(encoding='utf-8'))
        reimport_shared_structure(front_hall_partition_cap(original,'west'))
        save_installed_map()
        return
    if ROOM=='FOY' and STEP=='finishwall':
        finish_front_hall_walls()
        return
    if ROOM=='SERVICE' and STEP=='finishwall':
        finish_staff_corridor_walls()
        return
    if ROOM=='PLANT_R' and STEP=='finishwall':
        finish_roof_plant_walls()
        return
    if ROOM=='F_BACK' and STEP=='finishwall':
        _,bearings=gallery_floor_structure(PLAN)
        reimport_shared_structure(bearings[0])
        set_service_gallery_tile()
    if ROOM=='LAUNDRY' and STEP=='finishwall':
        reimport_shared_structure(upper_utility_bearing(PLAN,ROOM))
    if ROOM=='PANIC' and STEP=='finishwall':
        set_service_gallery_tile()
    if STEP=='wall_face':
        finish_basement_wall_zone()
        return
    if ROOM=='B_SPINE' and STEP=='joinwall':
        finish_basement_cross_hall_wall()
        return
    if ROOM=='SCULL' and STEP=='joinwall':
        for name in (PARTS['north']['name'],'SM_Mansion_ShowKitchenSouth'):
            reimport_shared_structure({'name':name,'folder':'Anterooms'})
        save_installed_map()
        return
    if ROOM=='WC_G' and STEP=='glazing':
        fit_powder_room_window()
        return
    if ROOM in SOUTH_GLAZING and STEP=='glazing':
        fit_south_windows()
        return
    if ROOM in WEST_GLAZING and STEP=='glazing':
        fit_west_windows()
        return
    if ROOM=='G_BATH' and STEP=='glazing':
        fit_guest_bath_windows()
        return
    if ROOM in UPPER_PRIVACY_GLAZING and STEP=='glazing':
        fit_upper_bath_window()
        return
    if ROOM in SERVICE_EAST_GLAZING and STEP=='glazing':
        fit_service_east_window()
        return
    if ROOM in NORTH_GLAZING and STEP in ('glazing','glazingeast'):
        fit_north_windows()
        return
    if ROOM in BATH_SHOWER_SITES and STEP=='shower':
        install_part(skirting(DESCRIPTION),'finishwall')
        fit_room_shower()
        return
    if ROOM in BATH_SHOWER_SITES and STEP=='wetwall':
        finish_bath_wet_wall()
        return
    if ROOM in VANITY_ROOMS and STEP in ('vanity','vanitytop'):
        fit_bath_vanity()
        return
    if ROOM in FLOOR_ALARM_SITES and STEP=='alarm':
        fit_floor_alarm()
        return
    if ROOM in DRESS_RAILS and STEP=='rail':
        fit_dressing_rail()
        return
    if ROOM in READING_ROOMS and STEP=='readingseats':
        fit_library_seating()
        return
    if ROOM=='SVC' and STEP=='lightcheck':
        light_basement_service_stair()
        return
    if STEP in ('light','lightcheck'):
        finish_lighting()
        return
    if STEP=='primarything':
        if ROOM=='Y_COURT':
            fit_visitor_court()
        elif ROOM=='Y_PARK':
            finish_visitor_parking()
        elif ROOM=='Y_ACCENTS':
            fit_garden_accents()
        elif ROOM=='LAUNDRY':
            fit_family_laundry_washer()
        elif ROOM=='FOY':
            fit_front_hall_group(False)
        elif ROOM=='GUEST':
            fit_guest_bed()
        elif ROOM in UPSTAIRS_BEDS:
            fit_upstairs_bed()
        elif ROOM in DRESS_STORAGE_ROOMS:
            fit_guest_dress_storage()
        elif ROOM=='DINING':
            fit_dining_furniture()
        elif ROOM=='KITCHEN':
            fit_kitchen_island()
        elif ROOM=='WELL_STORE':
            fit_spa_shelves()
        elif ROOM=='STAFF':
            fit_staff_seating()
        elif ROOM=='MEDIA':
            fit_media_shelves()
        elif ROOM=='WINE':
            fit_wine_furniture()
        elif ROOM=='TOWEL':
            fit_linen_storage()
        elif WASHROOM_FITTINGS:
            fit_staff_washroom()
        elif ROOM=='CIN':
            fit_cinema_seats()
        elif ROOM=='SPA':
            fit_pool_loungers()
        elif ROOM=='CHANGE':
            fit_changing_room_furniture()
        elif ROOM=='GYM':
            fit_gym_equipment()
        elif ROOM=='MASS':
            fit_treatment_table()
        elif ROOM=='PLANT':
            fit_plant_air_handler()
        elif ROOM=='PLANT_R':
            fit_roof_air_handler()
        elif ROOM=='SEC':
            fit_monitoring_rack()
        elif ROOM=='WORK':
            fit_workshop_bench()
        elif STEP in SERVICE_SCAN_PROPS.get(ROOM,{}):
            fit_service_scan_prop()
        elif ROOM in SERVICE_SHELVES:
            fit_service_shelves()
        elif ROOM=='MUD':
            fit_mudroom_bench()
        elif ROOM=='LOCKERS':
            fit_staff_lockers()
        elif ROOM=='STORE':
            fit_store_shelves()
        elif ROOM=='COAT':
            fit_coat_room_furniture()
        elif ROOM=='LIB':
            fit_library_shelves()
        else:
            fit_living_seats()
        return
    if ROOM=='FOY' and STEP=='smallthings':
        fit_front_hall_group(True)
        return
    if ROOM=='LOCKERS' and STEP=='smallthings':
        fit_lockers_basket()
        return
    if ROOM=='LAUNDRY' and STEP=='smallthings':
        fit_family_laundry_basket()
        return
    if (ROOM=='GUEST' or ROOM in UPSTAIRS_BEDS) and STEP=='smallthings':
        fit_guest_bedside()
        return
    if ROOM in DRESS_STORAGE_ROOMS and STEP=='smallthings':
        fit_guest_dress_linen()
        return
    if ROOM=='LIVING' and STEP=='smallthings':
        fit_living_tabletop()
        return
    if ROOM=='DINING' and STEP=='smallthings':
        fit_dining_tabletop()
        return
    if ROOM=='KITCHEN' and STEP=='smallthings':
        fit_kitchen_tabletop()
        return
    if ROOM in BED_PILLOWS and STEP=='pillows':
        fit_guest_pillows()
        return
    if ROOM=='FOY' and STEP=='cabinetface':
        fit_front_hall_group(False)
        return
    if ROOM=='STAFF' and STEP=='smallthings':
        fit_staff_tabletop()
        return
    if ROOM=='MEDIA' and STEP=='smallthings':
        fit_media_accessories()
        return
    if ROOM=='WINE' and STEP=='smallthings':
        fit_wine_bottles()
        return
    if ROOM=='TOWEL' and STEP=='smallthings':
        fit_linen_baskets()
        return
    if ROOM=='TOWEL' and STEP=='cabinetface':
        fit_linen_storage()
        return
    if ROOM=='STAFF' and STEP=='cabinetface':
        fit_staff_cupboard()
        return
    if WASHROOM_SMALL and STEP=='smallthings':
        fit_staff_washroom()
        return
    if STEP in SERVICE_SCAN_PROPS.get(ROOM,{}):
        fit_service_scan_prop()
        return
    if ROOM=='CIN' and STEP=='smallthings':
        fit_cinema_controller()
        return
    if ROOM=='SPA' and STEP=='smallthings':
        fit_pool_towel_station()
        return
    if ROOM=='CHANGE' and STEP=='smallthings':
        fit_changing_room_linen()
        return
    if ROOM=='GYM' and STEP=='smallthings':
        fit_gym_hydration()
        return
    if ROOM=='MASS' and STEP=='smallthings':
        fit_treatment_linen()
        return
    if ROOM=='WELL_STORE' and STEP=='smallthings':
        fit_spa_store_linen()
        return
    if ROOM in ('PLANT','PLANT_R') and STEP=='smallthings':
        fit_plant_fire_extinguisher()
        return
    if ROOM=='B_BACK' and STEP=='smallthings':
        fit_back_hall_alarm()
        return
    if ROOM in HALL_SWITCH_SITES and STEP=='smallthings':
        fit_wall_switch()
        return
    if ROOM=='SEC' and STEP=='smallthings':
        fit_monitoring_workstation()
        return
    if ROOM=='SEC' and STEP=='monitor':
        fit_monitoring_display()
        return
    if ROOM=='MEDIA' and STEP=='monitor':
        fit_media_equipment_rack()
        return
    if ROOM=='WORK' and STEP=='smallthings':
        fit_workshop_tool_chest()
        return
    if ROOM=='STORE' and STEP=='smallthings':
        fit_store_crates()
        return
    if ROOM=='COAT' and STEP=='smallthings':
        fit_coat_room_basket()
        return
    if ROOM=='LIB' and STEP=='smallthings':
        fit_library_books()
        return
    if ROOM=='GYM' and STEP=='mirror':
        fit_gym_mirror()
        return
    if ROOM=='GYM' and STEP=='cardio':
        fit_gym_equipment()
        return
    if ROOM=='CHANGE' and STEP=='shower':
        fit_changing_shower()
        return
    if ROOM=='CIN' and STEP=='finishwall':
        install_part(skirting(DESCRIPTION),STEP)
        install_part(cinema_wall_panels(DESCRIPTION),'acoustic')
        finish_basement_wall_zone()
        return
    if ROOM=='CIN' and STEP=='screen':
        fit_cinema_screen()
        return
    if ROOM=='CIN' and STEP=='projector':
        fit_cinema_projector()
        return
    if ROOM=='CIN' and STEP=='speakers':
        fit_cinema_speakers()
        return
    if ROOM=='CIN' and STEP=='ceilingfill':
        fit_cinema_ceiling_fill()
        return
    if ROOM in ('SPA','CHANGE','WELL_STORE') and STEP=='finishwall':
        install_part(skirting(DESCRIPTION),STEP)
        finish_basement_wall_zone()
        return
    if ROOM in ('PLANT','SEC','WORK','STORE','B_HALL','B_SPINE') and STEP=='finishwall':
        finish_basement_wall_zone()
        return
    if ROOM=='WORK' and STEP=='benchwall':
        finish_basement_wall_zone('WORK_BENCH')
        return
    if ROOM=='B_BACK' and STEP=='finishwall':
        finish_back_hall_walls()
        return
    if ROOM=='SPA' and STEP=='basin':
        fit_pool_basin()
        return
    if ROOM=='SPA' and STEP=='water':
        fit_pool_water()
        return
    if ROOM=='SPA' and STEP=='basinlights':
        fit_pool_basin_lights()
        return
    if ROOM=='STAFF' and STEP=='finishwall':
        for room in ('B_HALL','B_SPINE'):
            part=describe_room(PLAN,room)['parts']['south']
            reimport_shared_structure({**part,'folder':'Anterooms'})
    part=skirting(DESCRIPTION) if STEP=='finishwall' else PARTS[STEP]
    install_part(part,STEP)
    if ROOM=='LAUNDRY' and STEP=='west':
        # This former exterior window now separates the laundry from the family lounge.
        obsolete=[actor for actor in ACTORS.get_all_level_actors()
                  if actor.actor_has_tag('UpperWindow') and actor.get_actor_label()=='Lounge east north framed window']
        for window in obsolete:
            assert part_name(window)=='SM_PH_UpperWindow'
            assert ACTORS.destroy_actor(window)
    if ROOM=='A_BED' and STEP=='west':
        reimport_shared_structure(dict(name='SM_Mansion_StudyWest',folder='Study'))
    if ROOM=='A_BATH' and STEP=='south':
        reimport_shared_structure(dict(name='SM_Mansion_StudySouth',folder='Study'))
    if ROOM=='A_DRESS' and STEP=='east':
        reimport_shared_structure(dict(name='SM_Mansion_FrontHallWest',folder='FrontHall'))
    if ROOM=='F_SPINE' and STEP=='floor':
        for part in staff_hall_bearings(PLAN):reimport_shared_structure(part)
    if ROOM=='B_BED' and STEP=='south':
        reimport_shared_structure(dict(name='SM_Mansion_LibrarySouth',folder='Anterooms'))
    if ROOM=='DINING':
        if STEP in ('floor','north','east'):
            install_part(dining_piers(STEP),'piers')
        old={
            'floor':{'SM_Mansion_UpperLoungeFoundation','SM_Mansion_UpperLoungeSupport'},
            'ceiling':{'SM_Mansion_UpperLoungeFloor'},
        }.get(STEP,set())
        for actor in ACTORS.get_all_level_actors():
            if isinstance(actor,unreal.StaticMeshActor) and part_name(actor) in old:
                assert ACTORS.destroy_actor(actor)
    save_installed_map()


def import_mesh(name,folder):
    task=unreal.AssetImportTask()
    task.filename=str(ROOT/'SourceArt/MansionAnterooms'/f'{name}.fbx')
    task.destination_path=folder
    task.destination_name=name
    task.automated=True
    task.replace_existing=True
    opts=unreal.FbxImportUI()
    opts.set_editor_property('automated_import_should_detect_type',False)
    opts.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
    opts.set_editor_property('import_mesh',True)
    opts.set_editor_property('import_materials',False)
    opts.set_editor_property('import_textures',False)
    opts.static_mesh_import_data.set_editor_property('combine_meshes',True)
    opts.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
    task.options=opts
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh=LIB.load_asset(f'{task.destination_path}/{name}')
    assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12,name
    body=mesh.get_editor_property('body_setup')
    body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    return mesh


def reimport_shared_structure(part,overrides=None):
    name=part['name']
    folder=f'/Game/EchoProtocol/Mansion/{part["folder"]}'
    world=EDITOR.get_editor_world()
    actor=mesh_actor(world,name)
    component=actor.static_mesh_component
    mesh=component.static_mesh
    assert mesh.get_path_name()==f'{folder}/{name}.{name}',mesh.get_path_name()
    material_by_slot={str(slot.material_slot_name):component.get_material(i)
                      for i,slot in enumerate(mesh.get_editor_property('static_materials'))}
    mesh=import_mesh(name,folder)
    assert mesh==component.static_mesh
    slots=mesh.get_editor_property('static_materials')
    if 'slots' in part:assert {str(slot.material_slot_name) for slot in slots}==set(part['slots'])
    for i,slot in enumerate(slots):
        label=str(slot.material_slot_name)
        material=(overrides or {}).get(label) or material_by_slot.get(label) or LIB.load_asset(FINISHES[label])
        if label=='Oak' and not overrides:material=LIB.load_asset(FINISHES[label])
        mesh.set_material(i,material)
        component.set_material(i,material)
    assert LIB.save_loaded_asset(mesh)


def install_part(part,kind,*,location=None):
    assert 'pieces' in part,STEP
    name=part['name']
    tag=f'MansionRoom_{ROOM}_{kind}'
    world=EDITOR.get_editor_world()
    assert world.get_name()==MAP.rsplit('/',1)[-1]
    mesh=import_mesh(name,'/Game/EchoProtocol/Mansion/Anterooms')
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        if kind=='acoustic':
            material=room_finish_instance(cinema_carpet_material(),'AcousticFabric',{
                'UseWorldXY':0.,'FinishRoughnessMean':.94,'FinishRoughnessContrast':.24,
                'FinishNormalContrast':.24,'FinishColorContrast':.22,'DirtMaskStrength':.02})
            editor=unreal.MaterialEditingLibrary
            editor.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(.15,.135,.115,1))
            editor.update_material_instance(material)
            assert LIB.save_loaded_asset(material)
        else:
            label=str(slot.material_slot_name)
            path='/Game/Assets/PolyHaven/MansionRoomFinishes/GuestSuite/MI_GuestSuiteBedHeadFabric' if label=='Fabric' else FINISHES[label]
            material=LIB.load_asset(path)
        assert material
        if kind=='finishwall':
            values={'UseWorldXY':0.,'FinishNormalContrast':.55}
            if ROOM in BATH_SHOWER_SITES:
                values.update(FinishNormalContrast=.2,FinishColorContrast=.19,FinishRoughnessMean=.74)
            if ROOM=='GYM':values.update(FinishNormalContrast=.22,FinishRoughnessMean=.86,FinishRoughnessContrast=.24)
            if ROOM=='WELL_STORE':values.update(FinishNormalContrast=.22,FinishColorContrast=.11,FinishRoughnessMean=.8)
            material=room_finish_instance(material,'Skirting',values)
            if ROOM=='WELL_STORE':
                edit=unreal.MaterialEditingLibrary
                edit.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(.29,.294,.283,1))
                edit.update_material_instance(material)
                assert LIB.save_loaded_asset(material)
        mesh.set_material(index,material)
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/Anterooms')
    provider='ambientCG' if kind=='acoustic' else 'Poly Haven'
    LIB.set_metadata_tag(mesh,'AI_License',f'Project original; surface finishes by {provider}, CC0-1.0')
    LIB.set_metadata_tag(mesh,'AI_Desc',f'{DESCRIPTION["name"]}: {kind}, fitted structural mesh with metre UVs')
    assert LIB.save_loaded_asset(mesh)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    x,y=DESCRIPTION['room'][:2]
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*(location or (x,y,DESCRIPTION['floor']))))
    actor.set_actor_label(name)
    actor.set_folder_path('Mansion/Anterooms/'+ROOM)
    actor.tags=[tag]
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    if kind=='finishwall':
        plaster=LIB.load_asset('/Game/Assets/PolyHaven/MansionStudy/Finishes/MI_StudyWalls')
        walls=dict.fromkeys(name for side in ('north','east','south','west')
                            for name in (PARTS[side]['name'],*PARTS[side].get('others',())))
        for name in walls:
            wall=mesh_actor(world,name).static_mesh_component
            for slot in range(wall.get_num_materials()):
                if wall.get_material(slot).get_name()=='MI_PilotPlaster':wall.set_material(slot,plaster)


def save_installed_map():
    assert unreal.EditorLoadingAndSavingUtils.save_map(EDITOR.get_editor_world(),MAP)
    runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    unreal.log(f'[Anteroom] {ROOM} {STEP} saved')


def room_finish_instance(base,name,values):
    editor=unreal.MaterialEditingLibrary
    src=LIB.get_metadata_tag(base,'AI_Source')
    ambient=src.startswith('https://ambientcg.com/view?id=')
    assert (ambient or src.startswith('https://polyhaven.com/a/')) and LIB.get_metadata_tag(base,'AI_License')=='CC0-1.0',base
    provider='AmbientCG' if ambient else 'PolyHaven'
    stem=ROOMS[ROOM][0]
    destination=f'/Game/Assets/{provider}/MansionRoomFinishes/{stem}/MI_{stem}{name}'
    material=LIB.load_asset(destination) if LIB.does_asset_exist(destination) else LIB.duplicate_asset(base.get_path_name(),destination)
    assert material and material.get_editor_property('parent').get_name()=='M_Surface_Master'
    before=editor.get_material_instance_scalar_parameter_value(base,'RealSizeMeters')
    if not ambient and LIB.get_metadata_tag(material,'AI_Source')!=src:
        master=base.get_editor_property('parent')
        for key in editor.get_texture_parameter_names(master):
            texture=editor.get_material_instance_texture_parameter_value(base,key)
            if texture:editor.set_material_instance_texture_parameter_value(material,key,texture)
        for key in editor.get_scalar_parameter_names(master):
            value=editor.get_material_instance_scalar_parameter_value(base,key)
            editor.set_material_instance_scalar_parameter_value(material,key,value)
    if ambient:
        main=LIB.load_asset('/Game/Assets/Surfaces/M_Surface_Master')
        editor.set_material_instance_parent(material,main)
        editor.update_material_instance(material)
        for key in ('BaseColor','NormalMap','RoughnessMap','SecondaryColor'):
            texture=editor.get_material_instance_texture_parameter_value(base,key)
            assert texture.get_path_name().startswith(f'/Game/Assets/{provider}/')
            editor.set_material_instance_texture_parameter_value(material,key,texture)
        editor.set_material_instance_scalar_parameter_value(material,'RealSizeMeters',before)
        editor.set_material_instance_scalar_parameter_value(material,'SecondaryBlend',0.)
    for key,value in values.items():
        editor.set_material_instance_scalar_parameter_value(material,key,value)
    editor.update_material_instance(material)
    for key,value in values.items():
        assert abs(editor.get_material_instance_scalar_parameter_value(material,key)-value)<.001,key
    after=editor.get_material_instance_scalar_parameter_value(material,'RealSizeMeters')
    assert before>0 and abs(before-after)<.001,(before,after)
    for key,srgb in (('BaseColor',True),('NormalMap',False),('RoughnessMap',False)):
        texture=editor.get_material_instance_texture_parameter_value(material,key)
        assert texture and texture.get_path_name().startswith(f'/Game/Assets/{provider}/')
        assert texture.get_editor_property('srgb')==srgb,key
    LIB.set_metadata_tag(material,'AI_Source',src)
    LIB.set_metadata_tag(material,'AI_License','CC0-1.0')
    LIB.set_metadata_tag(material,'AI_Desc',f'{DESCRIPTION["name"]} {name}: sourced surface with metre UVs')
    assert LIB.save_loaded_asset(material)
    return material


def apply_part_finish(world,part,material):
    component=mesh_actor(world,part['name']).static_mesh_component
    for index,slot in enumerate(component.static_mesh.get_editor_property('static_materials')):
        if str(slot.material_slot_name)==part['finish']:
            component.set_material(index,material)
    assert any(component.get_material(i)==material for i in range(component.get_num_materials())),part['name']


def set_service_gallery_tile():
    world=EDITOR.get_editor_world()
    name='MI_UpperServiceGalleryFloor'
    layout=LIB.load_asset(f'/Game/Assets/PolyHaven/MansionRoomFinishes/UpperServiceGallery/{name}')
    assert layout and LIB.get_metadata_tag(layout,'AI_License')=='CC0-1.0',name
    decks,_=gallery_floor_structure(PLAN)
    for deck in decks:
        apply_part_finish(world,dict(deck,finish='Tile'),layout)


def finish_front_hall_walls():
    wall=room_finish_instance(LIB.load_asset(FINISHES['Plaster']),'Wall',{
        'UseWorldXY':0.,'FinishColorContrast':.13,'FinishNormalContrast':.10,
        'FinishRoughnessContrast':.14,'FinishRoughnessMean':.83,'DirtMaskStrength':.01,
    })
    world=EDITOR.get_editor_world()
    for side in ('south','west','east'):
        apply_part_finish(world,dict(PARTS[side],finish='Plaster'),wall)
    # The north wall is the gallery's shared finished partition.
    save_installed_map()


def finish_staff_corridor_walls():
    world=EDITOR.get_editor_world()
    wall=room_finish_instance(LIB.load_asset(FINISHES['Plaster']),'HallWall',{
        'UseWorldXY':0.,'FinishColorContrast':.12,'FinishNormalContrast':.10,
        'FinishRoughnessMean':.84,'FinishRoughnessContrast':.13,'DirtMaskStrength':.015,
    })
    # Shared gallery side and exterior doorway retain their own finish.
    for side in ('north','south','east'):
        apply_part_finish(world,PARTS[side],wall)
    save_installed_map()


def finish_roof_plant_walls():
    world=EDITOR.get_editor_world()
    for side in ('north','south','east','west'):
        part=PARTS[side]
        wall=room_finish_instance(LIB.load_asset(FINISHES[part['finish']]),'Washable'+part['finish'],{
            'UseWorldXY':0.,'FinishColorContrast':.16,'FinishNormalContrast':.12,
            'FinishRoughnessMean':.82,'FinishRoughnessContrast':.19,'DirtMaskStrength':.02,
        })
        apply_part_finish(world,part,wall)
    save_installed_map()


def finish_surface():
    if STEP=='finishfloor' and ROOM in BASEMENT_SCAN_FLOORS:
        finish_basement_floor_zone()
        return
    if STEP=='finishfloor' and ROOM in SUITE_FLOOR_ROOMS:
        finish_suite_floor_zone()
        return
    world=EDITOR.get_editor_world()
    if STEP=='finishfloor':
        part=PARTS['floor']
        material_key='Tile' if ROOM in ('WC_G','G_BATH') else part['finish']
        base=LIB.load_asset(FINISHES[material_key])
        values={'FinishRoughnessContrast':.62,'FinishRoughnessMean':.77,'FinishNormalContrast':.86}
        if ROOM in ('FOY','PUBLIC'):
            assert LIB.get_metadata_tag(base,'AI_Source')=='https://polyhaven.com/a/marble_01'
            values.update(FinishColorContrast=.34,FinishRoughnessContrast=.22,
                          FinishRoughnessMean=.68,FinishNormalContrast=.34)
        if ROOM in SERVICE_FLOOR_COLORS:
            values.update(FinishColorContrast=.48,FinishRoughnessContrast=.25,
                          FinishRoughnessMean=.89 if ROOM=='GARAGE' else .79,FinishNormalContrast=.40)
        name='Floor'
    else:
        part=PARTS['ceiling']
        base=LIB.load_asset('/Game/Assets/PolyHaven/MansionStudy/Finishes/MI_StudyCeiling')
        values={'FinishNormalContrast':.06,'FinishRoughnessMean':.9,'FinishColorContrast':.07}
        name='Ceiling'
        if ROOM=='SPA':values.update(FinishRoughnessMean=.82,FinishRoughnessContrast=.12)
        if ROOM=='GYM':values.update(FinishNormalContrast=.035,FinishRoughnessMean=.94,FinishColorContrast=.055)
        if ROOM=='MASS':values.update(FinishNormalContrast=.045,FinishRoughnessMean=.87,FinishColorContrast=.065)
    room_finish=room_finish_instance(base,name,values)
    if ((ROOM in ('CIN','GYM','MASS','WELL_STORE') and name=='Ceiling')
            or (ROOM in ('FOY','PUBLIC',*SERVICE_FLOOR_COLORS) and name=='Floor')):
        editor=unreal.MaterialEditingLibrary
        color={'FOY':(.41,.40,.37),'PUBLIC':(.41,.40,.37),'CIN':(.166,.153,.152),'GYM':(.59,.61,.60),
               'MASS':(.49,.46,.41),'WELL_STORE':(.56,.57,.55),**SERVICE_FLOOR_COLORS}[ROOM]
        editor.set_material_instance_vector_parameter_value(room_finish,'FinishColorMean',unreal.LinearColor(*color,1))
        editor.update_material_instance(room_finish)
        assert LIB.save_loaded_asset(room_finish)
    apply_part_finish(world,part,room_finish)
    save_installed_map()


BASEMENT_SCAN_FLOORS={
    'B_HALL':('Tile',.42,.43,(.342,.356,.355)),
    'B_SPINE':('Tile',.42,.43,(.342,.356,.355)),
    'CIN':('Carpet',.24,.34,(.14,.139,.146)),
    'SPA':('Tile',.63,.57,(.37,.397,.402)),
    'CHANGE':('Tile',.64,.55,(.33,.355,.36)),
    'GYM':('Rubber',.65,.43,(.145,.149,.144)),
    'MASS':('Oak',.54,.42,(.34,.254,.173)),
    'WELL_STORE':('Tile',.61,.49,(.37,.368,.346)),
    'PLANT':('Concrete',.48,.57,(.276,.30,.304)),
    'B_BACK':('Tile',.42,.34,(.33,.347,.348)),
    'SEC':('Tile',.31,.21,(.284,.31,.313)),
    'WORK':('Concrete',.47,.46,(.309,.33,.34)),
    'STORE':('Concrete',.45,.38,(.27,.292,.30)),
    'STAFF':('Tile',.77,.48,(.33,.32,.30)),
    'MEDIA':('Concrete',.49,.45,(.28,.28,.27)),
    'WINE':('Marble',.55,.30,(.24,.23,.22)),
    'TOWEL':('Tile',.77,.48,(.33,.32,.30)),
    'WC_B':('Tile',.82,.49,(.37,.35,.32)),
}

BASEMENT_WALL_COLORS={'CIN':(.20,.18,.165),'SPA':(.45,.48,.47),'CHANGE':(.52,.535,.525),'WC_B':(.51,.54,.52),'STAFF':(.47,.47,.42),'MEDIA':(.34,.38,.41),
                      'WINE':(.39,.37,.32),'TOWEL':(.45,.46,.41),'WELL_STORE':(.49,.49,.46),
                      'PLANT':(.39,.41,.41),'SEC':(.47,.49,.50),'WORK':(.45,.47,.465),
                      'STORE':(.43,.448,.45),'B_HALL':(.50,.515,.499),'B_SPINE':(.47,.485,.473)}


def finish_back_hall_walls():
    wall_finish=room_finish_instance(LIB.load_asset(FINISHES['Plaster']),'HallWall',{
        'UseWorldXY':0.,'FinishColorContrast':.14,'FinishRoughnessContrast':.20,
        'FinishRoughnessMean':.83,'FinishNormalContrast':.21,'DirtMaskStrength':.027})
    edit=unreal.MaterialEditingLibrary
    edit.set_material_instance_vector_parameter_value(wall_finish,'FinishColorMean',unreal.LinearColor(.53,.55,.55,1))
    edit.update_material_instance(wall_finish)
    assert LIB.save_loaded_asset(wall_finish)
    for side in ('north','south'):
        parts=PARTS[side]
        component=mesh_actor(EDITOR.get_editor_world(),parts['name']).static_mesh_component
        slots=component.static_mesh.get_editor_property('static_materials')
        index,=[index for index,slot in enumerate(slots) if str(slot.material_slot_name)==parts['finish']]
        component.set_material(index,wall_finish)
    save_installed_map()


def finish_basement_cross_hall_wall():
    component=mesh_actor(EDITOR.get_editor_world(),PARTS['west']['name']).static_mesh_component
    plaster=LIB.load_asset(FINISHES['Plaster'])
    finish=room_finish_instance(plaster,'CrossHallWall',{
        'UseWorldXY':0.,'FinishColorContrast':.13,'FinishRoughnessMean':.82,'FinishNormalContrast':.15,
        'FinishRoughnessContrast':.12,'DirtMaskStrength':.022})
    edit=unreal.MaterialEditingLibrary
    edit.set_material_instance_vector_parameter_value(finish,'FinishColorMean',unreal.LinearColor(.49,.505,.49,1))
    edit.update_material_instance(finish)
    assert LIB.save_loaded_asset(finish)
    assert component.get_num_materials()==1
    component.set_material(0,finish)
    save_installed_map()


def finish_basement_wall_zone(zone=None):
    side={'SPA':'north','CHANGE':'north','WELL_STORE':'north','PLANT':'east','SEC':'east',
          'WORK':'north','STORE':'north','B_HALL':'west','B_SPINE':'east'}.get(ROOM,'south')
    name=PARTS[side]['name']
    component=mesh_actor(EDITOR.get_editor_world(),name).static_mesh_component
    mesh=component.static_mesh
    original=mesh.get_bounding_box()
    prior={str(slot.material_slot_name):component.get_material(i)
           for i,slot in enumerate(mesh.get_editor_property('static_materials'))}
    plaster=LIB.load_asset(FINISHES['Plaster'])
    values={'UseWorldXY':0.,'FinishColorContrast':.34,'FinishRoughnessMean':.78,
            'FinishRoughnessContrast':.28,'FinishNormalContrast':.29,'DirtMaskStrength':.055}
    finish=room_finish_instance(plaster,'RetainingWall',values)
    editing=unreal.MaterialEditingLibrary
    editing.set_material_instance_vector_parameter_value(finish,'FinishColorMean',
                                                          unreal.LinearColor(*BASEMENT_WALL_COLORS[ROOM],1))
    editing.update_material_instance(finish)
    assert LIB.save_loaded_asset(finish)
    mesh=import_mesh(name,'/Game/EchoProtocol/Mansion/Basement')
    assert mesh==component.static_mesh
    bounds=mesh.get_bounding_box()
    assert (bounds.min-original.min).length()<.1 and (bounds.max-original.max).length()<.1
    selected='PlanWall_'+(zone or ROOM)
    slots=mesh.get_editor_property('static_materials')
    assert any(str(slot.material_slot_name)==selected for slot in slots)
    for index,slot in enumerate(slots):
        label=str(slot.material_slot_name)
        material=finish if label==selected else prior[label]
        mesh.set_material(index,material)
        component.set_material(index,material)
    assert LIB.save_loaded_asset(mesh)
    save_installed_map()


def suite_floor_receipt():
    return ROOT/f'SourceArt/MansionAnterooms/suite_{SUITE_FLOOR_ROOMS[ROOM]}_floor_zones.json'


def finish_suite_floor_zone():
    receipt=json.loads(suite_floor_receipt().read_text(encoding='utf-8'))
    selected='PlanFloor_'+ROOM
    tile=ROOM.endswith('_BATH') or ROOM=='LAUNDRY'
    base=LIB.load_asset(FINISHES['Pavers' if ROOM=='TER_F' else 'Tile' if tile else 'Oak'])
    finish=room_finish_instance(base,'Floor',{
        'UseWorldXY':1.,'FinishColorContrast':.62,'FinishNormalContrast':.52,
        'FinishRoughnessContrast':.25,'FinishRoughnessMean':.77 if tile else .86,
    })
    if not tile and ROOM!='TER_F':
        editing=unreal.MaterialEditingLibrary
        editing.set_material_instance_vector_parameter_value(
            finish,'FinishColorMean',unreal.LinearColor(.26,.175,.112,1))
        editing.update_material_instance(finish)
        assert LIB.save_loaded_asset(finish)
    for name,deck in receipt['decks'].items():
        if ROOM not in deck['areas_m2']:continue
        actor=mesh_actor(EDITOR.get_editor_world(),name)
        before=actor.static_mesh_component.static_mesh.get_bounding_box()
        reimport_shared_structure({'name':name,'folder':deck['folder']},{selected:finish})
        after=actor.static_mesh_component.static_mesh.get_bounding_box()
        assert (after.min-before.min).length()<.05 and (after.max-before.max).length()<.05,name
    save_installed_map()


def finish_basement_floor_zone():
    actor=mesh_actor(EDITOR.get_editor_world(),PARTS['floor']['name'])
    component=actor.static_mesh_component
    floor=component.static_mesh
    original=floor.get_bounding_box()
    prior={str(slot.material_slot_name):component.get_material(i)
           for i,slot in enumerate(floor.get_editor_property('static_materials'))}
    concrete=LIB.load_asset('/Game/Assets/PolyHaven/MansionFinishes/Pilot/smooth_concrete_floor/MI_PilotConcrete')
    finish_type,contrast,normal,mean=BASEMENT_SCAN_FLOORS[ROOM]
    if finish_type=='Carpet':
        base=cinema_carpet_material()
    elif finish_type=='Rubber':
        base=staged_polyhaven_surface('GymRubber')
    else:
        base=concrete if finish_type=='Concrete' else LIB.load_asset(FINISHES[finish_type])
    values={'FinishColorContrast':contrast,'FinishRoughnessContrast':.55,
            'FinishRoughnessMean':.72,'FinishNormalContrast':normal}
    if finish_type=='Carpet':
        values.update(UseWorldXY=0.,FinishRoughnessMean=.90,FinishRoughnessContrast=.35,DirtMaskStrength=.015)
    if finish_type=='Rubber':
        values.update(UseWorldXY=0.,FinishRoughnessMean=.86,FinishRoughnessContrast=.27,DirtMaskStrength=.025)
    if ROOM=='MASS':
        values.update(UseWorldXY=0.,FinishRoughnessMean=.68,FinishRoughnessContrast=.38,DirtMaskStrength=.021)
    if ROOM=='PLANT':
        values.update(FinishRoughnessMean=.84,FinishRoughnessContrast=.35,DirtMaskStrength=.06)
    if ROOM in ('SPA','CHANGE','WELL_STORE'):
        values.update(FinishRoughnessMean=.80,FinishRoughnessContrast=.3)
    finish=room_finish_instance(base,'Floor',values)
    editing=unreal.MaterialEditingLibrary
    editing.set_material_instance_vector_parameter_value(finish,'FinishColorMean',unreal.LinearColor(*mean,1))
    editing.update_material_instance(finish)
    assert LIB.save_loaded_asset(finish)

    floor=import_mesh(floor.get_name(),'/Game/EchoProtocol/Mansion/Basement')
    assert floor==component.static_mesh
    bounds=floor.get_bounding_box()
    assert (bounds.min-original.min).length()<.1 and (bounds.max-original.max).length()<.1
    selected='PlanFloor_'+ROOM
    slots=floor.get_editor_property('static_materials')
    assert any(str(slot.material_slot_name)==selected for slot in slots)
    for index,slot in enumerate(slots):
        label=str(slot.material_slot_name)
        floor.set_material(index,concrete)
        component.set_material(index,finish if label==selected else prior.get(label) or concrete)
    assert LIB.save_loaded_asset(floor)
    save_installed_map()


def fit_pool_basin():
    world=EDITOR.get_editor_world()
    name=PARTS['floor']['name']
    foundation=mesh_actor(world,name).static_mesh_component.static_mesh
    bounds=foundation.get_bounding_box()
    reimport_shared_structure(dict(name=name,folder='Basement'))
    updated=foundation.get_bounding_box()
    assert (updated.min-bounds.min).length()<.1 and (updated.max-bounds.max).length()<.1
    part=pool_shell(DESCRIPTION['floor'])
    install_part(part,'basin')
    basin=mesh_actor(world,POOL_SHELL_NAME)
    tile=LIB.load_asset(FINISHES['Tile'])
    material=room_finish_instance(tile,'BasinTile',{'UseWorldXY':0.,'FinishColorContrast':.59,
        'FinishNormalContrast':.4,'FinishRoughnessMean':.61,'FinishRoughnessContrast':.3,'DirtMaskStrength':.022})
    editor=unreal.MaterialEditingLibrary
    editor.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(.24,.385,.435,1))
    editor.update_material_instance(material)
    assert LIB.save_loaded_asset(material)
    basin.static_mesh_component.set_material(0,material)
    save_installed_map()


def fit_pool_water():
    from mansion_pool_water_unreal import FOLDER, create_water_material

    material=create_water_material()
    mesh=import_mesh(POOL_WATER_NAME,FOLDER)
    mesh.set_material(0,material)
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/IndoorPool')
    LIB.set_metadata_tag(mesh,'AI_License','Project original fitted fluid surface')
    assert LIB.save_loaded_asset(mesh)
    tag='MansionRoom_SPA_water'
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    x,y=DESCRIPTION['room'][:2]
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,DESCRIPTION['floor']))
    actor.set_actor_label('Indoor pool water surface')
    actor.set_folder_path('Mansion/Anterooms/SPA/Pool')
    actor.tags=[tag]
    component=actor.static_mesh_component
    assert component.set_static_mesh(mesh)
    component.set_collision_profile_name('NoCollision')
    component.set_editor_property('cast_shadow',False)
    save_installed_map()


POOL_LAMP_TAG='MansionPoolBasinLight'
POOL_LAMP_NAME='SM_Mansion_IndoorPoolLight'
POOL_LAMP_SITES=((669.65,2010),(669.65,2410))
POOL_LAMP_LEVEL=55


def fit_pool_basin_lights():
    from mansion_pool_water_unreal import FOLDER, create_water_material

    tools=unreal.AssetToolsHelpers.get_asset_tools()
    editor=unreal.MaterialEditingLibrary
    name='M_IndoorPoolDiffuser'
    path=f'{FOLDER}/{name}'
    lens=LIB.load_asset(path) if LIB.does_asset_exist(path) else tools.create_asset(
        name,FOLDER,unreal.Material,unreal.MaterialFactoryNew())
    editor.delete_all_material_expressions(lens)
    lens.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
    glow=editor.create_material_expression(lens,unreal.MaterialExpressionVectorParameter,-350,0)
    glow.set_editor_property('parameter_name','DiffuserColor')
    glow.set_editor_property('default_value',unreal.LinearColor(.43,.60,.78,1))
    assert editor.connect_material_property(glow,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    editor.recompile_material(lens)
    LIB.set_metadata_tag(lens,'AI_Source','Faultline/Mansion/IndoorPool')
    LIB.set_metadata_tag(lens,'AI_License','Project original light-emitting diffuser')
    assert LIB.save_loaded_asset(lens)
    # Reuse the installed surface instance as the submerged lamps are balanced.
    create_water_material()

    steel=room_finish_instance(LIB.load_asset(FINISHES['Metal']),'BasinLightSteel',{
        'UseWorldXY':0.,'FinishRoughnessMean':.31,'FinishRoughnessContrast':.1,'FinishColorContrast':.12,
        'FinishNormalContrast':.18,'Metallic':.92,'DirtMaskStrength':.012})
    mesh=import_mesh(POOL_LAMP_NAME,FOLDER)
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(index,steel if str(slot.material_slot_name)=='Steel' else lens)
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/IndoorPool')
    LIB.set_metadata_tag(mesh,'AI_License','Project original with CC0-1.0 Poly Haven steel')
    assert LIB.save_loaded_asset(mesh)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(POOL_LAMP_TAG):assert ACTORS.destroy_actor(actor)
    z=DESCRIPTION['floor']-POOL_LAMP_LEVEL
    for index,(x,y) in enumerate(POOL_LAMP_SITES,1):
        tag=f'{POOL_LAMP_TAG}_{index}'
        fixture=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,z),unreal.Rotator(yaw=180))
        fixture.set_actor_label(f'Indoor pool recessed lamp {index}')
        fixture.tags=[POOL_LAMP_TAG,tag]
        shape=fixture.static_mesh_component
        assert shape.set_static_mesh(mesh)
        shape.set_collision_profile_name('BlockAll')
        shape.set_editor_property('emissive_light_source',True)
        light=ACTORS.spawn_actor_from_class(unreal.SpotLight,V(x-4,y,z),unreal.Rotator(pitch=-23,yaw=180))
        light.set_actor_label(f'Indoor pool underwater light {index}')
        light.tags=[POOL_LAMP_TAG,tag]
        component=light.get_component_by_class(unreal.SpotLightComponent)
        for key,value in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity_units=unreal.LightUnits.LUMENS,
                intensity=1240.,use_temperature=True,temperature=5500.,cast_shadows=True,
                attenuation_radius=585.,inner_cone_angle=15.,outer_cone_angle=59.,source_radius=5.5).items():
            component.set_editor_property(key,value)
        for actor in (fixture,light):actor.set_folder_path('Mansion/Anterooms/SPA/Pool/Lighting')
    save_installed_map()


def cinema_carpet_material():
    channels={suffix:ROOT/'SourceArt/AmbientCG/Carpet001'/f'Carpet001_2K-JPG_{label}.jpg'
              for suffix,label in (('D','Color'),('N','NormalDX'),('R','Roughness'))}
    return sourced_material('/Game/Assets/AmbientCG/MansionFinishes/Carpet001','Carpet001',
                            'https://ambientcg.com/view?id=Carpet001',.6,channels)


def sourced_material(folder,identity,source,metres,channels):
    package=f'{folder}/MI_{identity}'
    importer=unreal.AssetToolsHelpers.get_asset_tools()
    editor=unreal.MaterialEditingLibrary
    material=LIB.load_asset(package) if LIB.does_asset_exist(package) else importer.create_asset(
        f'MI_{identity}',folder,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    editor.set_material_instance_parent(material,LIB.load_asset('/Game/Assets/Surfaces/M_Surface_Master'))
    editor.update_material_instance(material)
    for suffix,input_name,srgb,compression in (
        ('D','BaseColor',True,unreal.TextureCompressionSettings.TC_DEFAULT),
        ('N','NormalMap',False,unreal.TextureCompressionSettings.TC_NORMALMAP),
        ('R','RoughnessMap',False,unreal.TextureCompressionSettings.TC_MASKS),
    ):
        texture_name=f'T_{identity}_{suffix}'
        path=f'{folder}/{texture_name}'
        if not LIB.does_asset_exist(path):
            task=unreal.AssetImportTask()
            task.filename=str(channels[suffix])
            task.destination_path=folder
            task.destination_name=texture_name
            task.automated=True
            importer.import_asset_tasks([task])
        texture=LIB.load_asset(path)
        assert texture,channels[suffix]
        texture.set_editor_property('compression_settings',compression)
        texture.set_editor_property('flip_green_channel',False)
        texture.set_editor_property('srgb',srgb)
        LIB.set_metadata_tag(texture,'AI_Source',source)
        LIB.set_metadata_tag(texture,'AI_License','CC0-1.0')
        assert LIB.save_loaded_asset(texture)
        editor.set_material_instance_texture_parameter_value(material,input_name,texture)
        if suffix=='D':editor.set_material_instance_texture_parameter_value(material,'SecondaryColor',texture)
    editor.set_material_instance_scalar_parameter_value(material,'RealSizeMeters',metres)
    editor.set_material_instance_scalar_parameter_value(material,'UseWorldXY',0.)
    editor.update_material_instance(material)
    LIB.set_metadata_tag(material,'AI_Source',source)
    LIB.set_metadata_tag(material,'AI_License','CC0-1.0')
    LIB.set_metadata_tag(material,'AI_Desc','2K color, DirectX normal and roughness at the source weave scale')
    assert LIB.save_loaded_asset(material)
    return material


def source_strip_diffuser():
    fixture_root=STRIP.split('/StaticMeshes/')[0]
    material_root=f'{fixture_root}/Materials'
    path=f'{material_root}/M_MonitoringFluorescentDiffuser'
    provider='https://polyhaven.com/a/mounted_fluorescent_lights'
    if LIB.does_asset_exist(path):
        diffuser=LIB.load_asset(path)
        assert LIB.get_metadata_tag(diffuser,'AI_Source')==provider
        return diffuser
    original=f'{material_root}/M_Echo_mounted_fluorescent_lights_glass'
    diffuser=LIB.duplicate_asset(original,path)
    assert diffuser and isinstance(diffuser,unreal.Material)
    tex=LIB.load_asset(f'{fixture_root}/Textures/mounted_fluorescent_lights_emission')
    assert tex and isinstance(tex,unreal.Texture)
    editor=unreal.MaterialEditingLibrary
    mask=editor.create_material_expression(diffuser,unreal.MaterialExpressionTextureSample,-470,420)
    mask.set_editor_property('texture',tex)
    brightness=editor.create_material_expression(diffuser,unreal.MaterialExpressionMultiply,-220,420)
    brightness.set_editor_property('const_b',.7)
    assert editor.connect_material_expressions(mask,'RGB',brightness,'A')
    assert editor.connect_material_property(brightness,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    editor.recompile_material(diffuser)
    LIB.set_metadata_tag(diffuser,'AI_Source',provider)
    LIB.set_metadata_tag(diffuser,'AI_License','CC0-1.0')
    assert LIB.save_loaded_asset(diffuser)
    return diffuser


def finish_lighting():
    tuned_marker=TASK_LIGHT_TAG.get(ROOM) if STEP in ('lightcheck','cardio') else None
    lumens,kelvin,sites,path,span,depth=lighting_spec(bool(tuned_marker))
    mesh=LIB.load_asset(path)
    assert isinstance(mesh,unreal.StaticMesh) and LIB.get_metadata_tag(mesh,'AI_License')=='CC0-1.0'
    diffuser=source_strip_diffuser() if ROOM in TUNED_STRIP_ROOMS and tuned_marker else None
    tag='MansionRoomLamp_'+ROOM
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    task_angles=TASK_LIGHT_AIM.get(ROOM) if STEP in ('lightcheck','cardio') else None
    for index,(x,y) in enumerate(sites,1):
        bounds=mesh.get_bounding_box()
        center=(bounds.max+bounds.min)*.5
        mount,intensity,radius=light_mount_parameters(x,lumens,task_angles)
        z=mount-bounds.max.z
        across_hall=tuned_marker and ROOM in HALL_SWITCH_SITES
        offset_x,offset_y=(-center.y,center.x) if across_hall else (center.x,center.y)
        fixture=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x-offset_x,y-offset_y,z),
                                             unreal.Rotator(yaw=90 if across_hall else 0))
        fixture.set_actor_label(f'{DESCRIPTION["name"]} ceiling fixture {index}')
        fixture.set_folder_path(f'Mansion/Anterooms/{ROOM}/Lighting')
        fixture.tags=[tag,f'{tag}_{index}']
        assert fixture.static_mesh_component.set_static_mesh(mesh)
        fixture.static_mesh_component.set_collision_profile_name('BlockAll')
        if diffuser:
            glass_slot,=[i for i in range(fixture.static_mesh_component.get_num_materials())
                         if fixture.static_mesh_component.get_material(i).get_name().endswith('_glass')]
            fixture.static_mesh_component.set_material(glass_slot,diffuser)
        pitch,yaw=task_angles[index-1] if task_angles else (-90,90)
        angle=unreal.Rotator(pitch=pitch,yaw=yaw)
        light=ACTORS.spawn_actor_from_class(unreal.RectLight,V(x,y,z+bounds.min.z-1.),angle)
        light.set_actor_label(f'{DESCRIPTION["name"]} source {index}')
        light.set_folder_path(f'Mansion/Anterooms/{ROOM}/Lighting')
        light.tags=[tag,f'{tag}_{index}',*([tuned_marker] if tuned_marker else [])]
        component=light.get_component_by_class(unreal.RectLightComponent)
        for key,value in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity_units=unreal.LightUnits.LUMENS,
                              intensity=float(intensity),use_temperature=True,temperature=float(kelvin),cast_shadows=True,
                              source_width=span,source_height=depth,attenuation_radius=radius).items():
            component.set_editor_property(key,value)
    save_installed_map()


def service_stair_light_sites():
    return (
        ('First landing',V(2687,1354,-25),unreal.Rotator(),V(0,0,1),(-58,90),4600,'SM_Mansion_G_ServiceLanding'),
        ('Turning landing',V(2615,1830,-24),unreal.Rotator(pitch=-90,yaw=90),V(0,1,0),(-50,-90),3100,'SM_Mansion_B1_StairCore'),
        ('Upper flight',V(2420,1570,55),unreal.Rotator(pitch=90),V(-1,0,0),(-54,-25),2850,'SM_Mansion_B1_StairCore'),
    )


def light_basement_service_stair():
    mesh=LIB.load_asset(STRIP)
    assert LIB.get_metadata_tag(mesh,'AI_License')=='CC0-1.0'
    diffuser=source_strip_diffuser()
    bounds=mesh.get_bounding_box()
    center=(bounds.max+bounds.min)*.5
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(SERVICE_STAIR_LIGHT_TAG):assert ACTORS.destroy_actor(actor)
    for title,mount,rotation,normal,aim,lumens,_ in service_stair_light_sites():
        if normal.z:
            offset=V(center.x,center.y,bounds.max.z)
        elif normal.y:
            offset=V(-center.y,bounds.max.z,-center.x)
        else:
            offset=V(-bounds.max.z,center.y,center.x)
        fixture=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,mount-offset,rotation)
        fixture.set_actor_label(f'Basement stair {title} fixture')
        fixture.set_folder_path('Mansion/ServiceStair/BasementLights')
        fixture.tags=[SERVICE_STAIR_LIGHT_TAG, 'MansionStairFixture_'+title.replace(' ','')]
        component=fixture.static_mesh_component
        assert component.set_static_mesh(mesh)
        component.set_collision_profile_name('BlockAll')
        glass,=[i for i in range(component.get_num_materials()) if component.get_material(i).get_name().endswith('_glass')]
        component.set_material(glass,diffuser)
        pitch,yaw=aim
        source_pos=mount-normal*(bounds.max.z-bounds.min.z+1)
        source=ACTORS.spawn_actor_from_class(unreal.RectLight,source_pos,unreal.Rotator(pitch=pitch,yaw=yaw))
        source.tags=[SERVICE_STAIR_LIGHT_TAG,'MansionStairSource_'+title.replace(' ','')]
        source.set_actor_label(f'Basement stair {title} light')
        source.set_folder_path('Mansion/ServiceStair/BasementLights')
        light=source.get_component_by_class(unreal.RectLightComponent)
        for key,value in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity_units=unreal.LightUnits.LUMENS,
                              intensity=float(lumens),use_temperature=True,temperature=4250.,cast_shadows=True,
                              attenuation_radius=460.,source_width=82.,source_height=4.).items():
            light.set_editor_property(key,value)
    save_installed_map()


def fit_living_seats():
    assert ROOM=='LIVING'
    source=(ROOT/'AI/scripts/place_gallery_furniture.py').read_text(encoding='utf-8-sig')
    source=source[:source.index("if STAGE!='comparison':")]
    source=re.sub(r'^STAGE=.*$',"STAGE='living'",source,flags=re.M)
    tools={}
    exec(compile(source,'place_gallery_furniture.py','exec'),tools)
    tools['TAG']='MansionLivingSeats'
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag('MansionLivingSeats'):assert ACTORS.destroy_actor(actor)
    group=tools['group']
    furniture=[group('LivingSeatSouth',['modern_arm_chair_01_1k'],975,1790,0,
                     reason='Conversation seat facing its table near the west wall.'),
               group('LivingTable',['modern_coffee_table_01_1k'],975,1950,0,
                     reason='Shared table at reach between the two seats.'),
               group('LivingSeatNorth',['modern_arm_chair_01_1k'],975,1990,180,edge='south',
                     reason='Companion seat facing the table and the south chair.')]
    for _,actors in furniture:
        for actor in actors:actor.set_folder_path('Mansion/Anterooms/LIVING/Furniture')
    records=[record for record,_ in furniture]
    (ROOT/'AI/living_seating_layout.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


SPA_STORAGE_TAG='MansionSpaStorage'
SPA_STORAGE_IDS=('steel_frame_shelves_03','steel_frame_shelves_03_drawer_01',
                 'steel_frame_shelves_03_drawer_02','steel_frame_shelves_03_drawer_03')

PLANT_AIR_HANDLER_TAG='MansionBasementAirHandler'
PLANT_AIR_SITE=(3180,1590)
ROOF_AIR_HANDLER_TAG='MansionRoofAirHandler'
ROOF_AIR_SITE=(3515,1620)
PLANT_DUCT_ROOT='/Game/Assets/PolyHaven/Props/modular_airduct_rectangular_01/modular_airduct_rectangular_01_1k/StaticMeshes'
PLANT_EXTINGUISHER_TAG='MansionBasementPlantExtinguisher'
BACK_HALL_ALARM_TAG='MansionBackHallFireAlarm'
FLOOR_ALARM_SITES={
    'SERVICE':('A1',2550,1010,'south'),
    'F_SPINE':('A2',3170,1290,'north'),
    'PLANT_R':('A3',3215,1320,'south'),
}
FLOOR_ALARM_TAG='MansionFloorAlarm_'+ROOM
HALL_SWITCH_SITES={
    'B_HALL':('cable_lightswitch',915,1290,'Pool hall switch beside pool door'),
    'B_SPINE':('cable_lightswitch',2780,1290,'Service hall switch beside basement stairs'),
    'SERVICE':('cable_lightswitch',3150,1290,'Staff corridor switch near garage and mudroom'),
    'SCULL':('cable_lightswitch',2820,2290,'Staff kitchen switch beside the prep area'),
    'F_BACK':('cable_lightswitch',2940,2800,'Switch at the north end of the service gallery'),
    'F_SPINE':('cable_lightswitch',3460,1290,'Bedroom and service hall switch beside the vestibule'),
}
HALL_SWITCH_TAG='MansionBasementHallSwitch'
MONITORING_RACK_TAG='MansionMonitoringRack'
MONITORING_RACK_SITE=(3550,1975)
MEDIA_RACK_TAG='MansionMediaEquipmentRack'
MEDIA_RACK_SITE=(2035,455)
MONITORING_DESK_TAG='MansionMonitoringDesk'
MONITORING_DISPLAY_TAG='MansionMonitoringDisplay'
MONITORING_DISPLAY_SITE=(3178,1935)
WORKSHOP_BENCH_TAG='MansionWorkshopBench'
WORKSHOP_CHEST_TAG='MansionWorkshopToolChest'
WORKSHOP_CHEST_SITE=(2456,2530)
WORKSHOP_BENCH_ID='metal_office_desk'
WORKSHOP_BENCH_PARTS=(WORKSHOP_BENCH_ID,*(f'{WORKSHOP_BENCH_ID}_drawer_{i:02d}' for i in range(1,7)),
                      *(f'{WORKSHOP_BENCH_ID}_tray_{i:02d}' for i in range(1,3)))
STORE_SHELF_TAG='MansionSecureStoreShelf'
STORE_CRATE_TAG='MansionSecureStoreCrate'
STORE_SHELF_ID='steel_frame_shelves_01_1k'
STORE_SHELF_SITES=((3250,2394),(3410,2394))
STORE_CRATE_HEIGHT=13.396
SERVICE_SHELVES={
    'PANTRY':(90,((3160,2470),(3160,2660))),
    'UTILITY':(-90,((3242,2535),(3242,2700))),
    'CLEAN':(-90,((2446,2490),(2446,2670))),
}
SERVICE_CRATE_ID='plastic_crate_01_1k'
SERVICE_SHELF_ITEM_HEIGHT={'long_life_food':114.6,'plastic_crate_01':STORE_CRATE_HEIGHT}
SERVICE_SCAN_PROPS={
    'GARAGE':{
        'primarything':('covered_car',0,((2610,490),),'The western bay stores a car under its dust cover.'),
        'smallthings':('tool_cart',0,((3440,758),),'The tool cart stands at the side of the car bays for maintenance.'),
    },
    'MUD':{'smallthings':('rubber_boots',90,((3568,1630),),'The boots are stored under the seat along the window wall.')},
    'SCULL':{'primarything':('electric_stove',180,((2740,2257),),
                           'The stove faces the work aisle between the north doorways.')},
    'PANTRY':{'smallthings':('long_life_food',90,SERVICE_SHELVES['PANTRY'][1],
                            'Staples sit at a reachable height on the pantry shelving.')},
    'UTILITY':{'smallthings':('plastic_crate_01',-90,SERVICE_SHELVES['UTILITY'][1],
                             'Plastic crates store maintenance supplies on the lower shelves.')},
    'CLEAN':{'smallthings':('plastic_crate_01',-90,SERVICE_SHELVES['CLEAN'][1],
                           'Laundry and cleaning supplies belong on the bottom shelf in the housekeeping room.')},
}
SERVICE_FOOT_SITES={
    'covered_car':((-67.24,-129.94),(-68.24,128.06),(74.76,-129.94),(75.76,128.06)),
    'tool_cart':((-46,-28),(-53,28),(52,-28),(48,28)),
    'rubber_boots':((-40,0),(-20,0),(20,0),(40,0)),
    'long_life_food':((-21,0),(-7,0),(6,0),(18,0)),
    'electric_stove':((-20,24),(-20,-21),(20,24),(20,-21)),
}
MUDROOM_BENCH='MansionMudroomBench'
MUDROOM_BENCH_SITE=(3568,1630)


STAFF_SEATING_TAG='MansionStaffSeating'
STAFF_TABLETOP_TAG='MansionStaffTabletop'
STAFF_CUPBOARD_TAG='MansionStaffCupboard'
CLOSED_CUPBOARD_IDS=('modern_wooden_cabinet_body','modern_wooden_cabinet_door_l','modern_wooden_cabinet_door_r')
STAFF_LOCKERS_TAG='MansionStaffLockersStorage'
STAFF_LOCKERS_BASKET_TAG='MansionStaffLockersBasket'
STAFF_LOCKERS_SITE=(3184,2289.96)
COAT_FURNITURE_TAG='MansionCoatRoomFurniture'
COAT_BASKET_TAG='MansionCoatRoomBasket'
LIBRARY_SHELF_TAG='MansionLibraryShelves'
LIBRARY_BOOK_TAG='MansionLibraryBooks'
LIBRARY_WINDOW_TAG='MansionLibraryWindow'
LIBRARY_JAMB_TAG='MansionLibraryWindowJamb'
LIBRARY_JAMB_NAME='SM_Mansion_LibraryWindowTrim'
SOUTH_GLAZING={
    'LIB':(LIBRARY_WINDOW_TAG,LIBRARY_JAMB_TAG,2),
    'B_BED':('MansionSuiteBWindow','MansionSuiteBWindowJamb',1),
    'C_BED':('MansionSuiteCWindow','MansionSuiteCWindowJamb',2),
}
UPPER_PRIVACY_GLAZING={
    'A_BATH':('west',SUITE_A_BATH_GLAZING,0,1,0,0),
    'B_BATH':('south','MansionSuiteBBathWindow',0,1,-10,90),
    'C_BATH':('east','MansionSuiteCBathWindow',3600,-1,-10,180),
    'D_BATH':('north','MansionSuiteDBathWindow',2800,-1,-10,-90),
    'SAFE_HALL':('east','MansionControlledVestibuleWindow',3600,-1,-10,180),
}
SERVICE_EAST_GLAZING=('MUD','LOCKERS','UTILITY','M_DRESS')
LIBRARY_SEATING_TAG='MansionLibrarySeating'
READING_ROOMS={
    'LIB':(LIBRARY_SEATING_TAG,'library_reading_layout.json',169,(1850,2000,2150),232),
    'B_BED':('MansionSuiteBReading','suite_b_reading_layout.json',116,(1715,1840,1965),181),
}
LIBRARY_SHELF_SITES=((2364,285),(2364,470),(2364,655))
MEDIA_EQUIPMENT_TAG='MansionMediaEquipment'
MEDIA_ACCESSORIES_TAG='MansionMediaAccessories'
WINE_FURNITURE_TAG='MansionWineFurniture'
WINE_BOTTLES_TAG='MansionWineBottles'
LINEN_STORAGE_TAG='MansionLinenStorage'
LINEN_BASKETS_TAG='MansionLinenBaskets'
WASHROOM_TAG={
    'WC_B':'MansionStaffWashroom','WC_G':'MansionPowderRoom','G_BATH':'MansionGuestBath',
    'A_BATH':'MansionSuiteABath','B_BATH':'MansionSuiteBBath','C_BATH':'MansionSuiteCBath',
    'D_BATH':'MansionSuiteDBath','M_BATH':'MansionMasterBath',
}.get(ROOM,'MansionBathroom_'+ROOM)
WASHROOM_SMALL_TAG=WASHROOM_TAG+'Accessories'
POWDER_WINDOW_TAG='MansionPowderRoomWindow'
POWDER_WINDOW_NAME='SM_Mansion_PowderRoomWindow'
WASHROOM_FITTINGS={
    'WC_B':(('Basin',3090.2,610,90),('Toilet',2930,400,0),('Mirror',3090.2,610,90)),
    'WC_G':(('Basin',290.2,849,90),('Toilet',84,710,0),('Mirror',290.2,849,90)),
    'G_BATH':(('Basin',390.2,2380,90),('Toilet',100,2210,0),('Mirror',390.2,2380,90)),
    'A_BATH':(('Basin',290.2,213,90),('Toilet',60,.2,0),('Mirror',290.2,213,90)),
    'B_BATH':(('Basin',2390.2,119,90),('Toilet',2172,.2,0),('Mirror',2390.2,119,90)),
    'C_BATH':(('Basin',3600.2,122,90),('Toilet',3272,.2,0),('Mirror',3600.2,122,90)),
    'D_BATH':(('Basin',490.2,2330,90),('Toilet',418,2110.2,0),('Mirror',490.2,2330,90)),
    'M_BATH':(('Basin',1885.2,1518,90),('Toilet',1664,1310.2,0),('Mirror',1885.2,1518,90)),
}.get(ROOM,())
VANITY_ROOMS=('G_BATH','A_BATH')
VANITY_TAG='MansionBasinVanity_'+ROOM
VANITY_MESH='SM_Mansion_BasinVanity'
WASHROOM_SMALL={
    'WC_B':(('SoapDispenser',3090.2,654,90,118,'east'),('PaperHolder',2991,399.8,0,67,'south')),
    'WC_G':(('SoapDispenser',290.2,893,90,118,'east'),('PaperHolder',143,709.8,0,67,'south')),
    'G_BATH':(('SoapDispenser',390.2,2424,90,118,'east'),('PaperHolder',47,2209.8,0,67,'south')),
    'A_BATH':(('SoapDispenser',290.2,257,90,118,'east'),('PaperHolder',110,-.2,0,67,'south')),
    'B_BATH':(('SoapDispenser',2390.2,163,90,118,'east'),('PaperHolder',2220,-.2,0,67,'south')),
    'C_BATH':(('SoapDispenser',3600.2,166,90,118,'east'),('PaperHolder',3320,-.2,0,67,'south')),
    'D_BATH':(('SoapDispenser',490.2,2374,90,118,'east'),('PaperHolder',468,2109.8,0,67,'south')),
    'M_BATH':(('SoapDispenser',1885.2,1562,90,118,'east'),('PaperHolder',1715,1309.8,0,67,'south')),
}.get(ROOM,())
CINEMA_SEATING_TAG='MansionCinemaSeats'
CINEMA_TABLE_TAG='MansionCinemaControllerTable'
CINEMA_PROJECTOR_NAME='SM_Mansion_CinemaProjector'
CINEMA_PROJECTOR_TAG='MansionCinemaProjector'
CINEMA_PROJECTOR_SITE=(620,704)
CINEMA_REAR_SPILL='MansionCinemaRearFixtureSpill'
CINEMA_SPEAKER_TAG='MansionCinemaSurround'
CINEMA_SPEAKER_NAME='SM_Mansion_CinemaSurroundSpeaker'
CINEMA_SPEAKERS=(('South side',680,404,-90,(0,1)),('North side',680,986,90,(0,-1)),
                 ('Rear left',990,520,0,(-1,0)),('Rear right',990,802,0,(-1,0)))
CINEMA_WASH_NAME='SM_Mansion_CinemaCeilingWash'
CINEMA_WASH_TAG='MansionCinemaCeilingWash'
CINEMA_WASH_POINT=(615,400,254)
POOL_SEATING_TAG='MansionPoolLounger'
POOL_SEATING=((950,1965),(950,2185))
POOL_TOWEL_TAG='MansionPoolTowelStation'
CHANGING_FURNITURE_TAG='MansionChangingFurniture'
CHANGING_LINEN_TAG='MansionChangingLinen'
CHANGING_SHOWER_TAG='MansionChangingShower'
CHANGING_SHOWER_PARTS=(('Shower',1700,2705,90),('ShowerScreen',1700,2480,0),('ShowerDrain',1635,2705,0),
                      ('ShowerTile',1700,2480,0))
CHANGING_BENCH_FOLDER='/Game/Assets/PolyHaven/MansionChangingRoom/Bench'
CHANGING_BENCH_ORIGIN=(1300,2520)
GYM_WEIGHTS='MansionGymWeights'
GYM_STATIONS=(('FlatBench',1285,1745,46,20),('WeightRack',1150,1780,67,18))
GYM_HYDRATION='MansionGymHydration'
GYM_HYDRATION_SITE=(1635,1452)
GYM_MIRROR_NAME='SM_Mansion_GymTrainingMirror'
GYM_MIRROR_TAG='MansionGymTrainingMirror'
GYM_MIRROR_SITE=(1110,1750)
GYM_CARDIO_TAG='MansionGymTreadmill'
GYM_CARDIO_SITE=(1620,1830)
TREATMENT_TABLE_TAG='MansionSpaTreatmentTable'
TREATMENT_TABLE_SITE=(1888,1658)
TREATMENT_LINEN_TAG='MansionSpaTreatmentLinen'
TREATMENT_LINEN_SITES=((-58.,79.6),(44.6,31.25))
SPA_STORE_LINEN='MansionSpaStoreLinen'
SPA_STORE_LINEN_SITES=((2204,2148,-184.71),(2280,2148,-228.25),(2330,2148,-228.25))


def fit_staff_washroom():
    plaster=LIB.load_asset(FINISHES['Plaster'])
    metal=LIB.load_asset(FINISHES['Metal'])
    materials={}
    for slot,base,color,roughness,metallic in (
        ('Ceramic',plaster,(.71,.73,.72),.24,0.),('Steel',metal,(.50,.53,.55),.27,1.),
        ('Reflective',metal,(.82,.84,.85),.085,1.),('Frame',metal,(.036,.040,.041),.41,1.),
    ):
        if ROOM!='WC_B':
            continue
        values={'UseWorldXY':0.,'FinishColorContrast':.09,'FinishRoughnessMean':roughness,
                'FinishRoughnessContrast':.08,'FinishNormalContrast':.035,'Metallic':metallic,'DirtMaskStrength':.015}
        materials[slot]=room_finish_instance(base,slot,values)
        editor=unreal.MaterialEditingLibrary
        editor.set_material_instance_vector_parameter_value(materials[slot],'FinishColorMean',unreal.LinearColor(*color,1))
        editor.update_material_instance(materials[slot])
        assert LIB.save_loaded_asset(materials[slot])
    accessories=STEP=='smallthings'
    tag=WASHROOM_SMALL_TAG if accessories else WASHROOM_TAG
    placement_folder=f'Mansion/Anterooms/{ROOM}/Fixtures'
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):
            assert str(actor.get_folder_path())==placement_folder,actor.get_actor_label()
            assert ACTORS.destroy_actor(actor)
    for fitting,x,y,yaw,*_ in (WASHROOM_SMALL if accessories else WASHROOM_FITTINGS):
        name=f'SM_Mansion_Staff{fitting}'
        folder='/Game/EchoProtocol/Mansion/Anterooms'
        if ROOM!='WC_B':
            mesh=LIB.load_asset(f'{folder}/{name}')
            assert isinstance(mesh,unreal.StaticMesh),name
        else:
            mesh=import_mesh(name,folder)
            for index,slot in enumerate(mesh.get_editor_property('static_materials')):
                mesh.set_material(index,materials[str(slot.material_slot_name)])
            LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/Anterooms')
            LIB.set_metadata_tag(mesh,'AI_License','Project original; scan finishes by Poly Haven, CC0-1.0')
            LIB.set_metadata_tag(mesh,'AI_Desc',f'Original staff washroom {fitting.lower()}, measured at full scale with detailed fixtures and metre UVs')
            assert LIB.save_loaded_asset(mesh)
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,DESCRIPTION['floor']),unreal.Rotator(0,0,yaw))
        actor.set_actor_label(name if ROOM=='WC_B' else f'{DESCRIPTION["name"]} {fitting}')
        actor.set_folder_path(placement_folder)
        actor.tags=[tag]
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_bath_vanity():
    _,x,y,yaw=next(fitting for fitting in WASHROOM_FITTINGS if fitting[0]=='Basin')
    mesh=import_mesh(VANITY_MESH,'/Game/EchoProtocol/Mansion/Anterooms/Vanities')
    finishes={'Oak':'Oak','Stone':'Marble','Steel':'Metal'}
    materials=[]
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        name=str(slot.material_slot_name)
        base=LIB.load_asset(FINISHES[finishes[name]])
        finish=room_finish_instance(base,'Vanity'+name,{'UseWorldXY':0.,'FinishNormalContrast':.23,
            'FinishColorContrast':.38,'FinishRoughnessMean':.68 if name!='Steel' else .34})
        mesh.set_material(index,finish)
        materials.append(finish)
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/BathroomVanities')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; surface finishes by Poly Haven, CC0-1.0')
    LIB.set_metadata_tag(mesh,'AI_Desc','Wall-mounted vanity with a plumbing opening and two cupboard doors')
    assert LIB.save_loaded_asset(mesh)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(VANITY_TAG):assert ACTORS.destroy_actor(actor)
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,DESCRIPTION['floor']),unreal.Rotator(yaw=yaw))
    actor.tags=[VANITY_TAG]
    actor.set_actor_label(f'{DESCRIPTION["name"]} vanity')
    actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Fixtures')
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    for index,finish in enumerate(materials):actor.static_mesh_component.set_material(index,finish)
    save_installed_map()


def fit_powder_room_window():
    destination='/Game/EchoProtocol/Mansion/Anterooms/PowderRoom'
    edit=unreal.MaterialEditingLibrary
    materials={}
    for slot,color,roughness,metallic in (('Frame',(.13,.14,.144),.36,.78),('Gasket',(.045,.048,.05),.88,.0)):
        base=LIB.load_asset(FINISHES['Metal'])
        material=room_finish_instance(base,'Window'+slot,{'UseWorldXY':0.,'FinishColorContrast':.11,
            'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.16,'FinishNormalContrast':.08,
            'Metallic':metallic,'DirtMaskStrength':.014})
        edit.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*color,1))
        edit.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        materials[slot]=material
    name='MI_PowderRoomPrivacyGlass'
    path=f'{destination}/{name}'
    glass=LIB.load_asset(path) if LIB.does_asset_exist(path) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        name,destination,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    edit.set_material_instance_parent(glass,LIB.load_asset('/Game/EchoProtocol/Mansion/Pilot/M_PilotClearGlass'))
    for parameter,value in (('Opacity',.65),('Roughness',.60),('Specular',.42)):
        edit.set_material_instance_scalar_parameter_value(glass,parameter,value)
    edit.set_material_instance_vector_parameter_value(glass,'Tint',unreal.LinearColor(.51,.55,.57,1))
    edit.update_material_instance(glass)
    assert LIB.save_loaded_asset(glass)
    materials['Glass']=glass

    mesh=import_mesh(POWDER_WINDOW_NAME,destination)
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(index,materials[str(slot.material_slot_name)])
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/PowderRoom')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; Poly Haven Metal Plate 02, CC0-1.0')
    LIB.set_metadata_tag(mesh,'AI_Desc','Rebated aluminum frame and fitted high pane with modeled gaskets')
    assert LIB.save_loaded_asset(mesh)

    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(POWDER_WINDOW_TAG):assert ACTORS.destroy_actor(actor)
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(0,850,215))
    actor.tags=[POWDER_WINDOW_TAG]
    actor.set_actor_label('Guest powder room recessed window frame and pane')
    actor.set_folder_path('Mansion/Anterooms/WC_G/Glazing')
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_guest_bath_windows():
    part=PARTS['north']
    reimport_shared_structure(dict(name=part['name'],folder='Anterooms'))
    path=f'/Game/EchoProtocol/Mansion/Anterooms/PowderRoom/{POWDER_WINDOW_NAME}'
    mesh=LIB.load_asset(path)
    assert isinstance(mesh,unreal.StaticMesh)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(GUEST_BATH_WINDOW_TAG):assert ACTORS.destroy_actor(actor)
    for index,(a,_,b,c,_,d) in enumerate(part['cuts'],1):
        assert c-a==80 and d-b==80
        point=V((a+c)*.5,2800,(b+d)*.5)
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,point,unreal.Rotator(yaw=-90))
        actor.tags=[GUEST_BATH_WINDOW_TAG,f'{GUEST_BATH_WINDOW_TAG}_{index}']
        actor.set_actor_label(f'Guest bath recessed privacy window {index}')
        actor.set_folder_path('Mansion/Anterooms/G_BATH/Glazing')
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def upper_privacy_aperture():
    side,tag,face,inward,offset,yaw=UPPER_PRIVACY_GLAZING[ROOM]
    part=PARTS[side]
    (x0,y0,b,x1,y1,d),=part['cuts']
    across_x=side in ('east','west')
    a,c=(y0,y1) if across_x else (x0,x1)
    assert abs(c-a-80)<.01 and d-b==80

    def point(depth,along,height):
        depth=face+depth*inward
        return (depth,along,height) if across_x else (along,depth,height)

    return part,tag,point,(a,b,c,d),offset,yaw


def fit_upper_bath_window():
    part,tag,point,(a,b,c,d),offset,yaw=upper_privacy_aperture()
    if ROOM!='A_BATH':
        reimport_shared_structure(dict(name=part['name'],folder='Anterooms'))
    mesh=LIB.load_asset(f'/Game/EchoProtocol/Mansion/Anterooms/PowderRoom/{POWDER_WINDOW_NAME}')
    assert isinstance(mesh,unreal.StaticMesh)
    assert 'Poly Haven' in LIB.get_metadata_tag(mesh,'AI_License')
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    along,z=(a+c)*.5,(b+d)*.5
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*point(offset,along,z)),unreal.Rotator(yaw=yaw))
    actor.tags=[tag]
    actor.set_actor_label(f'{DESCRIPTION["name"]} recessed privacy window')
    actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Glazing')
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_service_east_window():
    part=PARTS['east']
    reimport_shared_structure(dict(name=part['name'],folder='Anterooms'))
    window=LIB.load_asset(SKYLIGHT_MESH)
    assert LIB.get_metadata_tag(window,'AI_Source')=='https://polyhaven.com/a/modular_urban_apartments_facade'
    assert LIB.get_metadata_tag(window,'AI_License')=='CC0-1.0'
    casing=LIB.load_asset(f'/Game/EchoProtocol/Mansion/Anterooms/Library/{LIBRARY_JAMB_NAME}')
    assert casing and 'Poly Haven' in LIB.get_metadata_tag(casing,'AI_License')
    bounds=window.get_bounding_box()
    center=(bounds.max+bounds.min)*.5
    _,a,b,_,c,d=part['cuts'][0]
    assert c-a==190 and d-b==220
    face=part['pieces'][0][0]
    station,height=(a+c)*.5,(b+d)*.5
    tag=f'MansionServiceEastWindow_{ROOM}'
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    for label,mesh,location,yaw in (
            ('window',window,V(face+20.1+center.y,station-center.x,b-5-bounds.min.z),90),
            ('casing',casing,V(face-1.35,station,height),180)):
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,location,unreal.Rotator(yaw=yaw))
        actor.tags=[tag]
        actor.set_actor_label(f'{DESCRIPTION["name"]} east {label}')
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Glazing')
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_room_shower():
    tag,parts=BATH_SHOWER_SITES[ROOM]
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    for suffix,x,y,yaw in parts:
        mesh=LIB.load_asset(f'/Game/EchoProtocol/Mansion/Anterooms/Changing/SM_Mansion_Changing{suffix}')
        assert isinstance(mesh,unreal.StaticMesh)
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,DESCRIPTION['floor']),unreal.Rotator(yaw=yaw))
        actor.tags=[tag]
        actor.set_actor_label(f'{DESCRIPTION["name"]} {suffix}')
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Fixtures')
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def bath_wet_wall_receipt():
    return ROOT/f'SourceArt/MansionAnterooms/wet_wall_{ROOM.lower()}.json'


def finish_bath_wet_wall():
    records=json.loads(bath_wet_wall_receipt().read_text(encoding='utf-8'))
    material=room_finish_instance(LIB.load_asset(FINISHES['Tile']),'WetWall',{
        'UseWorldXY':0.,'FinishColorContrast':.48,'FinishNormalContrast':.46,
        'FinishRoughnessMean':.67,'FinishRoughnessContrast':.28,'DirtMaskStrength':.035,
    })
    editor=unreal.MaterialEditingLibrary
    editor.set_material_instance_vector_parameter_value(
        material,'FinishColorMean',unreal.LinearColor(.29,.317,.306,1))
    editor.update_material_instance(material)
    assert LIB.save_loaded_asset(material)
    for record in records.values():
        name=record['mesh']
        mesh=mesh_actor(EDITOR.get_editor_world(),name).static_mesh_component.static_mesh
        before=mesh.get_bounding_box()
        reimport_shared_structure({'name':name,'folder':record.get('folder','Anterooms'),
                                   'slots':[*record['base_slots'],'WetWall']},
                                  {'WetWall':material})
        after=mesh.get_bounding_box()
        assert (before.min-after.min).length()<.05 and (before.max-after.max).length()<.05,name
    save_installed_map()


def staged_polyhaven_surface(identity):
    from hashlib import md5

    source=ROOT/'SourceArt/PolyHaven'/identity
    receipt=json.loads((source/'source.json').read_text(encoding='utf-8'))
    channels={}
    for item in receipt['maps']:
        image=source/item['path']
        assert md5(image.read_bytes()).hexdigest()==item['md5'],image
        channels[item['channel']]=image
    return sourced_material(f'/Game/Assets/PolyHaven/MansionFinishes/{identity}',identity,receipt['source'],
                            receipt['dimensions_mm'][0]/1000,channels)


def fit_pool_loungers():
    linen=staged_polyhaven_surface('PoolLinen')
    editor=unreal.MaterialEditingLibrary
    materials={}
    for name,base,color,roughness in (
        ('Timber',LIB.load_asset(FINISHES['Oak']),(.41,.29,.16),.51),
        ('Linen',linen,(.54,.50,.43),.87),
        ('Hardware',LIB.load_asset(FINISHES['Metal']),(.036,.037,.039),.48),
    ):
        finish=room_finish_instance(base,'Lounger'+name,{'UseWorldXY':0.,'FinishColorContrast':.22,
            'FinishNormalContrast':.62,'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.21,'DirtMaskStrength':.018})
        editor.set_material_instance_vector_parameter_value(finish,'FinishColorMean',unreal.LinearColor(*color,1))
        editor.update_material_instance(finish)
        assert LIB.save_loaded_asset(finish)
        materials[name]=finish
    mesh=import_mesh('SM_Mansion_IndoorPoolLounger','/Game/EchoProtocol/Mansion/Anterooms/Pool')
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(index,materials[str(slot.material_slot_name)])
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/IndoorPool')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; Poly Haven CC0-1.0 surface finishes')
    assert LIB.save_loaded_asset(mesh)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(POOL_SEATING_TAG):assert ACTORS.destroy_actor(actor)
    for index,(x,y) in enumerate(POOL_SEATING,1):
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,DESCRIPTION['floor']),unreal.Rotator(yaw=90))
        actor.set_actor_label(f'Indoor pool lounger {index}')
        actor.set_folder_path('Mansion/Anterooms/SPA/DrySeating')
        actor.tags=[POOL_SEATING_TAG]
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_pool_towel_station():
    group=fitted_asset_placement(POOL_TOWEL_TAG)
    table,tables=group('PoolTowelTable',['modern_coffee_table_01_1k'],971,2650,z=DESCRIPTION['floor'],
                       reason='Dry linen table by the path to the changing room.')
    top=table['maximum_cm'][2]
    _,baskets=group('PoolLinenBasket',['wicker_basket_01_1k'],971,2637,z=top,support='PoolTowelTable',
                   reason='Shallow basket for washcloths and small items near the changing room.')
    linen=LIB.load_asset('/Game/Assets/PolyHaven/MansionFinishes/PoolLinen/MI_PoolLinen')
    material=room_finish_instance(linen,'FoldedTowel',{'UseWorldXY':0.,'FinishColorContrast':.18,
        'FinishNormalContrast':.54,'FinishRoughnessMean':.93,'FinishRoughnessContrast':.12,'DirtMaskStrength':.012})
    editor=unreal.MaterialEditingLibrary
    editor.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(.76,.765,.71,1))
    editor.update_material_instance(material)
    assert LIB.save_loaded_asset(material)
    mesh=import_mesh('SM_Mansion_IndoorPoolTowels','/Game/EchoProtocol/Mansion/Anterooms/Pool')
    mesh.set_material(0,material)
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/IndoorPool')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; Poly Haven Rough Linen, CC0-1.0')
    assert LIB.save_loaded_asset(mesh)
    towels=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(971,2563,top),unreal.Rotator(yaw=-10))
    towels.set_actor_label('Pool fresh towels')
    towels.tags=[POOL_TOWEL_TAG,'GalleryGroup_PoolFreshTowels']
    assert towels.static_mesh_component.set_static_mesh(mesh)
    towels.static_mesh_component.set_collision_profile_name('BlockAll')
    for actor in (*tables,*baskets,towels):actor.set_folder_path('Mansion/Anterooms/SPA/Towels')
    save_installed_map()


def fit_changing_room_furniture():
    group=fitted_asset_placement(CHANGING_FURNITURE_TAG)
    floor=DESCRIPTION['floor']
    cabinet,actors=group('ChangingTowelCupboard',[
        'modern_wooden_cabinet_body','modern_wooden_cabinet_door_l','modern_wooden_cabinet_door_r',
    ],1325,2775,yaw=180,z=floor,reason='Closed clean linen storage with its doors facing the changing aisle.')
    for actor in actors:actor.set_folder_path('Mansion/Anterooms/CHANGE/DryFurniture')
    (ROOT/'AI/changing_towel_cupboard.json').write_text(json.dumps(cabinet,indent=2)+'\n',encoding='utf-8')

    listed=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
    x,y=CHANGING_BENCH_ORIGIN
    leg_top=None
    for key,label,sites in (('legs_single','Support',((x-72,floor),(x+72,floor))),
                            ('seat_bench','Seat',((x,floor+45),))):
        item,=[asset for asset in listed if asset['id']==f'modular_street_seating/{key}']
        assert item['source']=='https://polyhaven.com/a/modular_street_seating' and item['license']=='CC0-1.0'
        original=LIB.load_asset(item['path'])
        dest=f'{CHANGING_BENCH_FOLDER}/SM_ChangingBench{label}'
        mesh=LIB.load_asset(dest) if LIB.does_asset_exist(dest) else LIB.duplicate_asset(item['path'],dest)
        assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12,mesh
        bounds=mesh.get_bounding_box()
        actual=bounds.max-bounds.min
        assert (actual-V(*item['size_cm'])).length()<.1,actual
        if label=='Support':leg_top=actual.z
        if label=='Seat':assert abs(leg_top-45)<.1
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
            unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        for index,slot in enumerate(original.get_editor_property('static_materials')):
            source=slot.material_interface
            assert source and LIB.get_metadata_tag(source,'AI_Source')==item['source'],source
            path=f'{CHANGING_BENCH_FOLDER}/{source.get_name()}'
            material=LIB.load_asset(path) if LIB.does_asset_exist(path) else LIB.duplicate_asset(source.get_path_name(),path)
            LIB.set_metadata_tag(material,'AI_Source',item['source'])
            LIB.set_metadata_tag(material,'AI_License',item['license'])
            assert LIB.save_loaded_asset(material)
            mesh.set_material(index,material)
        LIB.set_metadata_tag(mesh,'AI_Source',item['source'])
        LIB.set_metadata_tag(mesh,'AI_License',item['license'])
        assert LIB.save_loaded_asset(mesh)
        center=(bounds.max+bounds.min)*.5
        for index,(cx,foot) in enumerate(sites,1):
            actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(cx-center.x,y-center.y,foot-bounds.min.z))
            actor.set_actor_label(f'Changing room bench {label.lower()} {index}')
            actor.set_folder_path('Mansion/Anterooms/CHANGE/DryFurniture')
            actor.tags=[CHANGING_FURNITURE_TAG,f'MansionChangingBench{label}']
            assert actor.static_mesh_component.set_static_mesh(mesh)
            actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_changing_room_linen():
    group=fitted_asset_placement(CHANGING_LINEN_TAG)
    cabinet,=[actor for actor in ACTORS.get_all_level_actors()
              if actor.actor_has_tag('GalleryGroup_ChangingTowelCupboard')
              and part_name(actor)=='modern_wooden_cabinet_body']
    center,half=cabinet.get_actor_bounds(False)
    top=center.z+half.z
    _,baskets=group('ChangingLinenBasket',['wicker_basket_01_1k'],1373,2763,z=top,
                    support='ChangingTowelCupboard',reason='Spare washcloth basket on the dry cupboard.')
    mesh=LIB.load_asset('/Game/EchoProtocol/Mansion/Anterooms/Pool/SM_Mansion_IndoorPoolTowels')
    assert isinstance(mesh,unreal.StaticMesh)
    towels=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(1297,2748,top),unreal.Rotator(yaw=-8))
    towels.set_actor_label('Changing room fresh towels')
    towels.tags=[CHANGING_LINEN_TAG,'GalleryGroup_ChangingFreshTowels']
    assert towels.static_mesh_component.set_static_mesh(mesh)
    towels.static_mesh_component.set_collision_profile_name('BlockAll')
    for actor in (*baskets,towels):actor.set_folder_path('Mansion/Anterooms/CHANGE/Linen')
    save_installed_map()


def fit_changing_shower():
    floor=DESCRIPTION['floor']
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(CHANGING_SHOWER_TAG):assert ACTORS.destroy_actor(actor)
    metal=LIB.load_asset(FINISHES['Metal'])
    materials={'Glass':LIB.load_asset('/Game/EchoProtocol/Mansion/Pilot/M_PilotClearGlass')}
    editor=unreal.MaterialEditingLibrary
    tile=room_finish_instance(LIB.load_asset(FINISHES['Tile']),'ShowerTile',{'UseWorldXY':0.,
        'FinishColorContrast':.48,'FinishRoughnessMean':.48,'FinishRoughnessContrast':.12,
        'FinishNormalContrast':.32,'DirtMaskStrength':.035})
    editor.set_material_instance_vector_parameter_value(tile,'FinishColorMean',unreal.LinearColor(.36,.42,.42,1))
    editor.update_material_instance(tile)
    assert LIB.save_loaded_asset(tile)
    materials['Tile']=tile
    for slot,color,roughness,metallic in (('Steel',(.48,.52,.55),.28,1.),('Frame',(.039,.045,.048),.72,.0)):
        material=room_finish_instance(metal,'Shower'+slot,{'UseWorldXY':0.,'FinishColorContrast':.085,
            'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.09,'FinishNormalContrast':.04,
            'Metallic':metallic,'DirtMaskStrength':.015})
        editor.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*color,1))
        editor.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        materials[slot]=material
    for suffix,x,y,yaw in CHANGING_SHOWER_PARTS:
        name='SM_Mansion_Changing'+suffix
        mesh=import_mesh(name,'/Game/EchoProtocol/Mansion/Anterooms/Changing')
        for index,slot in enumerate(mesh.get_editor_property('static_materials')):
            material=materials[str(slot.material_slot_name)]
            assert material,slot.material_slot_name
            mesh.set_material(index,material)
        LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/Changing')
        LIB.set_metadata_tag(mesh,'AI_License','Project original; metal scan finish from Poly Haven, CC0-1.0')
        assert LIB.save_loaded_asset(mesh)
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,floor),unreal.Rotator(yaw=yaw))
        actor.set_actor_label(name)
        actor.set_folder_path('Mansion/Anterooms/CHANGE/Shower')
        actor.tags=[CHANGING_SHOWER_TAG]
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_gym_equipment():
    floor=DESCRIPTION['floor']
    edit=unreal.MaterialEditingLibrary
    metal=LIB.load_asset(FINISHES['Metal'])
    rubber=LIB.load_asset(FINISHES['Rubber'])
    materials={}
    finishes=(
        ('Steel',metal,(.155,.173,.176),.48,.76),('Chrome',metal,(.48,.50,.51),.28,1.),
        ('Rubber',rubber,(.094,.102,.101),.81,0.),('Padding',rubber,(.035,.045,.046),.72,0.),
    )
    if STEP=='cardio':finishes+= (('Display',metal,(.031,.037,.052),.15,.66),)
    for slot,base,color,roughness,metallic in finishes:
        material=room_finish_instance(base,'Weight'+slot,{'UseWorldXY':0.,'FinishColorContrast':.085,
            'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.16,'FinishNormalContrast':.055,
            'Metallic':metallic,'DirtMaskStrength':.025})
        edit.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*color,1))
        edit.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        materials[slot]=material
    cardio=STEP=='cardio'
    tag=GYM_CARDIO_TAG if cardio else GYM_WEIGHTS
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    stations=(('Treadmill',*GYM_CARDIO_SITE),) if cardio else GYM_STATIONS
    for label,x,y,*_ in stations:
        mesh=import_mesh('SM_Mansion_Gym'+label,'/Game/EchoProtocol/Mansion/Anterooms/Gym')
        for index,slot in enumerate(mesh.get_editor_property('static_materials')):
            mesh.set_material(index,materials[str(slot.material_slot_name)])
        LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/Gym')
        LIB.set_metadata_tag(mesh,'AI_License','Project original; Poly Haven Metal Plate 02 and Rubber Tiles, CC0-1.0')
        assert LIB.save_loaded_asset(mesh)
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,floor))
        actor.set_actor_label('Gym '+label)
        actor.set_folder_path('Mansion/Anterooms/GYM/'+('Cardio' if cardio else 'Weights'))
        actor.tags=[tag,f'{tag}_{label}']
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    if cardio:
        finish_lighting()
    else:
        save_installed_map()


def fit_gym_hydration():
    stool=import_fitted_prop('metal_stool_02','GymHydration','metal_stool_02/metal_stool_02.glb')
    bottle=import_fitted_prop('modified_thermos','GymHydration','modified_thermos/modified_thermos.glb')
    group=fitted_asset_placement(GYM_HYDRATION)
    floor=DESCRIPTION['floor']
    x,y=GYM_HYDRATION_SITE
    _,stands=group('GymBottleStand',[stool.get_name()],x,y,z=floor,edge='center',
                   reason='Small bottle stand by the entrance, outside the walking aisle.')
    stand,=stands
    world=EDITOR.get_editor_world()
    surface=scan(world,(x,y,floor+55),(x,y,floor+37))
    assert surface and surface[9]==stand,'Bottle needs the center of the stool seat'
    _,bottles=group('GymWaterBottle',[bottle.get_name()],x,y,z=surface[5].z,edge='center',yaw=18,
                     support='GymBottleStand',reason='Drinking water available by the gym entrance.')
    for actor in (*stands,*bottles):actor.set_folder_path('Mansion/Anterooms/GYM/Accessories')
    save_installed_map()


def fit_gym_mirror():
    metal=LIB.load_asset(FINISHES['Metal'])
    materials={}
    edit=unreal.MaterialEditingLibrary
    for slot,color,roughness,normal in (('Reflective',(.82,.84,.85),.026,0.),('Frame',(.46,.49,.50),.36,.045)):
        values={'UseWorldXY':0.,'FinishColorContrast':.035,'FinishNormalContrast':normal,
                'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.025,'Metallic':1.,'DirtMaskStrength':.012}
        material=room_finish_instance(metal,'GymMirror'+slot,values)
        edit.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*color,1))
        edit.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        materials[slot]=material
    mesh=import_mesh(GYM_MIRROR_NAME,'/Game/EchoProtocol/Mansion/Anterooms/Gym')
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(index,materials[str(slot.material_slot_name)])
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/Gym')
    LIB.set_metadata_tag(mesh,'AI_License','Project original mirror; uses Poly Haven Metal Plate 02, CC0-1.0')
    assert LIB.save_loaded_asset(mesh)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(GYM_MIRROR_TAG):assert ACTORS.destroy_actor(actor)
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*GYM_MIRROR_SITE,DESCRIPTION['floor']))
    actor.set_actor_label('Gym wall training mirror')
    actor.set_folder_path('Mansion/Anterooms/GYM/Weights')
    actor.tags=[GYM_MIRROR_TAG]
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_treatment_table():
    metal=LIB.load_asset(FINISHES['Metal'])
    oak=LIB.load_asset(FINISHES['Oak'])
    linen=LIB.load_asset('/Game/Assets/PolyHaven/MansionFinishes/PoolLinen/MI_PoolLinen')
    edit=unreal.MaterialEditingLibrary
    finishes={}
    for slot,base,color,roughness,metallic,normal in (
            ('Oak',oak,(.32,.222,.145),.54,0.,.44),('Linen',linen,(.72,.695,.621),.84,0.,.36),
            ('Chrome',metal,(.48,.493,.50),.25,1.,.05),('Rubber',metal,(.071,.071,.068),.84,0.,.04)):
        m=room_finish_instance(base,'Table'+slot,{'UseWorldXY':0.,'FinishColorContrast':.18,
            'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.13,'FinishNormalContrast':normal,
            'DirtMaskStrength':.018,'Metallic':metallic})
        edit.set_material_instance_vector_parameter_value(m,'FinishColorMean',unreal.LinearColor(*color,1))
        edit.update_material_instance(m)
        assert LIB.save_loaded_asset(m)
        finishes[slot]=m
    mesh=import_mesh('SM_Mansion_SpaTreatmentTable','/Game/EchoProtocol/Mansion/Anterooms/Treatment')
    for i,slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(i,finishes[str(slot.material_slot_name)])
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/Treatment')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; Poly Haven Oak Wood Planks, Rough Linen and Metal Plate 02, CC0-1.0')
    assert LIB.save_loaded_asset(mesh)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(TREATMENT_TABLE_TAG):assert ACTORS.destroy_actor(actor)
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*TREATMENT_TABLE_SITE,DESCRIPTION['floor']))
    actor.set_actor_label('Spa oak treatment table')
    actor.set_folder_path('Mansion/Anterooms/MASS/Equipment')
    actor.tags=[TREATMENT_TABLE_TAG]
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_treatment_linen():
    mesh=LIB.load_asset('/Game/EchoProtocol/Mansion/Anterooms/Pool/SM_Mansion_IndoorPoolTowels')
    assert mesh and mesh.get_num_triangles(0)>12
    x,y=TREATMENT_TABLE_SITE
    floor=DESCRIPTION['floor']
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(TREATMENT_LINEN_TAG):assert ACTORS.destroy_actor(actor)
    for index,(side,height) in enumerate(TREATMENT_LINEN_SITES,1):
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y+side,floor+height),unreal.Rotator(yaw=4*index))
        actor.set_actor_label(f'Treatment table clean towels {index}')
        actor.set_folder_path('Mansion/Anterooms/MASS/Linen')
        actor.tags=[TREATMENT_LINEN_TAG,f'{TREATMENT_LINEN_TAG}_{index}']
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_plant_air_handler():
    source=LIB.load_asset(FINISHES['Metal'])
    edit=unreal.MaterialEditingLibrary
    finishes={}
    for slot,color,roughness,metallic in (
            ('Paint',(.36,.40,.409),.61,0.),('Frame',(.26,.28,.295),.42,.76),
            ('Rubber',(.037,.039,.041),.91,0.),('Display',(.058,.093,.102),.33,0.)):
        material=room_finish_instance(source,'AirHandler'+slot,{'UseWorldXY':0.,'FinishColorContrast':.22,
            'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.17,'FinishNormalContrast':.16,
            'DirtMaskStrength':.026,'Metallic':metallic})
        edit.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*color,1))
        edit.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        finishes[slot]=material
    cabinet=import_mesh('SM_Mansion_BasementAirHandler','/Game/EchoProtocol/Mansion/Anterooms/Plant')
    for index,slot in enumerate(cabinet.get_editor_property('static_materials')):
        cabinet.set_material(index,finishes[str(slot.material_slot_name)])
    LIB.set_metadata_tag(cabinet,'AI_Source','Faultline/Mansion/MechanicalPlant')
    LIB.set_metadata_tag(cabinet,'AI_License','Project original; surface by Poly Haven, CC0-1.0')
    assert LIB.save_loaded_asset(cabinet)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(PLANT_AIR_HANDLER_TAG):assert ACTORS.destroy_actor(actor)

    def install(mesh,label,level,rotation):
        x,y=PLANT_AIR_SITE
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,level),rotation)
        actor.set_actor_label(label)
        actor.set_folder_path('Mansion/Anterooms/PLANT/Equipment')
        actor.tags=[PLANT_AIR_HANDLER_TAG]
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
        return actor

    z=DESCRIPTION['floor']
    case=install(cabinet,'Basement air handling cabinet',z,unreal.Rotator())
    center,extent=case.get_actor_bounds(False)
    connection=center.z+extent.z-.04
    for part in ('double_01','half_01'):
        name='modular_airduct_rectangular_01_'+part
        duct=LIB.load_asset(f'{PLANT_DUCT_ROOT}/{name}')
        assert duct and duct.get_num_triangles(0)>12
        actor=install(duct,f'Basement supply duct {part}',connection,unreal.Rotator(roll=90))
        origin=actor.get_actor_location()
        center,extent=actor.get_actor_bounds(False)
        assert abs(extent.z*2-(120 if part=='double_01' else 40))<.1
        assert actor.set_actor_location(origin+V(PLANT_AIR_SITE[0]-center.x,PLANT_AIR_SITE[1]-center.y,
                                                connection-(center.z-extent.z)),False,False)
        connection+=2*extent.z-.04
    assert abs(connection-DESCRIPTION['ceiling'])<.2,connection
    save_installed_map()


def fit_roof_air_handler():
    folder='/Game/EchoProtocol/Mansion/Anterooms/Plant'
    base=import_mesh('SM_Mansion_RoofAirHandlerPad',folder)
    base.set_material(0,LIB.load_asset(FINISHES['Concrete']))
    LIB.set_metadata_tag(base,'AI_Source','Faultline/Mansion/RoofPlant')
    LIB.set_metadata_tag(base,'AI_License','Project original; Poly Haven concrete surface, CC0-1.0')
    LIB.set_metadata_tag(base,'AI_Desc','10 cm roof equipment plinth bearing on the structural roof deck')
    assert LIB.save_loaded_asset(base)
    cabinet=LIB.load_asset(folder+'/SM_Mansion_BasementAirHandler')
    duct=LIB.load_asset(PLANT_DUCT_ROOT+'/modular_airduct_rectangular_01_double_01')
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(ROOF_AIR_HANDLER_TAG):assert ACTORS.destroy_actor(actor)
    x,y=ROOF_AIR_SITE
    z=DESCRIPTION['floor']
    parts=((base,'Equipment plinth',z,unreal.Rotator()),
           (cabinet,'Service cabinet',z+9.97,unreal.Rotator(yaw=180)),
           (duct,'Supply riser',z+159.93,unreal.Rotator(roll=90)))
    for mesh,label,level,angle in parts:
        assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,level),angle)
        actor.tags=[ROOF_AIR_HANDLER_TAG]
        actor.set_actor_label('Roof plant '+label.lower())
        actor.set_folder_path('Mansion/Roof/Mechanical')
        component=actor.static_mesh_component
        assert component.set_static_mesh(mesh)
        component.set_collision_profile_name('BlockAll')
        if mesh==duct:
            point,half=actor.get_actor_bounds(False)
            assert abs(half.z*2-120)<.12
            assert actor.set_actor_location(actor.get_actor_location()+V(x-point.x,y-point.y,
                                            level-(point.z-half.z)),False,True)
    save_installed_map()


def fit_monitoring_rack():
    base=LIB.load_asset(FINISHES['Metal'])
    edit=unreal.MaterialEditingLibrary
    finishes={}
    for name,color,roughness,metallic in (
            ('Frame',(.18,.202,.223),.53,.7),('Paint',(.10,.121,.141),.56,0.),
            ('Rubber',(.045,.046,.048),.88,0.),('Socket',(.046,.053,.059),.85,0.),
            ('Screw',(.48,.49,.50),.38,1.),('Indicator',(.15,.32,.246),.43,.03)):
        material=room_finish_instance(base,'Rack'+name,{'UseWorldXY':0.,'FinishColorContrast':.17,
            'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.15,'FinishNormalContrast':.12,
            'DirtMaskStrength':.022,'Metallic':metallic})
        edit.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*color,1))
        edit.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        finishes[name]=material
    name='SM_Mansion_MonitoringRack'
    rack=import_mesh(name,'/Game/EchoProtocol/Mansion/Anterooms/Monitoring')
    for index,slot in enumerate(rack.get_editor_property('static_materials')):
        rack.set_material(index,finishes[str(slot.material_slot_name)])
    LIB.set_metadata_tag(rack,'AI_Source','Faultline/Mansion/MonitoringRoom')
    LIB.set_metadata_tag(rack,'AI_License','Project original; Poly Haven Metal Plate 02, CC0-1.0')
    LIB.set_metadata_tag(rack,'AI_Desc','Floor-supported compact monitoring cabinet with fitted modules')
    assert LIB.save_loaded_asset(rack)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(MONITORING_RACK_TAG):assert ACTORS.destroy_actor(actor)
    x,y=MONITORING_RACK_SITE
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,DESCRIPTION['floor']))
    actor.tags=[MONITORING_RACK_TAG]
    actor.set_actor_label('Monitoring room floor rack')
    actor.set_folder_path('Mansion/Anterooms/SEC/Equipment')
    assert actor.static_mesh_component.set_static_mesh(rack)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fitted_asset_placement(tag):
    source=(ROOT/'AI/scripts/place_gallery_furniture.py').read_text(encoding='utf-8-sig')
    source=source[:source.index("if STAGE!='comparison':")]
    source=re.sub(r'^STAGE=.*$',"STAGE='fitted-assets'",source,flags=re.M)
    placement={}
    exec(compile(source,'place_gallery_furniture.py','exec'),placement)
    placement['TAG']=tag
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    return placement['group']


def fit_front_hall_group(plant):
    if plant:
        group=fitted_asset_placement(FRONT_HALL_PLANT_TAG)
        record,actors=group('FrontHallPlant',['potted_plant_02_pot','potted_plant_02_dirt','potted_plant_02_leaves'],
                            1105,91,edge='center',reason='An indoor plant sits in arrival daylight, away from the door swing and stair.')
        filename='front_hall_plant_layout.json'
    else:
        group=fitted_asset_placement(FRONT_HALL_CABINET_TAG)
        record,actors=group('FrontHallCabinet',list(CLOSED_CUPBOARD_IDS),641,735,yaw=-90,edge='center',
                            reason='Enclosed arrival storage sits against the west wall and faces the clear hall.')
        filename='front_hall_cabinet_layout.json'
    for actor in actors:
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path('Mansion/FrontHall/Furniture')
    (ROOT/'AI'/filename).write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_plant_fire_extinguisher():
    tag='MansionRoofFireExtinguisher' if ROOM=='PLANT_R' else PLANT_EXTINGUISHER_TAG
    group=fitted_asset_placement(tag)
    y=1340 if ROOM=='PLANT_R' else 1320
    placement,actors=group(tag,['korean_fire_extinguisher_01_1k'],3490,y,
                           yaw=180,z=DESCRIPTION['floor'],edge='south',
                           reason='A floor-stand fire extinguisher is visible from the service door and clear of circulation.')
    extinguisher,=actors
    extinguisher.set_actor_label('Floor stand fire extinguisher beside machine room door')
    extinguisher.set_folder_path(f'Mansion/Anterooms/{ROOM}/Equipment')
    (ROOT/f'AI/{ROOM.lower()}_extinguisher_layout.json').write_text(json.dumps(placement,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_back_hall_alarm():
    group=fitted_asset_placement(BACK_HALL_ALARM_TAG)
    placement,actors=group('WorkshopDoorFireAlarm',['fire_alarm','fire_alarm_lever'],2828,2340.06,
                           yaw=180,z=DESCRIPTION['floor']+117,edge='north',support=PARTS['north']['name'],
                           reason='The wall alarm is visible beside the workshop entry, clear of doors and walk lanes.')
    for actor in actors:
        actor.set_actor_label('Back hall alarm housing' if part_name(actor)=='fire_alarm' else 'Back hall alarm lever')
        actor.set_folder_path('Mansion/Anterooms/B_BACK/Equipment')
    (ROOT/'AI/back_hall_alarm_layout.json').write_text(json.dumps(placement,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_floor_alarm():
    code,x,wall_y,wall=FLOOR_ALARM_SITES[ROOM]
    toward=1 if wall=='north' else -1
    group=fitted_asset_placement(FLOOR_ALARM_TAG)
    placement,actors=group(code,['fire_alarm','fire_alarm_lever'],x,wall_y+.06*toward,
                           yaw=180 if wall=='north' else 0,z=DESCRIPTION['floor']+117,
                           edge=wall,support=PARTS[wall]['name'],
                           reason='A pull station is within reach from the floor exit route.')
    for actor in actors:
        housing=part_name(actor)=='fire_alarm'
        actor.set_actor_label(f'{code} {DESCRIPTION["name"]} '+('alarm' if housing else 'alarm lever'))
        if housing:actor.tags=[*actor.tags,'MansionMissionAlarm',f'MansionMissionAlarm.{code}']
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Equipment')
    (ROOT/f'AI/{ROOM.lower()}_floor_alarm.json').write_text(json.dumps(placement,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_wall_switch():
    asset,x,wall_y,label=HALL_SWITCH_SITES[ROOM]
    group=fitted_asset_placement(HALL_SWITCH_TAG+ROOM)
    layout,(actor,)=group(ROOM+'Switch',[asset],x,wall_y+.04,
                          yaw=180,z=DESCRIPTION['floor']+117,edge='north',
                          support=PARTS['north']['name'],
                          reason='Keep a reachable switch beside the doorway with the walking lane clear.')
    actor.set_actor_label(label)
    actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Equipment')
    (ROOT/f'AI/{ROOM.lower()}_switch_layout.json').write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_staff_cupboard():
    group=fitted_asset_placement(STAFF_CUPBOARD_TAG)
    layout,actors=group('StaffCupboard',list(CLOSED_CUPBOARD_IDS),2470,414,edge='south',
                        z=DESCRIPTION['floor'],
                        reason='Keep staff dishes and supplies against the rear wall, away from the table and washroom approach.')
    for actor in actors:
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path('Mansion/Anterooms/STAFF/Storage')
    (ROOT/'AI/staff_cupboard_layout.json').write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_visitor_court():
    group=fitted_asset_placement('MansionVisitorCourtPlanter')
    drive=json.loads((ROOT/'SourceArt/MansionHardscape/drive.json').read_text(encoding='utf-8'))
    slab,=[part for part in drive['parts'] if part['name']=='SM_Mansion_ForecourtPaving']
    records=[]
    ids=['potted_plant_02_pot','potted_plant_02_dirt','potted_plant_02_leaves']
    for name,x in (('West',660),('East',1325)):
        y=-70
        _,_,height=min(slab['probes'],key=lambda point:(point[0]-x)**2+(point[1]-y)**2)
        item,actors=group('VisitorCourt'+name,ids,x,y,edge='center',z=height,
                          yaw=0 if name=='West' else 180,
                          reason='A planted pot frames the footpath from the edge of the visitor court.')
        for actor in actors:
            actor.set_folder_path('Mansion/Grounds/Visitor Court')
        records.append(item)
    (ROOT/'AI/visitor_court_planting.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_staff_lockers():
    group=fitted_asset_placement(STAFF_LOCKERS_TAG)
    layout,actors=group('StaffLockers',list(CLOSED_CUPBOARD_IDS),*STAFF_LOCKERS_SITE,
                        yaw=180,z=DESCRIPTION['floor'],
                        reason='Closed storage for bags and work clothes faces the room alongside the utility door.')
    for actor in actors:
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path('Mansion/Anterooms/LOCKERS/Storage')
    (ROOT/'AI/staff_lockers_layout.json').write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def finish_visitor_parking():
    name='SM_Mansion_ForecourtPaving'
    concrete=LIB.load_asset('/Game/Assets/PolyHaven/Commercial/concrete_floor/MI_concrete_floor')
    paint=LIB.load_asset('/Game/Assets/PolyHaven/MansionFinishes/Hardscape/MI_LandingMark')
    assert concrete and paint
    before=mesh_actor(EDITOR.get_editor_world(),name).static_mesh_component.static_mesh.get_bounding_box()
    reimport_shared_structure({'name':name,'folder':'Hardscape','slots':('Surface_0','Surface_1')},
                              {'Surface_0':concrete,'Surface_1':paint})
    after=mesh_actor(EDITOR.get_editor_world(),name).static_mesh_component.static_mesh.get_bounding_box()
    assert (after.max-before.max).length()<.15 and (after.min-before.min).length()<.15
    save_installed_map()


def fit_lockers_basket():
    group=fitted_asset_placement(STAFF_LOCKERS_BASKET_TAG)
    body,=[actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag(STAFF_LOCKERS_TAG)
           and part_name(actor)==CLOSED_CUPBOARD_IDS[0]]
    center,half=body.get_actor_bounds(False)
    record,(actor,)=group('StaffLockersBasket',['wicker_basket_01_1k'],center.x-62,center.y,
                          z=center.z+half.z,edge='center',support='StaffLockers',
                          reason='Shared basket holds gloves and badges above the closed staff storage.')
    actor.set_actor_label('Staff lockers glove basket')
    actor.set_folder_path('Mansion/Anterooms/LOCKERS/Storage')
    (ROOT/'AI/staff_lockers_basket_layout.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_coat_room_furniture():
    seat=import_fitted_prop('folding_wooden_stool','CoatRoom','folding_wooden_stool/folding_wooden_stool.glb')
    group=fitted_asset_placement(COAT_FURNITURE_TAG)
    cupboard,cupboard_actors=group('CoatCupboard',list(CLOSED_CUPBOARD_IDS),450,714,edge='south',
                                  reason='Keep guest bags and shoes on the south side, away from the doorway.')
    stool,stool_actors=group('CoatSeat',[seat.get_name()],548,825,edge='center',
                            reason='The folding seat gives guests a place to change shoes after coming inside.')
    for actor in (*cupboard_actors,*stool_actors):
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path('Mansion/Anterooms/COAT/Furniture')
    (ROOT/'AI/coat_room_furniture_layout.json').write_text(json.dumps([cupboard,stool],indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_coat_room_basket():
    group=fitted_asset_placement(COAT_BASKET_TAG)
    body,=[actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag(COAT_FURNITURE_TAG)
           and part_name(actor)==CLOSED_CUPBOARD_IDS[0]]
    center,half=body.get_actor_bounds(False)
    top=center.z+half.z
    assert abs(top-68.014)<.2
    basket,actors=group('CoatBasket',['wicker_basket_01_1k'],425,740,z=top,edge='center',
                        reason='A small covered-area basket keeps keys and gloves together by the entry.',
                        support='CoatCupboard')
    actor,=actors
    actor.set_actor_label('Coat room basket for keys and gloves')
    actor.set_folder_path('Mansion/Anterooms/COAT/Furniture')
    (ROOT/'AI/coat_room_basket_layout.json').write_text(json.dumps(basket,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_library_shelves():
    key='wooden_display_shelves_01'
    model=import_fitted_prop(key,'LibraryShelves',f'{key}/{key}.glb')
    group=fitted_asset_placement(LIBRARY_SHELF_TAG)
    placements=[]
    for index,(x,y) in enumerate(LIBRARY_SHELF_SITES,1):
        layout,(actor,)=group(f'LibraryShelves{index}',[model.get_name()],x,y,yaw=180,edge='center',
                              reason='Keep the shelves in reach along one wall with the central aisle clear.')
        actor.set_actor_label(f'Library timber shelving {index}')
        actor.set_folder_path('Mansion/Anterooms/LIB/Shelves')
        placements.append(layout)
    (ROOT/'AI/library_shelves_layout.json').write_text(json.dumps(placements,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_guest_dress_storage():
    prefix,cupboard_origin,shelf_origin,*_=DRESS_STORAGE_ROOMS[ROOM]
    group=fitted_asset_placement(dress_tag(GUEST_DRESS_STORAGE_TAG))
    cupboard,doors_and_body=group(
        prefix+'DressingCupboard',list(CLOSED_CUPBOARD_IDS),*cupboard_origin,
        z=DESCRIPTION['floor'],yaw=90,edge='center',
        reason='Closed storage for shoes and bags belongs along the east wall, facing the aisle.')
    shelving,(shelf,)=group(
        prefix+'DressingShelf',['wooden_display_shelves_01'],*shelf_origin,
        z=DESCRIPTION['floor'],edge='center',
        reason='Open timber shelves keep folded clothes within reach from the middle of the room.')
    for actor in (*doors_and_body,shelf):
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Storage')
    dress_storage_receipt().write_text(
        json.dumps((cupboard,shelving),indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_dressing_rail():
    name='SM_Mansion_WallClothesRail'
    folder='/Game/EchoProtocol/Mansion/Anterooms/Dressing'
    mesh=LIB.load_asset(folder+'/'+name) if ROOM=='G_DRESS' else import_mesh(name,folder)
    assert isinstance(mesh,unreal.StaticMesh)
    base=LIB.load_asset(FINISHES['Metal'])
    edit=unreal.MaterialEditingLibrary
    for i,slot in enumerate(mesh.get_editor_property('static_materials')):
        if ROOM=='G_DRESS':
            assert mesh.get_material(i).get_path_name().startswith('/Game/Assets/PolyHaven/')
            continue
        trimmed=str(slot.material_slot_name)=='Fastener'
        finish=room_finish_instance(base,'RailFastener' if trimmed else 'RailMetal',{
            'UseWorldXY':0.,'FinishColorContrast':.25,'FinishNormalContrast':.17,
            'FinishRoughnessMean':.56 if trimmed else .48,'FinishRoughnessContrast':.23,
            'Metallic':.91,'DirtMaskStrength':.012,
        })
        color=(.26,.27,.27) if trimmed else (.18,.19,.19)
        edit.set_material_instance_vector_parameter_value(finish,'FinishColorMean',unreal.LinearColor(*color,1))
        edit.update_material_instance(finish)
        mesh.set_material(i,finish)
        assert LIB.save_loaded_asset(finish)
    if ROOM=='A_DRESS':
        LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/Dressing')
        LIB.set_metadata_tag(mesh,'AI_License','Project original geometry with Poly Haven CC0 surface maps')
        LIB.set_metadata_tag(mesh,'AI_Desc','Wall-mounted clothes rail with two fitted brackets and four screws')
        assert LIB.save_loaded_asset(mesh)
    tag,_,x,y,sign=DRESS_RAILS[ROOM]
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,DESCRIPTION['floor']+174),
                                        unreal.Rotator(yaw=0 if sign==1 else 180))
    actor.tags=[tag]
    actor.set_actor_label(f'{DESCRIPTION["name"]} wall-mounted clothes rail')
    actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Storage')
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_living_tabletop():
    key='ceramic_vase_04'
    vase=import_fitted_prop(key,f'MansionTabletop/{key}',f'{key}/{key}.glb')
    table,=[actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag('GalleryGroup_LivingTable')]
    center,half=table.get_actor_bounds(False)
    group=fitted_asset_placement(TABLETOP_TAG+ROOM)
    record,(actor,)=group(
        'LivingCeramicVase',[vase.get_name()],center.x-7,center.y-14,z=center.z+half.z,edge='center',
        reason='A ceramic vessel sits securely on the conversation table within reach of the chairs.',
        support='LivingTable')
    actor.set_actor_label('Ceramic vase on the living room table')
    actor.set_folder_path('Mansion/Anterooms/LIVING/Furniture')
    (ROOT/'AI/living_tabletop_layout.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_dining_furniture():
    group=fitted_asset_placement(DINING_FURNITURE_TAG)
    mesh=import_mesh(DINING_TABLE_MESH,'/Game/EchoProtocol/Mansion/Anterooms/DiningRoom')
    finishes={'Oak':LIB.load_asset(FINISHES['Oak']),
              'FootPad':LIB.load_asset(FINISHES['Rubber'])}
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(index,finishes[str(slot.material_slot_name)])
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/DiningRoom')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; Poly Haven Oak Wood Planks and rubber finish maps, CC0-1.0')
    LIB.set_metadata_tag(mesh,'AI_Desc','Six-seat dining table with rounded oak top, joined trestles and floor pads')
    assert LIB.save_loaded_asset(mesh)
    table=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*DINING_TABLE_SITE))
    table.tags=[DINING_FURNITURE_TAG]
    table.set_actor_label('Dining room full-size oak table')
    table.set_folder_path('Mansion/Anterooms/DINING/Furniture')
    assert table.static_mesh_component.set_static_mesh(mesh)
    table.static_mesh_component.set_collision_profile_name('BlockAll')
    records=[]
    for offset,yaw,side in ((-81,-90,'west'),(81,90,'east')):
        for index,y in enumerate((1572,1665,1758),1):
            record,(chair,)=group(
                f'DiningChair{side.title()}{index}',['dining_chair_02_1k'],DINING_TABLE_SITE[0]+offset,y,yaw=yaw,edge='center',
                reason='Six dining seats face the oak table and leave the gallery-to-kitchen path clear.')
            chair.set_actor_label(f'Dining chair {side} {index}')
            chair.set_folder_path('Mansion/Anterooms/DINING/Furniture')
            records.append(record)
    (ROOT/'AI/dining_chair_layout.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_dining_tabletop():
    key='wooden_bowl_02'
    bowl=import_fitted_prop(key,f'MansionTabletop/{key}',f'{key}/{key}.glb')
    group=fitted_asset_placement(TABLETOP_TAG+ROOM)
    x,y,z=DINING_TABLE_SITE
    record,(actor,)=group(
        'DiningWoodBowl',[bowl.get_name()],x,y+28,z=z+76,edge='center',
        reason='A small serving bowl sits within reach on the dining table without crowding the seats.',
        support=DINING_TABLE_MESH)
    actor.set_actor_label('Timber bowl on the dining table')
    actor.set_folder_path('Mansion/Anterooms/DINING/Furniture')
    (ROOT/'AI/dining_tabletop_layout.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_kitchen_island():
    group=fitted_asset_placement(KITCHEN_ISLAND_TAG)
    x,y,z=KITCHEN_ISLAND_SITE
    mesh=import_mesh(KITCHEN_ISLAND_TRIM,'/Game/EchoProtocol/Mansion/Anterooms/ShowKitchen')
    materials={
        'Stone':room_finish_instance(LIB.load_asset(FINISHES['Marble']),'IslandWorktop',{
            'UseWorldXY':0.,'FinishColorContrast':.27,'FinishNormalContrast':.18,'FinishRoughnessMean':.67}),
        'Oak':room_finish_instance(LIB.load_asset(FINISHES['Oak']),'IslandBase',{
            'UseWorldXY':0.,'FinishColorContrast':.27,'FinishNormalContrast':.18,'FinishRoughnessMean':.78}),
    }
    finish=unreal.MaterialEditingLibrary
    finish.set_material_instance_vector_parameter_value(
        materials['Oak'],'FinishColorMean',unreal.LinearColor(.17,.10,.055,1))
    finish.update_material_instance(materials['Oak'])
    assert LIB.save_loaded_asset(materials['Oak'])
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(index,materials[str(slot.material_slot_name)])
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/ShowKitchen')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; Poly Haven Oak Wood Planks and Marble 01, CC0-1.0')
    LIB.set_metadata_tag(mesh,'AI_Desc','Rounded stone kitchen worktop and inset timber plinth under native cabinets')
    assert LIB.save_loaded_asset(mesh)
    trim=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,z))
    trim.tags=[KITCHEN_ISLAND_TAG]
    trim.set_actor_label('Show kitchen worktop and plinth')
    trim.set_folder_path('Mansion/Anterooms/KITCHEN/Furniture')
    assert trim.static_mesh_component.set_static_mesh(mesh)
    trim.static_mesh_component.set_collision_profile_name('BlockAll')
    placements=[]
    for offset,yaw,face in ((26,0,'north'),(-26,180,'south')):
        record,actors=group(
            f'ShowKitchenIsland{face.title()}',list(CLOSED_CUPBOARD_IDS),x,y+offset,yaw=yaw,z=z+19,edge='center',
            support=KITCHEN_ISLAND_TRIM,reason='Two aligned cabinet banks support the worktop and open to their aisles.')
        for actor in actors:
            actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
            actor.set_folder_path('Mansion/Anterooms/KITCHEN/Furniture')
        placements.append(record)
    (ROOT/'AI/show_kitchen_island_layout.json').write_text(json.dumps(placements,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_kitchen_tabletop():
    key='wooden_cutting_board'
    board=import_fitted_prop(key,f'MansionTabletop/{key}',f'{key}/{key}.glb')
    group=fitted_asset_placement(TABLETOP_TAG+ROOM)
    x,y,z=KITCHEN_ISLAND_SITE
    record,(actor,)=group(
        'ShowKitchenCuttingBoard',[board.get_name()],x-48,y-12,z=z+93,edge='center',
        reason='A used cutting board sits on the preparation side of the island within reach of the aisle.',
        support=KITCHEN_ISLAND_TRIM)
    actor.set_actor_label('Show kitchen cutting board')
    actor.set_folder_path('Mansion/Anterooms/KITCHEN/Furniture')
    (ROOT/'AI/kitchen_tabletop_layout.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def dress_tag(tag):
    return tag if ROOM=='G_DRESS' else tag+'_'+ROOM


def dress_storage_receipt():
    prefix='guest' if ROOM=='G_DRESS' else 'suite_'+ROOM[0].lower()
    return ROOT/f'AI/{prefix}_dressing_storage_layout.json'


def dress_linen_sites():
    return [(x,y,z+DESCRIPTION['floor']) for x,y,z in DRESS_STORAGE_ROOMS[ROOM][3]]


def fit_guest_dress_linen():
    mesh=LIB.load_asset('/Game/EchoProtocol/Mansion/Anterooms/Pool/SM_Mansion_IndoorPoolTowels')
    assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12
    tag=dress_tag(GUEST_DRESS_LINEN_TAG)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    for index,(x,y,z) in enumerate(dress_linen_sites(),1):
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,z),unreal.Rotator(yaw=180))
        actor.tags=[tag,f'{tag}_{index}']
        actor.set_actor_label(f'{ROOM} folded linen {index}')
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Storage')
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_south_windows():
    reimport_shared_structure(dict(name=PARTS['south']['name'],folder='Anterooms'))
    mesh=LIB.load_asset(SKYLIGHT_MESH)
    assert mesh and LIB.get_metadata_tag(mesh,'AI_License')=='CC0-1.0'
    assert LIB.get_metadata_tag(mesh,'AI_Source')=='https://polyhaven.com/a/modular_urban_apartments_facade'
    bounds=mesh.get_bounding_box()
    size=bounds.max-bounds.min
    assert abs(size.x-212)<.1 and abs(size.y-39)<.1 and abs(size.z-230)<.1
    center=(bounds.max+bounds.min)*.5
    if ROOM=='LIB':
        casing=import_mesh(LIBRARY_JAMB_NAME,'/Game/EchoProtocol/Mansion/Anterooms/Library')
        oak=room_finish_instance(LIB.load_asset(FINISHES['Oak']),'WindowOak',{
            'UseWorldXY':0.,'FinishColorContrast':.30,'FinishRoughnessMean':.61,'FinishNormalContrast':.23})
        edit=unreal.MaterialEditingLibrary
        edit.set_material_instance_vector_parameter_value(oak,'FinishColorMean',unreal.LinearColor(.125,.080,.047,1))
        edit.update_material_instance(oak)
        assert LIB.save_loaded_asset(oak)
        casing.set_material(0,oak)
        LIB.set_metadata_tag(casing,'AI_Source','Faultline/Mansion/Library')
        LIB.set_metadata_tag(casing,'AI_License','Project original; Poly Haven oak surface, CC0-1.0')
        assert LIB.save_loaded_asset(casing)
    else:
        casing=LIB.load_asset(f'/Game/EchoProtocol/Mansion/Anterooms/Library/{LIBRARY_JAMB_NAME}')
        assert 'Poly Haven' in LIB.get_metadata_tag(casing,'AI_License')
    window_tag,jamb_tag,_=SOUTH_GLAZING[ROOM]
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(window_tag) or actor.actor_has_tag(jamb_tag):
            assert ACTORS.destroy_actor(actor)
    for index,opening in enumerate(PARTS['south']['cuts'],1):
        x0,_,z0,x1,_,z1=opening
        assert x1-x0==190 and z1-z0==220
        point=V((x0+x1)*.5-center.x,-17.5-center.y,z0-5-bounds.min.z)
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,point)
        actor.tags=[window_tag]
        actor.set_actor_label(f'{DESCRIPTION["name"]} recessed south window {index}')
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Glazing')
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
        frame=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V((x0+x1)*.5,0,(z0+z1)*.5),unreal.Rotator(yaw=90))
        frame.tags=[jamb_tag]
        frame.set_actor_label(f'{DESCRIPTION["name"]} oak reveal casing {index}')
        frame.set_folder_path(f'Mansion/Anterooms/{ROOM}/Glazing')
        assert frame.static_mesh_component.set_static_mesh(casing)
        frame.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_west_windows():
    part=PARTS['west']
    reimport_shared_structure(dict(name=part['name'],folder='Anterooms'))
    mesh=LIB.load_asset(SKYLIGHT_MESH)
    assert LIB.get_metadata_tag(mesh,'AI_Source')=='https://polyhaven.com/a/modular_urban_apartments_facade'
    assert LIB.get_metadata_tag(mesh,'AI_License')=='CC0-1.0'
    bounds=mesh.get_bounding_box()
    center=(bounds.max+bounds.min)*.5
    casing=LIB.load_asset(f'/Game/EchoProtocol/Mansion/Anterooms/Library/{LIBRARY_JAMB_NAME}')
    assert casing and 'Poly Haven' in LIB.get_metadata_tag(casing,'AI_License')
    window_tag,casing_tag,_=WEST_GLAZING[ROOM]
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(window_tag) or actor.actor_has_tag(casing_tag):
            assert ACTORS.destroy_actor(actor)
    for index,opening in enumerate(part['cuts'],1):
        _,a,b,_,c,d=opening
        assert c-a==190 and d-b==220
        along=(a+c)*.5
        for title,tag,piece,point,rotation in (
                ('window',window_tag,mesh,V(WEST_WINDOW_CENTER_X+center.y,along-center.x,b-5-bounds.min.z),
                 unreal.Rotator(yaw=90)),
                ('oak casing',casing_tag,casing,V(11.35,along,(b+d)*.5),unreal.Rotator())):
            actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,point,rotation)
            actor.tags=[tag,f'{tag}_{index}']
            actor.set_actor_label(f'{DESCRIPTION["name"]} west {title} {index}')
            actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Glazing')
            assert actor.static_mesh_component.set_static_mesh(piece)
            actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_north_windows():
    part=PARTS['north']
    reimport_shared_structure(dict(name=part['name'],folder='Anterooms'))
    window=LIB.load_asset(SKYLIGHT_MESH)
    assert LIB.get_metadata_tag(window,'AI_Source')=='https://polyhaven.com/a/modular_urban_apartments_facade'
    assert LIB.get_metadata_tag(window,'AI_License')=='CC0-1.0'
    casing=LIB.load_asset(f'/Game/EchoProtocol/Mansion/Anterooms/Library/{LIBRARY_JAMB_NAME}')
    assert casing and 'Poly Haven' in LIB.get_metadata_tag(casing,'AI_License')
    bounds=window.get_bounding_box()
    center=(bounds.max+bounds.min)*.5
    window_tag,casing_tag,count=NORTH_GLAZING[ROOM]
    if ROOM=='MASTER':wanted=range(1,count+1)
    else:wanted=range(1,count) if STEP=='glazing' else (count,)
    for actor in ACTORS.get_all_level_actors():
        if any(actor.actor_has_tag(f'{tag}_{index}') for tag in (window_tag,casing_tag) for index in wanted):
            assert ACTORS.destroy_actor(actor)
    reveal=DESCRIPTION['room'][3]
    for index,(a,_,b,c,_,d) in enumerate((cut for cut in part['cuts'] if cut[2]>0),1):
        if index not in wanted:continue
        assert c-a==190 and d-b==220
        mid=(a+c)*.5
        for label,tag,piece,point,yaw in (
                ('Glazing',window_tag,window,V(mid+center.x,reveal+20.1+center.y,b-5-bounds.min.z),180),
                ('Oak casing',casing_tag,casing,V(mid,reveal-1.35,(b+d)*.5),-90)):
            actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,point,unreal.Rotator(yaw=yaw))
            actor.tags=[tag,f'{tag}_{index}']
            actor.set_actor_label(f'{DESCRIPTION["name"]} north {label} {index}')
            actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Glazing')
            assert actor.static_mesh_component.set_static_mesh(piece)
            actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_guest_bed():
    mesh=import_mesh(GUEST_BED_MESH,'/Game/EchoProtocol/Mansion/Anterooms/GuestSuite')
    linen=LIB.load_asset('/Game/Assets/PolyHaven/MansionFinishes/PoolLinen/MI_PoolLinen')
    edit=unreal.MaterialEditingLibrary
    finishes={'Oak':LIB.load_asset(FINISHES['Oak'])}
    for slot,color in (('HeadFabric',(.29,.31,.30)),('Mattress',(.72,.70,.65)),('Cover',(.53,.57,.61))):
        material=room_finish_instance(linen,'Bed'+slot,{
            'UseWorldXY':0.,'FinishColorContrast':.12,'FinishRoughnessMean':.93,
            'FinishRoughnessContrast':.16,'FinishNormalContrast':.42,'DirtMaskStrength':.0})
        edit.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*color,1))
        edit.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        finishes[slot]=material
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(index,finishes[str(slot.material_slot_name)])
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/GuestSuite')
    LIB.set_metadata_tag(mesh,'AI_License','Original model with Poly Haven Oak Wood Planks and Rough Linen; CC0-1.0')
    LIB.set_metadata_tag(mesh,'AI_Desc','Full-size oak frame, upholstered headboard, rounded mattress and modeled duvet')
    assert LIB.save_loaded_asset(mesh)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(GUEST_BED_TAG):assert ACTORS.destroy_actor(actor)
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*GUEST_BED_POSITION),unreal.Rotator(yaw=-90))
    actor.set_folder_path('Mansion/Anterooms/GUEST/Furniture')
    actor.set_actor_label('Guest bedroom upholstered double bed')
    actor.tags=[GUEST_BED_TAG]
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_upstairs_bed():
    mesh=LIB.load_asset(f'/Game/EchoProtocol/Mansion/Anterooms/GuestSuite/{GUEST_BED_MESH}')
    assert isinstance(mesh,unreal.StaticMesh) and 'Poly Haven' in LIB.get_metadata_tag(mesh,'AI_License')
    site,tag,*_=UPSTAIRS_BEDS[ROOM]
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*site),unreal.Rotator(yaw=-90))
    actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Furniture')
    actor.set_actor_label(f'{DESCRIPTION["name"]} upholstered double bed')
    actor.tags=[tag]
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_guest_bedside():
    mesh=import_fitted_prop('side_table_01','GuestBedside','side_table_01/side_table_01.glb')
    if ROOM in UPSTAIRS_BEDS:
        _,_,tag,(x,y),receipt=UPSTAIRS_BEDS[ROOM]
    else:
        x,y,tag,receipt=742,1913,GUEST_BEDSIDE_TAG,'guest_bedside_layout.json'
    floor=DESCRIPTION['floor']
    group=fitted_asset_placement(tag)
    table,table_actors=group('BedroomSideTable',[mesh.get_name()],x,y,z=floor,edge='center',
                             reason='A compact side table gives the guest a place for everyday items without blocking either door.')
    top=table['maximum_cm'][2]
    assert abs(top-floor-55.067)<.15
    notebook,note_actors=group('BedroomNotebook',['binder_notebook_closed'],x-1,y,yaw=90,z=top,edge='center',
                              reason='The notebook stays on the bedside table within reach from the bed.',support='BedroomSideTable')
    for actor in (*table_actors,*note_actors):
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Furniture')
    (ROOT/'AI'/receipt).write_text(json.dumps([table,notebook],indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_guest_pillows():
    mesh=import_fitted_prop('throw_pillows_01','GuestBedding','throw_pillows_01/throw_pillows_01.glb')
    (x,y,z),tag,receipt=BED_PILLOWS[ROOM]
    group=fitted_asset_placement(tag)
    record,actors=group(ROOM+'Pillows',[mesh.get_name()],x+53,y,yaw=-90,z=z+57.05,edge='center',
                        reason='The two native cushions sit at the head of the bed, supported by the duvet.',support='DoubleBed')
    actor,=actors
    actor.set_actor_label('Guest bedroom pair of pillows')
    actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Furniture')
    if ROOM in UPSTAIRS_BEDS:
        linen=LIB.load_asset('/Game/Assets/PolyHaven/MansionFinishes/PoolLinen/MI_PoolLinen')
        cloth=room_finish_instance(linen,'PillowCloth',{
            'UseWorldXY':0.,'FinishColorContrast':.24,'FinishRoughnessMean':.93,
            'FinishRoughnessContrast':.20,'FinishNormalContrast':.35,'DirtMaskStrength':0.})
        edit=unreal.MaterialEditingLibrary
        edit.set_material_instance_vector_parameter_value(
            cloth,'FinishColorMean',unreal.LinearColor(.27,.34,.36,1))
        edit.update_material_instance(cloth)
        assert LIB.save_loaded_asset(cloth)
        actor.static_mesh_component.set_material(0,cloth)
    (ROOT/'AI'/receipt).write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_library_seating():
    tag,receipt,y,(west,center,east),_=READING_ROOMS[ROOM]
    group=fitted_asset_placement(tag)
    placements=[]
    for label,identity,x,yaw in (
            ('West chair','modern_arm_chair_01_1k',west,-90),
            ('Reading table','modern_coffee_table_01_1k',center,0),
            ('East chair','modern_arm_chair_01_1k',east,90)):
        layout,(actor,)=group(label.replace(' ',''),[identity],x,y,yaw=yaw,z=DESCRIPTION['floor'],edge='center',
                              reason='The reading seats and low table share daylight at the south side of the room.')
        actor.set_actor_label(f'{DESCRIPTION["name"]} {label.lower()}')
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Reading')
        placements.append(layout)
    (ROOT/'AI'/receipt).write_text(json.dumps(placements,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_library_books():
    key='book_encyclopedia_set_01'
    model=import_fitted_prop(key,'LibraryBooks',f'{key}/{key}.glb')
    group=fitted_asset_placement(LIBRARY_BOOK_TAG)
    placements=[]
    for index,(x,y) in enumerate(LIBRARY_SHELF_SITES,1):
        shelf,=[a for a in ACTORS.get_all_level_actors() if a.actor_has_tag(f'GalleryGroup_LibraryShelves{index}')]
        p,h=shelf.get_actor_bounds(False)
        # The provider's shelf deck heights are measured from the unscaled feet.
        deck=p.z-h.z+(116.464 if index==2 else 78.970)
        layout,(actor,)=group(f'LibraryBooks{index}',[model.get_name()],x,y,yaw=90,z=deck,edge='center',
                              support=f'LibraryShelves{index}',reason='Reference books have standing room inside the timber cubbies.')
        actor.set_actor_label(f'Library reference books {index}')
        actor.set_folder_path('Mansion/Anterooms/LIB/Books')
        placements.append(layout)
    (ROOT/'AI/library_books_layout.json').write_text(json.dumps(placements,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_monitoring_workstation():
    group=fitted_asset_placement(MONITORING_DESK_TAG)
    z=DESCRIPTION['floor']
    desk,desk_actors=group('MonitoringDesk',['wooden_table_02_2k'],3182,1935,yaw=90,z=z,edge='center',
                           reason='A compact work table faces the wall in a bay clear of the two doors.')
    chair,chair_actors=group('MonitoringChair',['dining_chair_02_1k'],3257,1935,yaw=90,z=z,edge='center',
                             reason='The chair faces the work table and fits clear of the walking lane.')
    for actor in (*desk_actors,*chair_actors):
        actor.set_actor_label('Monitoring desk' if actor in desk_actors else 'Monitoring desk chair')
        actor.set_folder_path('Mansion/Anterooms/SEC/Furniture')
    (ROOT/'AI/monitoring_workstation_layout.json').write_text(
        json.dumps([desk,chair],indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_monitoring_display():
    source=LIB.load_asset(FINISHES['Metal'])
    edit=unreal.MaterialEditingLibrary
    materials={}
    for label,color,roughness,metallic in (
            ('Frame',(.104,.108,.112),.45,.26),('Paint',(.076,.079,.083),.65,0.),
            ('Rubber',(.043,.046,.048),.87,0.),('Glass',(.021,.026,.03),.24,0.)):
        material=room_finish_instance(source,'Screen'+label,{'UseWorldXY':0.,'FinishColorContrast':.09,
            'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.07,'FinishNormalContrast':.04,
            'DirtMaskStrength':.009,'Metallic':metallic})
        edit.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*color,1))
        edit.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        materials[label]=material
    mesh=import_mesh('SM_Mansion_MonitoringDisplay','/Game/EchoProtocol/Mansion/Anterooms/Monitoring')
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(index,materials[str(slot.material_slot_name)])
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/MonitoringRoom')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; Poly Haven Metal Plate 02, CC0-1.0')
    assert LIB.save_loaded_asset(mesh)
    actors=ACTORS.get_all_level_actors()
    desk,=[actor for actor in actors if actor.actor_has_tag(MONITORING_DESK_TAG) and part_name(actor)=='wooden_table_02_2k']
    for actor in actors:
        if actor.actor_has_tag(MONITORING_DISPLAY_TAG):assert ACTORS.destroy_actor(actor)
    center,half=desk.get_actor_bounds(False)
    x,y=MONITORING_DISPLAY_SITE
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,center.z+half.z))
    actor.set_actor_label('Monitoring desk flat-panel display')
    actor.set_folder_path('Mansion/Anterooms/SEC/Equipment')
    actor.tags=[MONITORING_DISPLAY_TAG]
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_workshop_bench():
    group=fitted_asset_placement(WORKSHOP_BENCH_TAG)
    layout,actors=group('WorkshopBench',list(WORKSHOP_BENCH_PARTS),2462,2560,yaw=-90,
                        z=DESCRIPTION['floor'],edge='center',
                        reason='A durable worktop and its drawers fit near the west wall, beside the clear route to storage.')
    for actor in actors:
        actor.set_actor_label('Workshop workbench '+part_name(actor))
        actor.set_folder_path('Mansion/Anterooms/WORK/Workbench')
    (ROOT/'AI/workshop_bench_layout.json').write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_workshop_tool_chest():
    key='metal_tool_chest'
    chest=import_fitted_prop(key,'Workshop',f'{key}/{key}.glb')
    group=fitted_asset_placement(WORKSHOP_CHEST_TAG)
    bench,=[actor for actor in ACTORS.get_all_level_actors()
            if actor.actor_has_tag(WORKSHOP_BENCH_TAG) and part_name(actor)==WORKSHOP_BENCH_ID]
    point,half=bench.get_actor_bounds(False)
    x,y=WORKSHOP_CHEST_SITE
    layout,actors=group('WorkshopToolChest',[chest.get_name()],x,y,yaw=-90,z=point.z+half.z,edge='center',
                        support='WorkshopBench',reason='Open tool chest is stored on the rear half of the fitted workbench.')
    actor,=actors
    actor.set_actor_label('Native steel tool chest on the workbench')
    actor.set_folder_path('Mansion/Anterooms/WORK/Workbench')
    (ROOT/'AI/workshop_tool_chest_layout.json').write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_store_shelves():
    place=fitted_asset_placement(STORE_SHELF_TAG)
    records=[]
    for index,(x,y) in enumerate(STORE_SHELF_SITES,1):
        layout,actors=place(f'StoreShelf{index}',[STORE_SHELF_ID],x,y,z=DESCRIPTION['floor'],edge='center',
                           reason='Open shelves hold utility supplies against the south wall with a clear aisle in front.')
        actor,=actors
        actor.set_actor_label(f'Secure store south shelving {index}')
        actor.set_folder_path('Mansion/Anterooms/STORE/Storage')
        records.append(layout)
    (ROOT/'AI/secure_store_shelves_layout.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_store_crates():
    assert len([actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag(STORE_SHELF_TAG)])==2
    place=fitted_asset_placement(STORE_CRATE_TAG)
    records=[]
    for index,(x,y) in enumerate(STORE_SHELF_SITES,1):
        layout,actors=place(f'StoreSupplyCrate{index}',['plastic_crate_01_1k'],x,y,
                           z=DESCRIPTION['floor']+STORE_CRATE_HEIGHT,edge='center',support=f'StoreShelf{index}',
                           reason='A low shelf carries a crate of workshop supplies and leaves walking space clear.')
        actor,=actors
        actor.set_actor_label(f'Secure store lower shelf supply crate {index}')
        actor.set_folder_path('Mansion/Anterooms/STORE/Storage')
        records.append(layout)
    (ROOT/'AI/secure_store_crates_layout.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def service_shelf_tag():
    return 'MansionServiceShelf_'+ROOM


def fit_service_shelves():
    yaw,sites=SERVICE_SHELVES[ROOM]
    place=fitted_asset_placement(service_shelf_tag())
    records=[]
    for index,(x,y) in enumerate(sites,1):
        record,(actor,)=place(f'{ROOM}Shelf{index}',[STORE_SHELF_ID],x,y,yaw=yaw,z=DESCRIPTION['floor'],edge='center',
                              reason='Wall shelving keeps supplies accessible and the middle walk clear.')
        actor.set_actor_label(f'{DESCRIPTION["name"]} shelving {index}')
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Storage')
        records.append(record)
    (ROOT/f'AI/{ROOM.lower()}_shelves_layout.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_mudroom_bench():
    floor=DESCRIPTION['floor']
    x,y=MUDROOM_BENCH_SITE
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(MUDROOM_BENCH):assert ACTORS.destroy_actor(actor)
    for role,stations,height in (('Support',(y-72,y+72),floor),('Seat',(y,),floor+45)):
        mesh=LIB.load_asset(f'{CHANGING_BENCH_FOLDER}/SM_ChangingBench{role}')
        assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12
        assert LIB.get_metadata_tag(mesh,'AI_Source')=='https://polyhaven.com/a/modular_street_seating'
        bounds=mesh.get_bounding_box()
        center=(bounds.min+bounds.max)*.5
        for station in stations:
            point=V(x+center.y,station-center.x,height-bounds.min.z)
            actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,point,unreal.Rotator(yaw=90))
            actor.tags=[MUDROOM_BENCH]
            actor.set_actor_label(f'Mudroom boot bench {role.lower()}')
            actor.set_folder_path('Mansion/Anterooms/MUD/Furniture')
            assert actor.static_mesh_component.set_static_mesh(mesh)
            actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_service_scan_prop():
    key,yaw,sites,reason=SERVICE_SCAN_PROPS[ROOM][STEP]
    pack='StaffKitchen' if key=='electric_stove' else 'MansionService'
    asset_id=SERVICE_CRATE_ID if key=='plastic_crate_01' else import_fitted_prop(key,pack,f'{key}/{key}.glb').get_name()
    tag=service_prop_tag(key)
    place=fitted_asset_placement(tag)
    floor=DESCRIPTION['floor']
    records=[]
    for index,(x,y) in enumerate(sites,1):
        height=floor
        support='floor'
        if key in SERVICE_SHELF_ITEM_HEIGHT:
            shelves=[actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag(service_shelf_tag())]
            assert len(shelves)==len(sites)
            shelf_level=floor+SERVICE_SHELF_ITEM_HEIGHT[key]
            height=shelf_level
            if key!='plastic_crate_01':
                world=EDITOR.get_editor_world()
                hit=scan(world,(x,y,shelf_level+3),(x,y,shelf_level-3))
                assert hit and hit[9] in shelves,('Cannot reach the storage shelf',x,y)
                height=hit[5].z
            support=f'{ROOM}Shelf{index}'
        record,(actor,)=place(f'{key}_{index}',[asset_id],x,y,yaw=yaw,z=height,edge='center',
                              reason=reason,support=support)
        actor.set_actor_label(f'{DESCRIPTION["name"]} {key.replace("_"," ")} {index}')
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Furniture')
        records.append(record)
    (ROOT/f'AI/{ROOM.lower()}_{key}_layout.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def service_prop_tag(key):
    # Retain the tags on already tested props. This crate is shared by two rooms.
    prefix='MansionHousekeepingProp_' if ROOM=='CLEAN' else 'MansionServiceProp_'
    return prefix+key


def fit_staff_seating():
    group=fitted_asset_placement(STAFF_SEATING_TAG)
    z=DESCRIPTION['floor']
    table,table_actors=group('StaffBreakTable',['wooden_table_02_2k'],2500,779,z=z,
                             reason='Shared break or lunch table beside the hall-to-washroom path.')
    south,south_actors=group('StaffSouthChair',['dining_chair_02_1k'],2500,table['minimum_cm'][1]-14,z=z,
                               reason='A seat faces the table from the far end of the room.')
    north,north_actors=group('StaffNorthChair',['dining_chair_02_1k'],2500,table['maximum_cm'][1]+14,
                               yaw=180,z=z,edge='south',reason='A second seat faces the first across the table.')
    for actor in (*table_actors,*south_actors,*north_actors):
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path('Mansion/Anterooms/STAFF/Seating')
    (ROOT/'AI/staff_seating_layout.json').write_text(json.dumps([table,south,north],indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_cinema_seats():
    group=fitted_asset_placement(CINEMA_SEATING_TAG)
    layouts=[]
    floor=DESCRIPTION['floor']
    for row,x in enumerate((510,734),1):
        for seat,y in enumerate((485,610,735),1):
            name=f'CinemaRow{row}Seat{seat}'
            record,actors=group(name,['modern_arm_chair_01_1k'],x,y,yaw=90,z=floor,edge='south',
                                reason='Native leather seat facing the projection wall, with open side and row aisles.')
            for actor in actors:
                actor.set_actor_label(name)
                actor.set_folder_path('Mansion/Anterooms/CIN/Seating')
            layouts.append(record)
    (ROOT/'AI/cinema_seating_layout.json').write_text(json.dumps(layouts,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_cinema_screen():
    world=EDITOR.get_editor_world()
    editor=unreal.MaterialEditingLibrary
    for part,kind,color,roughness in zip(cinema_screen(DESCRIPTION),('ScreenFrame','ProjectionSurface'),
            ((.025,.022,.020),(.52,.53,.52)),(.68,.91)):
        install_part(part,kind)
        actor=mesh_actor(world,part['name'])
        material=room_finish_instance(LIB.load_asset(FINISHES[part['finish']]),kind,{
            'UseWorldXY':0.,'FinishColorContrast':.045,'FinishRoughnessMean':roughness,
            'FinishRoughnessContrast':.07,'FinishNormalContrast':.018,'DirtMaskStrength':.008})
        editor.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*color,1))
        editor.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        actor.static_mesh_component.set_material(0,material)
    save_installed_map()


def fit_cinema_projector():
    metal=LIB.load_asset(FINISHES['Metal'])
    editor=unreal.MaterialEditingLibrary
    materials={}
    for slot, color, roughness, metallic in (('Steel',(.14,.15,.155),.34,1.),
            ('Housing',(.22,.225,.23),.55,0.),('Optic',(.06,.125,.23),.11,.68)):
        instance=room_finish_instance(metal,'Projector'+slot,{'UseWorldXY':0.,'FinishColorContrast':.10,
            'FinishNormalContrast':.025,'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.12,
            'Metallic':metallic,'DirtMaskStrength':.014})
        editor.set_material_instance_vector_parameter_value(instance,'FinishColorMean',unreal.LinearColor(*color,1))
        editor.update_material_instance(instance)
        assert LIB.save_loaded_asset(instance)
        materials[slot]=instance
    mesh=import_mesh(CINEMA_PROJECTOR_NAME,'/Game/EchoProtocol/Mansion/Anterooms/Cinema')
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        mesh.set_material(index,materials[str(slot.material_slot_name)])
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/Cinema')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; Poly Haven Metal Plate 02, CC0-1.0')
    assert LIB.save_loaded_asset(mesh)
    for existing in ACTORS.get_all_level_actors():
        if existing.actor_has_tag(CINEMA_PROJECTOR_TAG) or existing.actor_has_tag(CINEMA_REAR_SPILL):
            assert ACTORS.destroy_actor(existing)
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*CINEMA_PROJECTOR_SITE,DESCRIPTION['ceiling']))
    actor.set_actor_label('Cinema ceiling-mounted projector')
    actor.set_folder_path('Mansion/Anterooms/CIN/Equipment')
    actor.tags=[CINEMA_PROJECTOR_TAG]
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    source,=[light for light in ACTORS.get_all_level_actors()
             if isinstance(light,unreal.RectLight) and light.actor_has_tag('MansionRoomLamp_CIN_3')]
    spill=ACTORS.spawn_actor_from_class(unreal.PointLight,source.get_actor_location()+V(0,0,-4.))
    spill.set_actor_label('Cinema rear ceiling diffuser spill')
    spill.set_folder_path('Mansion/Anterooms/CIN/Lighting')
    spill.tags=[CINEMA_REAR_SPILL]
    component=spill.get_component_by_class(unreal.PointLightComponent)
    for key,value in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity_units=unreal.LightUnits.LUMENS,
                          intensity=950.,use_temperature=True,temperature=3850.,cast_shadows=True,
                          source_radius=20.,attenuation_radius=540.).items():
        component.set_editor_property(key,value)
    save_installed_map()


def fit_cinema_speakers():
    mesh=import_mesh(CINEMA_SPEAKER_NAME,'/Game/EchoProtocol/Mansion/Anterooms/Cinema')
    metal=LIB.load_asset(FINISHES['Metal'])
    fabric=cinema_carpet_material()
    edit=unreal.MaterialEditingLibrary
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        name=str(slot.material_slot_name)
        values={'Steel':(metal,(.16,.17,.168),.53,1.),'Housing':(metal,(.11,.118,.117),.69,0.),
                'Fabric':(fabric,(.055,.056,.055),.9,0.)}
        base,color,roughness,metallic=values[name]
        material=room_finish_instance(base,'Speaker'+name,{'UseWorldXY':0.,'FinishColorContrast':.15,
            'FinishRoughnessMean':roughness,'FinishRoughnessContrast':.12,'FinishNormalContrast':.07,'Metallic':metallic})
        edit.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*color,1))
        edit.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        mesh.set_material(index,material)
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/Cinema')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; CC0-1.0 Poly Haven Metal Plate 02 and ambientCG Carpet 001')
    assert LIB.save_loaded_asset(mesh)
    for existing in ACTORS.get_all_level_actors():
        if existing.actor_has_tag(CINEMA_SPEAKER_TAG):assert ACTORS.destroy_actor(existing)
    for index,(label,x,y,yaw,_) in enumerate(CINEMA_SPEAKERS):
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,DESCRIPTION['floor']+196),unreal.Rotator(yaw=yaw))
        actor.set_actor_label('Cinema speaker - '+label)
        actor.set_folder_path('Mansion/Anterooms/CIN/Equipment')
        actor.tags=[CINEMA_SPEAKER_TAG,f'{CINEMA_SPEAKER_TAG}_{index}']
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_cinema_ceiling_fill():
    mesh=import_mesh(CINEMA_WASH_NAME,'/Game/EchoProtocol/Mansion/Anterooms/Cinema')
    edit=unreal.MaterialEditingLibrary
    colors={'Steel':(.14,.135,.126),'Housing':(.18,.162,.136),'Lens':(.67,.67,.62)}
    for index,slot in enumerate(mesh.get_editor_property('static_materials')):
        name=str(slot.material_slot_name)
        material=room_finish_instance(LIB.load_asset(FINISHES['Metal']),'Wash'+name,{'UseWorldXY':0.,
            'FinishColorContrast':.09,'FinishRoughnessMean':.59,'FinishRoughnessContrast':.13,
            'FinishNormalContrast':.04,'Metallic':1. if name=='Steel' else 0.})
        edit.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(*colors[name],1))
        edit.update_material_instance(material)
        assert LIB.save_loaded_asset(material)
        mesh.set_material(index,material)
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/Mansion/Cinema')
    LIB.set_metadata_tag(mesh,'AI_License','Project original; Poly Haven Metal Plate 02, CC0-1.0')
    assert LIB.save_loaded_asset(mesh)
    for existing in ACTORS.get_all_level_actors():
        if existing.actor_has_tag(CINEMA_WASH_TAG) or existing.actor_has_tag(CINEMA_REAR_SPILL):
            assert ACTORS.destroy_actor(existing)
    x,y,height=CINEMA_WASH_POINT
    z=DESCRIPTION['floor']+height
    fixture=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,z),unreal.Rotator(yaw=-90))
    fixture.set_actor_label('Cinema shielded ceiling light fixture')
    fixture.set_folder_path('Mansion/Anterooms/CIN/Lighting')
    fixture.tags=[CINEMA_WASH_TAG]
    assert fixture.static_mesh_component.set_static_mesh(mesh)
    fixture.static_mesh_component.set_collision_profile_name('BlockAll')
    light=ACTORS.spawn_actor_from_class(unreal.RectLight,V(x,y+11,z+9.4),unreal.Rotator(pitch=13,yaw=90))
    light.set_actor_label('Cinema shielded ceiling light')
    light.set_folder_path('Mansion/Anterooms/CIN/Lighting')
    light.tags=[CINEMA_WASH_TAG]
    component=light.get_component_by_class(unreal.RectLightComponent)
    for key,value in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity_units=unreal.LightUnits.LUMENS,
                          intensity=2250.,use_temperature=True,temperature=4000.,cast_shadows=True,
                          source_width=50.,source_height=5.,attenuation_radius=470.).items():
        component.set_editor_property(key,value)
    save_installed_map()


def fit_cinema_controller():
    group=fitted_asset_placement(CINEMA_TABLE_TAG)
    table,table_actors=group('CinemaControlTable',['modern_coffee_table_01_1k'],205,826,z=DESCRIPTION['floor'],
                             reason='Wall-side low table for the media controller, clear of the north aisle.')
    control,control_actors=group('CinemaController',['gamepad_1k'],204,759,z=table['maximum_cm'][2],
                                reason='Controller left on the table for the house cinema console.',support='CinemaControlTable')
    for actor in (*table_actors,*control_actors):
        actor.set_folder_path('Mansion/Anterooms/CIN/Controller')
    (ROOT/'AI/cinema_controller_layout.json').write_text(json.dumps([table,control],indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_staff_tabletop():
    group=fitted_asset_placement(STAFF_TABLETOP_TAG)
    table,=[actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag('GalleryGroup_StaffBreakTable')]
    center,half=table.get_actor_bounds(False)
    top=center.z+half.z
    mugs,mug_actors=group('StaffMugs',['CoffeeCart_01_mugs'],2475,775,z=top,support='StaffBreakTable',
                         reason='Staff mugs are kept together where they can be reached from the chairs.')
    notes,note_actors=group('StaffNotes',['binder_notebook_closed'],2522,766,yaw=90,z=top,support='StaffBreakTable',
                            reason='A closed notebook lies beside the mugs for shift handover notes.')
    for actor in (*mug_actors,*note_actors):
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path('Mansion/Anterooms/STAFF/Tabletop')
    (ROOT/'AI/staff_tabletop_layout.json').write_text(json.dumps([mugs,notes],indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def import_fitted_prop(key,pack,assembled=None):
    folder=f'/Game/Assets/PolyHaven/Props/{key}'
    source=ROOT/f'SourceArt/PolyHaven/{pack}'
    info,=[row for row in json.loads((source/'echowell_sources.json').read_text(encoding='utf-8')) if row['key']==key]
    assert info['license']=='CC0-1.0'
    x,y,z=info['dimensions_mm']
    expected=(*sorted((x/10,y/10)),z/10)

    def measured(mesh):
        bounds=mesh.get_bounding_box()
        size=bounds.max-bounds.min
        return (*sorted((size.x,size.y)),size.z)

    def published_size(mesh):
        return all(abs(actual-wanted)<1 for actual,wanted in zip(measured(mesh),expected))

    existing=[asset for path in LIB.list_assets(folder,recursive=True)
              if isinstance(asset:=LIB.load_asset(path),unreal.StaticMesh)]
    if not existing or not all(map(published_size,existing)):
        assert not existing or assembled,(key,'The unprocessed asset has the wrong unit scale')
        task=unreal.AssetImportTask()
        task.filename=str(source/(assembled or info['filename']))
        task.destination_path=folder
        task.automated=True
        task.save=True
        task.replace_existing=bool(existing)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    meshes=[]
    for path in LIB.list_assets(folder,recursive=True):
        asset=LIB.load_asset(path)
        LIB.set_metadata_tag(asset,'AI_Source',info['url'])
        LIB.set_metadata_tag(asset,'AI_License',info['license'])
        LIB.set_metadata_tag(asset,'AI_Desc',f'{info["name"]} by {info["author"]}. Assembled at source scale.')
        assert LIB.save_loaded_asset(asset)
        if isinstance(asset,unreal.StaticMesh):
            meshes.append(asset)
    mesh,=meshes
    assert published_size(mesh),(key,measured(mesh),expected)
    runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    return mesh


def fit_media_shelves():
    console_id=import_fitted_prop('gaming_console','MediaRoom','gaming_console/GamingConsole.glb').get_name()
    group=fitted_asset_placement(MEDIA_EQUIPMENT_TAG)
    z=DESCRIPTION['floor']
    shelves,shelf_actors=group('MediaEquipmentShelves',list(SPA_STORAGE_IDS),1850,414,yaw=180,z=z,edge='south',
                                reason='Open shelving keeps the theater equipment and its service aisle separate from the cinema.')
    shelf,=[actor for actor in shelf_actors if part_name(actor)==SPA_STORAGE_IDS[0]]
    world=EDITOR.get_editor_world()
    hit=scan(world,(1780,452,-168),(1780,452,-290),[item for item in shelf_actors if item!=shelf])
    assert hit and hit[9]==shelf,('No open shelf for the console',hit)
    player_height_shelf=hit[5].z
    console,console_actors=group('MediaConsole',[console_id],1780,469,yaw=0,z=player_height_shelf,
                                  support='MediaEquipmentShelves',reason='Console serves the adjacent cinema from a ventilated shelf.')
    for actor in (*shelf_actors,*console_actors):
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path('Mansion/Anterooms/MEDIA/Equipment')
    (ROOT/'AI/media_equipment_layout.json').write_text(json.dumps([shelves,console],indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def import_sketchfab_prop(folder,source_file,origin,credit):
    meshes=[asset for path in LIB.list_assets(folder,recursive=True)
            if isinstance(asset:=LIB.load_asset(path),unreal.StaticMesh)] if LIB.does_directory_exist(folder) else []
    if not meshes:
        task=unreal.AssetImportTask()
        task.filename=str(ROOT/source_file)
        task.destination_path=folder
        task.automated=True
        task.save=True
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    meshes=[]
    for path in LIB.list_assets(folder,recursive=True):
        asset=LIB.load_asset(path)
        LIB.set_metadata_tag(asset,'AI_Source',origin)
        LIB.set_metadata_tag(asset,'AI_License','CC-BY-4.0')
        LIB.set_metadata_tag(asset,'AI_Desc',credit)
        if isinstance(asset,unreal.StaticMesh):
            body=asset.get_editor_property('body_setup')
            body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            meshes.append(asset)
        assert LIB.save_loaded_asset(asset)
    mesh,=meshes
    return mesh


def fit_family_laundry_washer():
    mesh=import_sketchfab_prop(LAUNDRY_WASHER_FOLDER,'SourceArt/Sketchfab/MansionLaundry/FamilyWasher.glb',
                               LAUNDRY_WASHER_SOURCE,'Washing machine by RMrando. Original size and textures.')
    box=mesh.get_bounding_box()
    size=box.max-box.min
    assert (size-V(66.26,63.94,84)).length()<1,(size,mesh.get_path_name())
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(LAUNDRY_WASHER_TAG):assert ACTORS.destroy_actor(actor)
    x=2535+(box.min.x+box.max.x)*.5
    y=2385+box.min.y
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,DESCRIPTION['floor']-box.min.z),
                                        unreal.Rotator(yaw=180))
    actor.tags=[LAUNDRY_WASHER_TAG]
    actor.set_actor_label('Family laundry front-load washer')
    actor.set_folder_path('Mansion/Anterooms/LAUNDRY/Equipment')
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_guard_booth():
    mesh=import_sketchfab_prop(GUARD_BOOTH_FOLDER,'SourceArt/Sketchfab/MansionGuard/MansionGuardBooth.glb',
                              GUARD_BOOTH_SOURCE,'Security Booth / Cabina de seguridad, claudio. Original scale, with the door open.')
    bounds=mesh.get_bounding_box()
    assert abs(bounds.max.x-bounds.min.x-508.72)<.2
    assert abs(bounds.min.z+28.255)<.2 and abs(bounds.max.z-352.181)<.2
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(GUARD_BOOTH_TAG):assert ACTORS.destroy_actor(actor)
    booth=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(1580,-3050,0))
    booth.tags=[GUARD_BOOTH_TAG]
    booth.set_actor_label('Driveway guard booth')
    booth.set_folder_path('Mansion/Grounds/Guard Booth')
    assert booth.static_mesh_component.set_static_mesh(mesh)
    booth.static_mesh_component.set_collision_profile_name('BlockAll')
    install_part(PARTS['floor'],'guardfloor')
    save_installed_map()


def fit_driveway_gate():
    for key,part in PARTS.items():
        install_part(part,key)
    world=EDITOR.get_editor_world()
    finish=room_finish_instance(LIB.load_asset(FINISHES['Metal']),'PaintedSteel',{
        'UseWorldXY':0.,'FinishColorContrast':.15,'FinishNormalContrast':.17,
        'FinishRoughnessMean':.55,'Metallic':.86,'DirtMaskStrength':.012,
    })
    edit=unreal.MaterialEditingLibrary
    edit.set_material_instance_vector_parameter_value(finish,'FinishColorMean',unreal.LinearColor(.078,.085,.09,1))
    edit.update_material_instance(finish)
    assert LIB.save_loaded_asset(finish)
    apply_part_finish(world,PARTS['gates'],finish)
    save_installed_map()


def fit_garden_accents():
    world=EDITOR.get_editor_world()
    # The default Interchange path drops the three named UCX shapes in this FBX.
    unreal.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 0')
    try:
        tree=import_mesh('SM_MansionGardenTree',GARDEN_PACKAGE)
    finally:
        unreal.SystemLibrary.execute_console_command(world,'Interchange.FeatureFlags.Import.FBX 1')
    assert 400000<tree.get_num_triangles(0)<550000
    collision=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    hulls=collision.get_convex_collision_count(tree)
    assert hulls==3,('Tree trunk hulls',hulls)
    tree.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
    original,=[asset for path in LIB.list_assets('/Game/Assets/PolyHaven/Props/tree_small_02',recursive=True)
               if isinstance(asset:=LIB.load_asset(path),unreal.StaticMesh)]
    materials={material.get_name():material for i in range(len(original.get_editor_property('static_materials')))
               if (material:=original.get_material(i))}
    for i,slot in enumerate(tree.get_editor_property('static_materials')):
        label=str(slot.material_slot_name)
        tree.set_material(i,materials[label])
    LIB.set_metadata_tag(tree,'AI_Source',GARDEN_TREE_SOURCE)
    LIB.set_metadata_tag(tree,'AI_License','CC0-1.0')
    LIB.set_metadata_tag(tree,'AI_Desc','Tree Small 02 by Rico Cilliers, native lower-detail canopy with fitted trunk collision.')
    assert LIB.save_loaded_asset(tree)
    folder=GARDEN_PACKAGE+'/Boulder05'
    if not LIB.does_directory_exist(folder):
        task=unreal.AssetImportTask()
        task.filename=str(ROOT/'SourceArt/PolyHaven/MansionGrounds/boulder/namaqualand_boulder_05_1k.gltf')
        task.destination_path=folder
        task.automated=True
        task.save=True
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    rocks=[]
    for path in LIB.list_assets(folder,recursive=True):
        asset=LIB.load_asset(path)
        LIB.set_metadata_tag(asset,'AI_Source',GARDEN_ROCK_SOURCE)
        LIB.set_metadata_tag(asset,'AI_License','CC0-1.0')
        if isinstance(asset,unreal.StaticMesh):
            asset.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            rocks.append(asset)
        assert LIB.save_loaded_asset(asset)
    rock,=rocks
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(GARDEN_ACCENT_TAG):assert ACTORS.destroy_actor(actor)
    for name,kind,x,y,angle in GARDEN_SITES:
        mesh=tree if kind=='tree' else rock
        bottom=mesh.get_bounding_box().min.z
        height=scan(world,(x,y,310),(x,y,-420),[])
        assert height and isinstance(height[9],unreal.Landscape),(name,height)
        buried=7 if kind=='tree' else 10
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,height[5].z-bottom-buried),unreal.Rotator(yaw=angle))
        actor.tags=[GARDEN_ACCENT_TAG,'GardenAccent_'+kind]
        actor.set_actor_label(name)
        actor.set_folder_path('Mansion/Grounds/Planting')
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_north_lawn():
    world=EDITOR.get_editor_world()
    mesh=LIB.load_asset(GARDEN_PACKAGE+'/SM_MansionGardenTree')
    assert isinstance(mesh,unreal.StaticMesh)
    bottom=mesh.get_bounding_box().min.z
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(NORTH_TREE_TAG):
            assert ACTORS.destroy_actor(actor)
    for name,x,y,angle in NORTH_TREE_SITES:
        ground=scan(world,(x,y,350),(x,y,-450),[])
        assert ground and isinstance(ground[9],unreal.Landscape),(name,ground)
        position=V(x,y,ground[5].z-bottom-7)
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,position,unreal.Rotator(yaw=angle))
        actor.tags=[NORTH_TREE_TAG]
        actor.set_actor_label(name)
        actor.set_folder_path('Mansion/Grounds/North Lawn')
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_garden_stair():
    world=EDITOR.get_editor_world()
    kitchen=describe_room(PLAN,'KITCHEN')
    reimport_shared_structure({**kitchen['parts']['north'],'folder':'Anterooms'})
    for name in garden_stair.MESHES:
        mesh=import_mesh(name,'/Game/EchoProtocol/Mansion/Anterooms')
        slots=mesh.get_editor_property('static_materials')
        assert len(slots)==1,(name,slots)
        material='Pavers' if name==garden_stair.TREADS_MESH else 'Metal'
        mesh.set_material(0,LIB.load_asset(FINISHES[material]))
        assert LIB.save_loaded_asset(mesh)
        actor=next((item for item in ACTORS.get_all_level_actors()
                    if isinstance(item,unreal.StaticMeshActor) and part_name(item)==name),None)
        if actor is None:
            actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*garden_stair.ORIGIN))
        actor.set_actor_label(name[11:])
        actor.set_folder_path('Mansion/Grounds/Garden stairs')
        actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
        if name==garden_stair.RAMP_MESH:
            actor.set_actor_hidden_in_game(True)
            actor.static_mesh_component.set_editor_property('cast_shadow',False)
    save_installed_map()


def install_nearby_houses():
    source=ROOT/'SourceArt/Sketchfab/MansionNearbyHouse'
    invoice=json.loads((source/'native_fit.json').read_text(encoding='utf-8'))
    if not LIB.does_directory_exist(NEARBY_HOUSE_FOLDER):
        task=unreal.AssetImportTask()
        task.filename=str(source/'NearbyModernHouse.glb')
        task.destination_path=NEARBY_HOUSE_FOLDER
        task.automated=True
        task.save=True
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    package=[asset for path in LIB.list_assets(NEARBY_HOUSE_FOLDER,recursive=True)
             if (asset:=LIB.load_asset(path))]
    mesh,=[asset for asset in package if isinstance(asset,unreal.StaticMesh)]
    slots=mesh.get_editor_property('static_materials')
    assert mesh.get_num_triangles(0)>900 and len(slots)==6,(mesh.get_num_triangles(0),len(slots))
    mesh.get_editor_property('body_setup').set_editor_property(
        'collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    for asset in package:
        LIB.set_metadata_tag(asset,'AI_Source',invoice['source'])
        LIB.set_metadata_tag(asset,'AI_License','CC-BY-4.0')
        LIB.set_metadata_tag(asset,'AI_Desc',invoice['credit'])
        assert LIB.save_loaded_asset(asset)
    for key,part in PARTS.items():
        install_part(part,key)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(NEARBY_HOUSE_TAG):
            assert ACTORS.destroy_actor(actor)
    for i,(x,y,z,yaw) in enumerate(NEARBY_HOUSE_SITES,1):
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,z),unreal.Rotator(yaw=yaw))
        actor.tags=[NEARBY_HOUSE_TAG,f'MansionNearbyHouse{i}']
        actor.set_actor_label(f'Distant hillside residence {i}')
        actor.set_folder_path('Mansion/Grounds/Surroundings')
        actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def boundary_wall_records():
    return json.loads((ROOT/'SourceArt/MansionAnterooms/boundary_wall.json').read_text(encoding='utf-8'))


def install_boundary_wall():
    material=room_finish_instance(LIB.load_asset(FINISHES['Concrete']),'BoundaryStone',{
        'UseWorldXY':0.,'FinishColorContrast':.38,'FinishNormalContrast':.38,
        'FinishRoughnessMean':.82,'DirtMaskStrength':.055})
    editor=unreal.MaterialEditingLibrary
    editor.set_material_instance_vector_parameter_value(material,'FinishColorMean',unreal.LinearColor(.37,.33,.27,1))
    editor.update_material_instance(material)
    assert LIB.save_loaded_asset(material)
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(BOUNDARY_TAG):
            assert ACTORS.destroy_actor(actor)
    for record in boundary_wall_records():
        name=record['mesh']
        mesh=import_mesh(name,'/Game/EchoProtocol/Mansion/Anterooms')
        assert len(mesh.get_editor_property('static_materials'))==1
        mesh.set_material(0,material)
        assert LIB.save_loaded_asset(mesh)
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*record['origin']))
        actor.set_actor_label(name.removeprefix('SM_Mansion'))
        actor.set_folder_path('Mansion/Grounds/Boundary')
        actor.tags=[BOUNDARY_TAG]
        actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def service_road_parts():
    return json.loads((ROOT/'SourceArt/MansionAnterooms/service.json').read_text(encoding='utf-8'))['parts']


def install_service_road():
    materials={'asphalt':'/Game/Assets/PolyHaven/MansionFinishes/Hardscape/MI_Hardscape_Asphalt',
               'curb':FINISHES['Concrete']}
    for row in service_road_parts():
        name=row['name']
        mesh=import_mesh(name,'/Game/EchoProtocol/Mansion/Anterooms')
        assert len(mesh.get_editor_property('static_materials'))==1,name
        value=LIB.load_asset(materials[row['category']])
        assert value,name
        mesh.set_material(0,value)
        assert LIB.save_loaded_asset(mesh)
        actor=next((a for a in ACTORS.get_all_level_actors()
                    if isinstance(a,unreal.StaticMeshActor) and part_name(a)==name),None)
        if actor is None:
            actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*row['origin']))
        actor.set_actor_label(name.removeprefix('SM_Mansion'))
        actor.set_folder_path('Mansion/Grounds/Service Road')
        actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def install_outdoor_pool():
    world=EDITOR.get_editor_world()
    unreal.SystemLibrary.execute_console_command(world,'Faultline.EstateRegrade')
    shell=outdoor_pool.pool_shell()
    install_part(shell,'basin',location=shell['origin'])
    pool=outdoor_pool.water_part()
    name=pool['name']
    mesh=import_mesh(name,'/Game/EchoProtocol/Mansion/Anterooms/Pool')
    folder='/Game/EchoProtocol/Mansion/Anterooms/Pool'
    path=folder+'/MI_OutdoorPoolWater'
    material=LIB.load_asset(path) if LIB.does_asset_exist(path) else LIB.duplicate_asset(folder+'/MI_IndoorPoolWater',path)
    master=material.get_editor_property('parent')
    assert master.get_name()=='M_IndoorPoolWater'
    edit=unreal.MaterialEditingLibrary
    edit.update_material_instance(material)
    parameters={'WaterRoughness':.105,'RippleSpeed':1.04,'RippleStrength':.031}
    names={str(name) for name in edit.get_scalar_parameter_names(master)}
    assert names.issuperset(parameters),(names,parameters)
    for key,value in parameters.items():
        edit.set_material_instance_scalar_parameter_value(material,key,value)
    edit.update_material_instance(material)
    for key,value in parameters.items():
        assert abs(edit.get_material_instance_scalar_parameter_value(material,key)-value)<.001,key
    LIB.set_metadata_tag(material,'AI_Desc','Outdoor swimming pool, procedural water with a lower roughness and wind ripple control.')
    assert LIB.save_loaded_asset(material)
    mesh.set_material(0,material)
    assert LIB.save_loaded_asset(mesh)
    actor=next((item for item in ACTORS.get_all_level_actors()
                if item.actor_has_tag('MansionRoom_Y_POOL_OutdoorWater')),None)
    if not actor:
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*pool['origin']))
    actor.set_actor_label('Outdoor pool water')
    actor.set_folder_path('Mansion/Grounds/Pool')
    actor.tags=['MansionRoom_Y_POOL_OutdoorWater']
    actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('NoCollision')
    save_installed_map()


def fit_poolhouse():
    for key,part in poolhouse.parts().items():
        install_part(part,key,location=poolhouse.ORIGIN)
    label='MansionPoolHouseProviderFrame'
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(label):
            assert ACTORS.destroy_actor(actor)
    window=LIB.load_asset(SKYLIGHT_MESH)
    assert LIB.get_metadata_tag(window,'AI_License')=='CC0-1.0'
    bb=window.get_bounding_box()
    center=(bb.max+bb.min)*.5
    components=[
        (window,V(x-center.x,4184-center.y,poolhouse.WINDOW_BOTTOM-5-bb.min.z),f'Pool house window {i}')
        for i,x in enumerate(poolhouse.WINDOW_X,1)
    ]
    frame=LIB.load_asset('/Game/Assets/PolyHaven/MansionGallery/Frames/SM_PH_GalleryFrame_180')
    assert LIB.get_metadata_tag(frame,'AI_License')=='CC0-1.0'
    components.append((frame,V(sum(poolhouse.PORTAL)/2,4184,poolhouse.FLOOR),'Pool house wide entry frame'))
    for mesh,point,title in components:
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,point)
        actor.tags=[label]
        actor.set_actor_label(title)
        actor.set_folder_path('Mansion/Grounds/Pool House')
        actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_poolhouse_bench():
    tag='MansionPoolHouseTowelBench'
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):
            assert ACTORS.destroy_actor(actor)
    floor=poolhouse.FLOOR
    for kind,locations in (('Support',((-1792,4715,floor),(-1648,4715,floor))),
                           ('Seat',((-1720,4715,floor+45),))):
        asset=f'{CHANGING_BENCH_FOLDER}/SM_ChangingBench{kind}'
        mesh=LIB.load_asset(asset)
        assert LIB.get_metadata_tag(mesh,'AI_License')=='CC0-1.0'
        box=mesh.get_bounding_box()
        center=(box.max+box.min)*.5
        for index,(x,y,z) in enumerate(locations,1):
            actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x-center.x,y-center.y,z-box.min.z))
            actor.tags=[tag]
            actor.set_actor_label(f'Pool house bench {kind.lower()} {index}')
            actor.set_folder_path('Mansion/Grounds/Pool House/Fittings')
            actor.static_mesh_component.set_static_mesh(mesh)
            actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_family_laundry_basket():
    group=fitted_asset_placement(LAUNDRY_BASKET_TAG)
    washer,=[actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag(LAUNDRY_WASHER_TAG)]
    center,extent=washer.get_actor_bounds(False)
    record,(basket,)=group('LaundryBasket',['wicker_basket_01_1k'],center.x,center.y,
                          edge='center',z=center.z+extent.z,support='FamilyWasher',
                          reason='The basket is ready for unloading the washer and stays out of the aisle.')
    basket.set_actor_label('Laundry folding basket')
    basket.set_folder_path('Mansion/Anterooms/LAUNDRY/Equipment')
    (ROOT/'AI/laundry_basket_layout.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_media_equipment_rack():
    path='/Game/EchoProtocol/Mansion/Anterooms/Monitoring/SM_Mansion_MonitoringRack'
    mesh=LIB.load_asset(path)
    assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12,path
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(MEDIA_RACK_TAG):assert ACTORS.destroy_actor(actor)
    x,y=MEDIA_RACK_SITE
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,DESCRIPTION['floor']),unreal.Rotator(yaw=-90))
    actor.tags=[MEDIA_RACK_TAG]
    actor.set_actor_label('Media room theater equipment rack')
    actor.set_folder_path('Mansion/Anterooms/MEDIA/Equipment')
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_media_accessories():
    pad_id=import_fitted_prop('gamepad','MediaRoom').get_name()
    group=fitted_asset_placement(MEDIA_ACCESSORIES_TAG)
    shelf,=[actor for actor in ACTORS.get_all_level_actors()
            if actor.actor_has_tag(MEDIA_EQUIPMENT_TAG) and part_name(actor)==SPA_STORAGE_IDS[0]]
    world=EDITOR.get_editor_world()
    cases=(
        ('SpareGamepad',pad_id,1900,478,-170,'A spare wired controller is stored beside the devices.'),
        ('MediaServiceNotes','binder_notebook_closed',1950,462,-170,'The notebook keeps the cinema equipment service notes with the spare parts.'),
    )
    records=[]
    for name,model,x,back,high,reason in cases:
        hit=scan(world,(x,450,high),(x,450,-280),[])
        assert hit and hit[9]==shelf,('No shelf support',name,hit)
        record,actors=group(name,[model],x,back,z=hit[5].z,support='MediaEquipmentShelves',reason=reason)
        records.append(record)
        for actor in actors:
            actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
            actor.set_folder_path('Mansion/Anterooms/MEDIA/Equipment')
    (ROOT/'AI/media_accessories_layout.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_wine_furniture():
    rack=import_fitted_prop('steel_frame_shelves_01','WineRoom','steel_frame_shelves_01/steel_frame_shelves_01_1k.glb')
    bounds=rack.get_bounding_box()
    size=bounds.max-bounds.min
    shelf_angle=90 if size.x>size.y else 0
    group=fitted_asset_placement(WINE_FURNITURE_TAG)
    z=DESCRIPTION['floor']
    specs=(
        ('WineSouthShelves',rack.get_name(),1040,665,shelf_angle,'Floor-standing shelves organize the wall-side bottle collection.'),
        ('WineNorthShelves',rack.get_name(),1040,900,shelf_angle,'More stock stays on the west wall outside the tasting aisle.'),
        ('WineTastingTable','wooden_table_02_2k',1528,575,0,'The wall-side table is used to select, inspect and pour bottles.'),
    )
    layout=[]
    for name,model,x,y,yaw,reason in specs:
        record,actors=group(name,[model],x,y,yaw=yaw,z=z,reason=reason)
        layout.append(record)
        for actor in actors:
            actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
            actor.set_folder_path('Mansion/Anterooms/WINE/Furniture')
    (ROOT/'AI/wine_furniture_layout.json').write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_wine_bottles():
    stock=import_fitted_prop('wine_bottles_01','WineRoom','wine_bottles_01/WineBottles.glb')
    bounds=stock.get_bounding_box()
    size=bounds.max-bounds.min
    shelf_angle,table_angle=(90,0) if size.x>size.y else (0,90)
    group=fitted_asset_placement(WINE_BOTTLES_TAG)
    supports={key:next(actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag('GalleryGroup_'+key))
              for key in ('WineSouthShelves','WineNorthShelves','WineTastingTable')}
    world=EDITOR.get_editor_world()
    placements=(
        ('WineSouthStock','WineSouthShelves',1040,646,shelf_angle,-217,'A short row of ready-to-serve bottles sits on the south shelf.'),
        ('WineNorthStock','WineNorthShelves',1040,881,shelf_angle,-252,'A second row of stock sits on the north shelves at a different height.'),
        ('WineTastingSelection','WineTastingTable',1528,563,table_angle,-270,'A few prepared bottles are within reach for the next tasting.'),
    )
    records=[]
    for name,support,x,y,yaw,first,reason in placements:
        check_y=y-4 if support=='WineTastingTable' else y-34
        hit=scan(world,(x,check_y,first),(x,check_y,-335),[])
        assert hit and hit[9]==supports[support],('Bottle group support',name,hit)
        record,actors=group(name,[stock.get_name()],x,y,yaw=yaw,z=hit[5].z,support=support,reason=reason)
        records.append(record)
        for actor in actors:
            actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
            actor.set_folder_path('Mansion/Anterooms/WINE/Bottles')
    (ROOT/'AI/wine_bottles_layout.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_linen_storage():
    group=fitted_asset_placement(LINEN_STORAGE_TAG)
    z=DESCRIPTION['floor']
    rack,=[asset for path in LIB.list_assets('/Game/Assets/PolyHaven/Props/steel_frame_shelves_01',recursive=True)
           if isinstance(asset:=LIB.load_asset(path),unreal.StaticMesh)]
    bounds=rack.get_bounding_box()
    size=bounds.max-bounds.min
    shelf_angle=-90 if size.x>size.y else 180
    cabinet,cabinet_actors=group('LinenCupboard',[
        'modern_wooden_cabinet_body','modern_wooden_cabinet_door_l','modern_wooden_cabinet_door_r',
    ],3140,827,yaw=-90,z=z,reason='Closed cupboards face the linen aisle and keep the folded supplies clean.')
    for actor in cabinet_actors:actor.tags=[*actor.tags,'MansionLinenDoorsFaceAisle']
    shelves,shelf_actors=group('LinenOpenShelves',[rack.get_name()],3569,813,yaw=shelf_angle,z=z,
                               reason='The open shelves provide quick access to sorting baskets.')
    for actor in (*cabinet_actors,*shelf_actors):
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path('Mansion/Anterooms/TOWEL/Storage')
    (ROOT/'AI/linen_storage_layout.json').write_text(json.dumps([cabinet,shelves],indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_linen_baskets():
    basket=import_fitted_prop('wicker_basket_01','LinenRoom')
    group=fitted_asset_placement(LINEN_BASKETS_TAG)
    world=EDITOR.get_editor_world()
    bounds=basket.get_bounding_box()
    size=bounds.max-bounds.min
    angle=90 if size.x>size.y else 0
    placements=(
        ('LinenPickupBasket','LinenCupboard',3140,696,-265,'A basket on the cupboard holds folded linens ready to carry.'),
        ('LinenSortingBasket','LinenOpenShelves',3569,773,-210,'A spare sorting basket belongs beside the open shelves.'),
    )
    layout=[]
    for name,support,x,y,start,reason in placements:
        hit=scan(world,(x,y-16,start),(x,y-16,-337),[])
        assert hit and hit[9].actor_has_tag('GalleryGroup_'+support),('Linen basket support',name,hit)
        record,actors=group(name,[basket.get_name()],x,y,yaw=angle,z=hit[5].z,support=support,reason=reason)
        layout.append(record)
        for actor in actors:
            actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
            actor.set_folder_path('Mansion/Anterooms/TOWEL/Baskets')
    (ROOT/'AI/linen_baskets_layout.json').write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_spa_shelves():
    source=(ROOT/'AI/scripts/place_gallery_furniture.py').read_text(encoding='utf-8-sig')
    source=source[:source.index("if STAGE!='comparison':")]
    source=re.sub(r'^STAGE=.*$',"STAGE='spa-storage'",source,flags=re.M)
    placement={}
    exec(compile(source,'place_gallery_furniture.py','exec'),placement)
    placement['TAG']=SPA_STORAGE_TAG
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(SPA_STORAGE_TAG):
            assert ACTORS.destroy_actor(actor)
    record,actors=placement['group']('SpaLinenShelves',list(SPA_STORAGE_IDS),2240,2114,180,
                                      z=DESCRIPTION['floor'],edge='south',
                                      reason='Supplies and folded towels stay beside the treatment-room entrance and out of its walking path.')
    for actor in actors:
        actor.set_actor_label(actor.get_actor_label().removeprefix('Gallery_'))
        actor.set_folder_path('Mansion/Anterooms/WELL_STORE/Furniture')
    (ROOT/'AI/spa_storage_layout.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    save_installed_map()


def fit_spa_store_linen():
    mesh=LIB.load_asset('/Game/EchoProtocol/Mansion/Anterooms/Pool/SM_Mansion_IndoorPoolTowels')
    assert mesh and mesh.get_num_triangles(0)>12
    actors=ACTORS.get_all_level_actors()
    assert any(actor.actor_has_tag(SPA_STORAGE_TAG) and part_name(actor)==SPA_STORAGE_IDS[0] for actor in actors)
    for actor in actors:
        if actor.actor_has_tag(SPA_STORE_LINEN):assert ACTORS.destroy_actor(actor)
    for index,(x,y,z) in enumerate(SPA_STORE_LINEN_SITES,1):
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,z),unreal.Rotator(yaw=4*index))
        actor.set_actor_label(f'Spa store folded towels {index}')
        actor.set_folder_path('Mansion/Anterooms/WELL_STORE/Linen')
        actor.tags=[SPA_STORE_LINEN,f'{SPA_STORE_LINEN}_{index}']
        assert actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def fit_entry_skylights():
    window=LIB.load_asset(SKYLIGHT_MESH)
    assert isinstance(window,unreal.StaticMesh)
    assert LIB.get_metadata_tag(window,'AI_License')=='CC0-1.0'
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(SKYLIGHT_TAG):assert ACTORS.destroy_actor(actor)
    for index,(x,y) in enumerate(ENTRY_SKYLIGHTS,1):
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,740),unreal.Rotator(roll=90))
        actor.set_actor_label(f'Entrance rooflight {index:02d}')
        actor.set_folder_path('Mansion/Roof/EntranceGlazing')
        actor.tags=[SKYLIGHT_TAG,f'{SKYLIGHT_TAG}_{index:02d}']
        component=actor.static_mesh_component
        assert component.set_static_mesh(window)
        component.set_collision_profile_name('BlockAll')
        center,extent=actor.get_actor_bounds(False)
        for actual,expected in zip((extent.x*2,extent.y*2,extent.z*2),(212,230,39)):
            assert abs(actual-expected)<1,(actual,expected)
        target=V(x,y,739+extent.z)
        assert actor.set_actor_location(actor.get_actor_location()+target-center,False,True)


def fit_door(terrace=False):
    assert terrace or DESCRIPTION['entry_room']!='PUBLIC'
    lo,hi=DESCRIPTION['door']
    if terrace:lo,hi=1130,1370
    width=round(hi-lo)
    name=f'SM_PH_GalleryFrame_{width}'
    folder='/Game/Assets/PolyHaven/MansionGallery/Frames'
    path=f'{folder}/{name}'
    source='https://polyhaven.com/a/modular_urban_apartments_facade'
    if not LIB.does_asset_exist(path):
        task=unreal.AssetImportTask()
        task.filename=str(ROOT/'SourceArt/MansionAnterooms'/f'{name}.fbx')
        task.destination_path=folder
        task.destination_name=name
        task.automated=True
        task.replace_existing=False
        options=unreal.FbxImportUI()
        options.set_editor_property('automated_import_should_detect_type',False)
        options.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
        options.set_editor_property('import_mesh',True)
        options.set_editor_property('import_materials',False)
        options.set_editor_property('import_textures',False)
        options.static_mesh_import_data.set_editor_property('combine_meshes',True)
        options.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
        task.options=options
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        mesh=LIB.load_asset(path)
        assert isinstance(mesh,unreal.StaticMesh),path
        source_frame=LIB.load_asset('/Game/Assets/PolyHaven/MansionPilot/Facade/SM_Pilot_DoorFrame')
        assert source_frame and LIB.get_metadata_tag(source_frame,'AI_Source')==source
        for i,_ in enumerate(mesh.get_editor_property('static_materials')):
            mesh.set_material(i,source_frame.get_material(0))
        body=mesh.get_editor_property('body_setup')
        body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        body.set_editor_property('double_sided_geometry',True)
        LIB.set_metadata_tag(mesh,'AI_Source',source)
        LIB.set_metadata_tag(mesh,'AI_License','CC0-1.0')
        LIB.set_metadata_tag(mesh,'AI_Desc','Native Poly Haven jambs and cut header without rescaling')
        assert LIB.save_loaded_asset(mesh)
    mesh=LIB.load_asset(path)
    assert LIB.get_metadata_tag(mesh,'AI_Source')==source and LIB.get_metadata_tag(mesh,'AI_License')=='CC0-1.0'
    yaw=90. if DOOR_AXIS==0 and not terrace else 0.
    floor=DESCRIPTION['floor']
    placements=[(ROOM,(*door_point((lo+hi)/2,EDGE-7.5),floor))]
    if terrace:placements=[('LIVING_Terrace',(1250,2811.5,floor))]
    if ROOM in ('LIFT','F1_LIFT','PLANT_R'):
        rear=DESCRIPTION['rear_opening']
        assert abs(rear[1]-rear[0]-width)<.01
        placements.append((ROOM+'_Rear',(sum(rear)/2,DESCRIPTION['room'][3]-7.5,floor)))
    if ROOM=='G_SVC':
        upper=round(PLAN['rooms']['F1']['z']*100)
        placements.extend((
            ('G_SVC_UpStart',(sum(GROUND_STARTS[1])/2,EDGE-7.5,floor)),
            ('G_SVC_UpperExit',(sum(UPPER_EXIT)/2,EDGE-7.5,upper)),
        ))
    if ROOM=='F1_SVC':
        roof=round(PLAN['rooms']['R']['z']*100)
        placements=[
            ('F1_SVC_UpStart',(sum(GROUND_STARTS[1])/2,EDGE-7.5,floor)),
            ('F1_SVC_RoofExit',(sum(ROOF_EXIT)/2,1362.5,roof)),
        ]
    for key,location in placements:
        tag='MansionRoomFrame_'+key
        for actor in ACTORS.get_all_level_actors():
            if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*location),unreal.Rotator(yaw=yaw))
        actor.set_actor_label(f'{DESCRIPTION["name"]} fitted door frame {key}')
        actor.set_folder_path('Mansion/Anterooms/'+ROOM)
        actor.tags=[tag]
        actor.static_mesh_component.set_static_mesh(mesh)
        actor.static_mesh_component.set_collision_profile_name('BlockAll')
    save_installed_map()


def install_service_stair_flights(flight,height_offset,tag):
    path=ROOT/'SourceArt/MansionPilot/geometry.json'
    pilot=json.loads(path.read_text(encoding='utf-8'))
    stem=f'SM_Pilot_{flight}_'
    modules=[record for record in pilot if record['name'].startswith(stem)]
    assert len(modules)==10
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag(tag):assert ACTORS.destroy_actor(actor)
    for record in modules:
        label=record['name']
        mesh=LIB.load_asset(f'/Game/EchoProtocol/Mansion/Pilot/{label}')
        assert isinstance(mesh,unreal.StaticMesh),label
        x,y,z=record['origin_cm']
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(2800-y,1370+x-400,z+height_offset),unreal.Rotator(yaw=90))
        actor.set_actor_label(f'{tag}_{label.removeprefix(stem)}')
        actor.set_folder_path('Mansion/Anterooms/'+ROOM)
        actor.tags=[tag]
        component=actor.static_mesh_component
        assert component.set_static_mesh(mesh)
        component.set_collision_profile_name('BlockAll')


def scan(world,start,end,ignore=()):
    hit=unreal.SystemLibrary.line_trace_single_by_profile(world,V(*start),V(*end),'Pawn',True,
                                                         list(ignore),unreal.DrawDebugTrace.NONE,True)
    RESULT['probes']+=1
    return hit.to_tuple() if hit else None


def require(hit,expected,label):
    if hit is None or hit[9] not in expected:
        actual=part_name(hit[9]) if hit else 'no hit'
        names=', '.join(part_name(actor) for actor in expected)
        RESULT['gaps'].append(f'{label}. Expected {names}. Read {actual}.')


def part_name(actor):
    if isinstance(actor,unreal.StaticMeshActor) and actor.static_mesh_component.static_mesh:
        return actor.static_mesh_component.static_mesh.get_name()
    return actor.get_name()


def audit_staff_lift_floor(world,player):
    z=DESCRIPTION['floor']
    floor=mesh_actor(world,PARTS['floor']['name'])
    guard_spec=ground_shaft_guard(z)
    guard=mesh_actor(world,guard_spec['name'])
    hall=mesh_actor(world,DESCRIPTION['approach'])
    left,front,right,back=SHAFT
    ignored=[player,guard]
    for x in range(2815,3090,17):
        for y in range(1310,1840,21):
            hit=scan(world,(x,y,z+6),(x,y,z-1),ignored)
            if left<x<right and front<y<back:
                assert not hit,('Deck fills the intended shaft opening',x,y)
            else:
                require(hit,[floor],f'Lift deck X{x} Y{y}')
                if hit:assert abs(hit[5].z-z)<.25
    for x in range(2871,2949,8):
        for y in (1294,1299.75,1300.25,1307):
            hit=scan(world,(x,y,z+5),(x,y,z-6),ignored)
            require(hit,[hall if y<1300 else floor],f'Lift sill at X{x} Y{y:g}')
            if hit:assert abs(hit[5].z-z)<.25
    for x in range(left,right+1,25):
        for a,b in ((front-14,front+6),(back+14,back-6)):
            hit=scan(world,(x,a,z+102),(x,b,z+102),[player])
            require(hit,[guard],f'Lift rail X{x} Y{a}')
    for y in range(front,back+1,25):
        for a,b in ((left-14,left+6),(right+14,right-6)):
            hit=scan(world,(a,y,z+102),(b,y,z+102),[player])
            require(hit,[guard],f'Lift rail X{a} Y{y}')
    for bounds in guard_spec['pieces'][-8:]:
        x,y=(bounds[0]+bounds[3])/2,(bounds[1]+bounds[4])/2
        hit=scan(world,(x,y,z+5),(x,y,z-6),ignored)
        require(hit,[floor],f'Lift guard post bears on deck X{x} Y{y}')
        if hit:assert abs(hit[5].z-z)<.25
    if ROOM=='F1_LIFT':
        rear_hall=mesh_actor(world,'SM_Mansion_StaffLockersCeiling')
        for x in (3007,3010,3025,3040):
            for y in (1838,1849.75,1850.25,1862):
                hit=scan(world,(x,y,z+5),(x,y,z-6),ignored)
                require(hit,[floor if y<1850 else rear_hall],f'Upper lift rear sill X{x} Y{y:g}')
                if hit:assert abs(hit[5].z-z)<.25


def audit_staff_lift_wall(side,world,player):
    floor=DESCRIPTION['floor']
    target=PARTS[side]
    expected=[mesh_actor(world,name) for name in (target['name'],*target.get('others',[]))]
    guard=mesh_actor(world,ground_shaft_guard(floor)['name'])
    spans={
        'north':((2824,3081),1815,1854,False),
        'east':((1324,1830),3065,3105,True),
        'south':((2824,3081),1326,1285,False),
        'west':((1324,1830),2846,2790,True),
    }
    (start,end),near,far,vertical=spans[side]
    cuts=target.get('cuts',())
    jambs={edge for cut in cuts for edge in ((cut[1],cut[4]) if vertical else (cut[0],cut[3]))}
    stations=[at for value in range(start,end,25) for at in
              ((value-.5,value+.5) if value in jambs else (value,))]
    if side=='north' and ROOM=='G_LIFT':
        stations.extend((2999.65,3000.35))
    for t in stations:
        for z in (floor+offset for offset in (4,94,103,108,*range(118,DESCRIPTION['ceiling']-floor+1,25))):
            a,b=((near,t,z),(far,t,z)) if vertical else ((t,near,z),(t,far,z))
            hit=scan(world,a,b,[player,guard])
            dim=1 if vertical else 0
            if any(cut[dim]<t<cut[dim+3] and cut[2]<z<cut[5] for cut in cuts):
                assert not hit,('Ground lift opening blocked',side,t,z)
            else:
                require(hit,expected,f'Lift wall {side} X{a[0]} Y{a[1]} Z{z}')


def audit_staff_lift_enclosure(step,world,player):
    floor=DESCRIPTION['floor']
    if step=='edgewalls':
        for pair,inside,outside in (
            (('west','south'),(2826,1325),(2798,1284)),
            (('west','north'),(2826,1825),(2798,1854)),
            (('east','south'),(3073,1325),(3110,1284)),
            (('east','north'),(3073,1825),(3108,1854)),
        ):
            walls=[mesh_actor(world,name) for side in pair for name in
                   (PARTS[side]['name'],*PARTS[side].get('others',[]))]
            for z in range(floor+10,DESCRIPTION['ceiling']-9,25):
                require(scan(world,(*inside,z),(*outside,z),[player]),walls,f'Lift corner {pair} at Z{z}')
        return
    if step in ('ceiling','edgetop'):
        ceiling=mesh_actor(world,PARTS['ceiling']['name'])
        underside=DESCRIPTION['ceiling']
        upper=underside+25
        guard_spec=ground_shaft_guard(upper)
        guard=mesh_actor(world,guard_spec['name'])
        walls=[mesh_actor(world,name) for side in ('north','east','south','west') for name in
               (PARTS[side]['name'],*PARTS[side].get('others',[]))]
        left,front,right,back=SHAFT
        if step=='ceiling':
            stations=((x,y) for x in range(2815,3090,25) for y in range(1312,1840,25))
        else:
            south_sample=1305 if ROOM=='G_LIFT' else 1313
            stations=([(x,y) for x in range(2815,3090,25) for y in (south_sample,1845,front-2,back+2)]
                      +[(x,y) for x in (2812,3087,left-2,right+2) for y in range(1315,1835,25)])
        for x,y in stations:
            hit=scan(world,(x,y,underside-7),(x,y,underside+6),[player,*walls])
            if left<x<right and front<y<back:
                assert not hit,('Lift ceiling crosses the shaft',x,y)
            else:
                require(hit,[ceiling],f'Lift ceiling at X{x} Y{y}')
                if hit:assert abs(hit[5].z-underside)<.25
        for y in range(front,back+1,25):
            require(scan(world,(right+15,y,upper+102),(right-5,y,upper+102),[player]),
                    [guard],f'Upper lift fall guard at Y{y}')
        for bounds in guard_spec['pieces'][-8:]:
            x,y=(bounds[0]+bounds[3])/2,(bounds[1]+bounds[4])/2
            hit=scan(world,(x,y,upper+5),(x,y,upper-7),[player,guard])
            require(hit,[ceiling],f'Upper lift guard touches the deck at X{x} Y{y}')
            if hit:assert abs(hit[5].z-upper)<.25
        return
    if step in ('door','walk'):
        placements=[(ROOM,2910,1300)]
        if ROOM=='F1_LIFT':
            placements.append((ROOM+'_Rear',3010,1850))
        actors=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
        for key,x,threshold in placements:
            frame,=[actor for actor in actors if actor.actor_has_tag('MansionRoomFrame_'+key)]
            assert frame.static_mesh_component.static_mesh.get_name()=='SM_PH_GalleryFrame_100'
            assert str(frame.static_mesh_component.get_collision_profile_name())=='BlockAll'
            point=frame.get_actor_location()
            assert abs(point.x-x)<.1 and abs(point.y-threshold)<=10 and point.z==floor
            for z in (floor+55,floor+110,floor+175):
                hits=[scan(world,(x,point.y,z),(x+offset,point.y,z),[player]) for offset in (-70,70)]
                assert all(hit and hit[9]==frame for hit in hits),hits
                assert abs(hits[1][5].x-hits[0][5].x-90)<.3,hits
        RESULT['clear_frame_cm']=90


def check_family_terrace(world,player):
    x0,y0,x1,y1=suite_floor_extents(DESCRIPTION)
    z=DESCRIPTION['floor']
    interior=mesh_actor(world,'SM_Mansion_DiningRoomCeiling')
    terrace=mesh_actor(world,PARTS['floor']['name'])
    roof=mesh_actor(world,'SM_Mansion_FamilyPatioRoof')
    component=terrace.static_mesh_component
    slot,=[i for i,item in enumerate(component.static_mesh.get_editor_property('static_materials'))
           if str(item.material_slot_name)=='PlanFloor_TER_F']
    material=component.get_material(slot)
    assert material.get_name()=='MI_FamilyTerraceFloor' and material.get_path_name().startswith('/Game/Assets/PolyHaven/')
    receipt=json.loads(suite_floor_receipt().read_text(encoding='utf-8'))
    area=receipt['areas_m2'][ROOM]
    assert abs(area-(x1-x0)*(y1-y0)/10000)<.01
    guard=mesh_actor(world,PARTS['edge']['name']) if STEP in ('edge','walk','lightcheck') else None
    for x in range(x0+15,x1-10,25):
        for y in range(y0+10,y1-12,25):
            hit=scan(world,(x,y,z+6),(x,y,z-10),[player])
            require(hit,[terrace],f'Open terrace surface at X{x} Y{y}')
            if hit:assert abs(hit[5].z-z)<.25
        for y in (y0+20,2510,2700,y1-12):
            require(scan(world,(x,y,676),(x,y,700),[player]),[roof],'Patio roof above the walkable terrace')
        if guard:
            for h in (1,26,51,76,103):
                hit=scan(world,(x,y1-25,z+h),(x,y1+20,z+h),[player])
                if PLAN.get(garden_stair.OPEN_FLAG) and 2191<x<2340:
                    assert not hit or hit[9]!=guard,('Garden stair opening',x,z+h)
                else:
                    require(hit,[guard],f'North guarding at X{x} Z{z+h}')
            base=scan(world,(x,y1,z+6),(x,y1,z-8),[player,guard])
            require(base,[terrace],f'Parapet footing at X{x}')
            if base:assert abs(base[5].z-z)<.25
    if STEP in ('walk','lightcheck'):
        frame,=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                if actor.actor_has_tag('MansionRoomFrame_TER_F')]
        assert frame.get_actor_scale3d()==V(1,1,1)
        assert str(frame.static_mesh_component.get_collision_profile_name())=='BlockAll'
        position=frame.get_actor_location()
        for h in (25,90,160,200):
            sides=[scan(world,(2150,position.y,z+h),(x,position.y,z+h),[player]) for x in (2045,2255)]
            assert all(hit and hit[9]==frame for hit in sides),sides
            assert abs(sides[1][5].x-sides[0][5].x-170)<.4,sides
        for x in range(2085,2220,20):
            for y in (2270,2290,2309.65,2310,2310.35,2320,2340):
                hit=scan(world,(x,y,z+5),(x,y,z-9),[player,frame])
                require(hit,[interior,terrace],f'Lounge to terrace threshold at X{x} Y{y:g}')
                if hit:assert abs(hit[5].z-z)<.2
        RESULT['clear_frame_cm']=170
    if STEP=='lightcheck':
        lamps=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
               if actor.actor_has_tag('MansionRoomLamp_TER_F')]
        verify_lights(world,[player,*lamps],lamps,[roof])
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_service_terrace(world,player):
    x0,y0,x1,y1=DESCRIPTION['room']
    z=DESCRIPTION['floor']
    slabs=[mesh_actor(world,part['name']) for part in service_terrace_decks(PLAN)]
    supports=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
              if part_name(actor)=='SM_Mansion_EastPatioFrame']
    pavers=f"{FINISHES['Pavers']}.{FINISHES['Pavers'].rsplit('/',1)[-1]}"
    manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
    source,=[asset for asset in manifest if asset['path']==pavers]
    assert (source['source'],source['license'])==('https://polyhaven.com/a/square_concrete_pavers','CC0-1.0')
    for slab in slabs:
        component=slab.static_mesh_component
        assert any(component.get_material(i).get_path_name()==pavers for i in range(component.get_num_materials()))

    def floor_at(x,y):
        hit=scan(world,(x,y,z+5),(x,y,z-10),[player,*supports])
        require(hit,slabs,f'Terrace floor X{x:g} Y{y:g}')
        if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5].z)

    for x in range(x0+16,x1-10,25):
        for y in range(y0+40,y1-8,25):
            floor_at(x,y)
        for y in (2299.6,2300.,2300.4):
            floor_at(x,y)
    for y in range(2315,y1-12,21):
        for x in (3199.6,3200.,3200.4):
            floor_at(x,y)

    if STEP in ('edge','walk','light'):
        guard=mesh_actor(world,PARTS['edge']['name'])
        wall_bearings=[mesh_actor(world,name) for name in ('SM_Mansion_ServiceUtilityEast','SM_Mansion_MainPantryNorth')]
        for start,end in [*(([x1-28,y],[x1+28,y]) for y in range(y0+40,y1+1,25)),
                          *(([x,y1-28],[x,y1+28]) for x in range(x0+12,x1+1,25))]:
            for h in (1,25,50,75,103):
                require(scan(world,(*start,z+h),(*end,z+h),[player,*supports]),[guard],f'Parapet edge {start} at {h} cm')
        for x,y in [(x1+5,y) for y in range(y0+38,y1-4,25)]+[(x,y1+5) for x in range(x0+12,x1,25)]:
            hit=scan(world,(x,y,z+112),(x,y,z+96),[player])
            require(hit,[guard],f'Parapet cap at {x}, {y}')
            if hit:assert abs(hit[5].z-z-105)<.25,(x,y,hit[5].z)
            bearing=scan(world,(x,y,z+3),(x,y,z-9),[player,guard])
            require(bearing,[*slabs,*wall_bearings],f'Parapet footing at {x}, {y}')
            if bearing:assert bearing[5].z>=z-5,('Parapet lifted from bearing',x,y,bearing[5].z)

    if STEP in ('walk','light'):
        lo,hi=DESCRIPTION['door']
        y=(lo+hi)/2
        frames=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                if actor.actor_has_tag('MansionRoomFrame_TER_E')]
        frame,=frames
        x=frame.get_actor_location().x
        assert abs(frame.get_actor_location().z-z)<.1
        widths=[]
        for h in (55,110,175):
            hits=[scan(world,(x,y,z+h),(x,edge,z+h),[player]) for edge in (lo-14,hi+14)]
            assert all(hit and hit[9]==frame for hit in hits),hits
            widths.append(hits[1][5].y-hits[0][5].y)
        assert abs(min(widths)-(hi-lo-10))<.3,widths
        RESULT['clear_frame_cm']=round(min(widths),2)
        for a,b in ((x0-75,x0+80),(x0+80,x0-75)):
            hit=unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(a,y,z+93),V(b,y,z+93),42.,90.,'Pawn',
                                                                    False,[player],unreal.DrawDebugTrace.NONE,True)
            assert not hit,('Terrace frame blocks the player',hit)
            RESULT['probes']+=1
        for x in (x0-.4,x0,x0+.4):floor_at(x,y)
    if STEP=='light':
        canopy=mesh_actor(world,PARTS['ceiling']['name'])
        lamps=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
               if actor.actor_has_tag('MansionRoomLamp_TER_E')]
        verify_lights(world,[player,*lamps],lamps,[canopy])
        refs=ROOT/'AI/references/mansion-east-patio-lights'
        sources=json.loads((refs/'sources.json').read_text(encoding='utf-8'))
        assert len({source['media'] for source in sources})==5
        assert all((refs/source['file']).stat().st_size>10000 for source in sources)
        RESULT['reference_photos']=len(sources)
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_roof_walk_floor(world,player):
    left,front,right,back=DESCRIPTION['room']
    z=DESCRIPTION['floor']
    decks=[mesh_actor(world,part['name']) for part in (*roof_walk_decks(),ROOF_STAIR_DECK)]
    guard=mesh_actor(world,ROOF_STAIR_GUARD['name'])
    old_roof=[mesh_actor(world,name) for name in ('SM_Mansion_UpperCeiling','SM_Mansion_UpperServiceHallCeiling')]
    walls=mesh_actor(world,'SM_Mansion_UpperWalls')
    guards=[guard]
    if STEP in ('edge','walk'):guards.append(mesh_actor(world,PARTS['edge']['name']))
    for y in range(front+18,back-10,25):
        for x in range(left+5,right,25):
            hit=scan(world,(x,y,z+5),(x,y,z-12),[player,*guards])
            require(hit,decks,f'Roof path floor at X{x} Y{y}')
            if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5].z)
        for joint in (2415.,2785.):
            for x in (joint-.35,joint,joint+.35):
                hit=scan(world,(x,y,z+5),(x,y,z-12),[player,*guards])
                require(hit,decks,f'Roof stair deck joint at X{x:g} Y{y}')
                if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5].z)
        for a,b in ((left+10,2414),(2787,right)):
            for x in range(a,b,50):
                hit=scan(world,(x,y,z-32),(x,y,z-45),[player,*decks])
                expected=[*old_roof,walls] if 2405<x<2415 else old_roof
                require(hit,expected,f'Roof walk bearing at X{x} Y{y}')
                if hit:assert abs(hit[5].z-(z-35))<.25,(x,y,hit[5].z)
    if STEP in ('edge','walk'):
        perimeter=guards[-1]
        for x in (*range(left+5,right,25),2414.6,2415.4,2784.6,2785.4):
            for h in (1,55,103):
                hit=scan(world,(x,995,z+h),(x,1030,z+h),[player])
                if any(a<x<b for a,b in DESCRIPTION['south_openings']):assert not hit,('South roof route blocked',x,h)
                else:require(hit,guards,f'Roof front guard at {x:g}, {h}')
                if x<2415 or x>2785:
                    hit=scan(world,(x,1265,z+h),(x,1303,z+h),[player])
                    opening=DESCRIPTION['terrace_opening']
                    if opening and opening[0]<x<opening[1]:assert not hit,('Family terrace opening blocked',x,h)
                    elif any(lo<x<hi for lo,hi in (o for o in (DESCRIPTION['plant_opening'],DESCRIPTION['lift_opening']) if o)):
                        assert not hit or part_name(hit[9]).startswith('SM_PH_GalleryFrame_'),('Roof room opening blocked by guard',x,h)
                    else:require(hit,[perimeter],f'Roof back guard at {x:g}, {h}')
        for y in range(front+24,back-15,25):
            for x,a,b in ((-15,9,-30),(3625,3598,3641)):
                for h in (1,55,103):
                    require(scan(world,(a,y,z+h),(b,y,z+h),[player]),[perimeter],f'Roof end guard at {x}, {y}, {h}')
                hit=scan(world,(x,y,z+112),(x,y,z+96),[player])
                require(hit,[perimeter],f'Roof guard top at {x}, {y}')
                if hit:assert abs(hit[5].z-z-105)<.25
                require(scan(world,(x,y,z+2),(x,y,z-8),[player,*guards]),decks,f'Roof guard foot at {x}, {y}')
    if STEP=='walk':
        assert guard.actor_has_tag('MansionRoofWalkConnected')
        RESULT['clear_frame_cm']=audit_roof_stair(world,player,scan,require,mesh_actor)
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_family_patio_roof(world,player):
    roof,beams=[mesh_actor(world,part['name']) for part in family_patio_roof_parts()]
    base=mesh_actor(world,'SM_Mansion_ShowKitchenCeiling')
    left=mesh_actor(world,'SM_Mansion_MasterDressingEast')
    right=[mesh_actor(world,name) for name in ('SM_Mansion_UpperLaundryWest','SM_Mansion_HousekeepingWest')]
    for x in range(1930,2371,25):
        for y in range(2330,2791,25):
            hit=scan(world,(x,y,710),(x,y,696),[player])
            require(hit,[roof],f'Patio upper roof at {x}, {y}')
            if hit:assert abs(hit[5].z-705)<.25
            hit=scan(world,(x,y,386),(x,y,370),[player])
            require(hit,[base],f'Lower patio floor at {x}, {y}')
            if hit:assert abs(hit[5].z-380)<.25
    for y in (2340,2560,2780):
        for x in range(1940,2370,25):
            hit=scan(world,(x,y,650),(x,y,662),[player])
            require(hit,[beams],f'Beam underside at {x}, {y}')
            if hit:assert abs(hit[5].z-655)<.25
            require(scan(world,(x,y,672),(x,y,687),[player,beams]),[roof],f'Beam top bearing at {x}, {y}')
        require(scan(world,(1930,y,665),(1903,y,665),[player,beams]),[left],f'Beam left socket Y{y}')
        require(scan(world,(2365,y,665),(2410,y,665),[player,beams]),right,f'Beam right socket Y{y}')
    for x,y in ((2160,2380),(2140,2510),(2140,2730)):
        hit=scan(world,(x,y,665),(x,y,690),[player])
        require(hit,[roof],f'Clear patio ceiling at {x}, {y}')
        if hit:assert abs(hit[5].z-680)<.25
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_east_patio_roof(world,player):
    roof,frame=[mesh_actor(world,part['name']) for part in east_patio_roof_parts()]
    lower=[mesh_actor(world,part['name']) for part in service_terrace_decks(PLAN)]
    gallery=mesh_actor(world,'SM_Mansion_UpperServiceGalleryCeiling')
    wall=mesh_actor(world,'SM_Mansion_UpperServiceGalleryEast')
    safe=mesh_actor(world,'SM_Mansion_UpperSafeRoomCeiling')

    def level_hit(x,y,high,low,level,expected,ignore=(player,)):
        hit=scan(world,(x,y,high),(x,y,low),list(ignore))
        require(hit,expected,f'East canopy contact at X{x:g} Y{y:g} Z{level}')
        if hit:assert abs(hit[5].z-level)<.25,(x,y,hit[5].z,level)

    for y in range(2250,2790,25):
        for x in range(3125,3600,25):
            level_hit(x,y,710,700,705,[roof])
            level_hit(x,y,387,367,380,lower,(player,frame))
        for x in (3109.6,3109.95):
            level_hit(x,y,745,731,740,[gallery])
        for x in (3110.05,3110.4):
            level_hit(x,y,710,698,705,[roof])
    for x in range(3130,3600,25):
        for y in (2234.6,2235.,2235.4):
            level_hit(x,y,710,695,705,[safe,roof])
    for y in EAST_CANOPY_BEAMS:
        for x in range(3126,3570,25):
            level_hit(x,y,641,658,650,[frame])
            require(scan(world,(x,y,670),(x,y,689),[player,frame]),[roof],f'East beam ceiling contact X{x} Y{y}')
        require(scan(world,(3119,y,664),(3095,y,664),[player,frame]),[wall],f'East beam socket Y{y}')
        level_hit(3585,y,389,367,380,lower,(player,frame))
        require(scan(world,(3555,y,495),(3595,y,495),[player]),[frame],f'East canopy post Y{y}')
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_east_roof_terrace(world,player):
    deck=mesh_actor(world,PARTS['pave']['name'])
    shared=mesh_actor(world,PARTS['walk']['name'])
    side=mesh_actor(world,'SM_Mansion_UpperServiceGalleryCeiling')
    base=[mesh_actor(world,name) for name in ('SM_Mansion_UpperSafeRoomCeiling','SM_Mansion_EastPatioCanopy')]
    west,front,_,east,back,z=PARTS['pave']['pieces'][0]
    guards=[shared]
    if STEP in ('edge','walk'):
        guard=mesh_actor(world,PARTS['edge']['name'])
        guards.append(guard)
    lo,hi=DESCRIPTION['door']
    for y in range(front+18,back-15,25):
        for x in range(west+10,east-12,25):
            hit=scan(world,(x,y,z+5),(x,y,z-7),[player,*guards])
            require(hit,[deck],f'East roof paving at X{x} Y{y}')
            if hit:assert abs(hit[5].z-z)<.25
            bearing=scan(world,(x,y,z-31),(x,y,z-47),[player,deck])
            require(bearing,base,f'East roof paving support at X{x} Y{y}')
            if bearing:assert abs(bearing[5].z-z+35)<.25
        if lo<y<hi:
            for x in (3099.6,3100.,3100.4,3109.6,3110.,3110.4):
                hit=scan(world,(x,y,z+4),(x,y,z-8),[player,*guards])
                require(hit,[side,deck],f'Flush east passage at X{x:g} Y{y}')
                if hit:assert abs(hit[5].z-z)<.25
        if STEP in ('edge','walk'):
            for h in (1,55,103):
                require(scan(world,(east-26,y,z+h),(east+8,y,z+h),[player]),[guard],f'East outside edge at Y{y} Z{h}')
                if y>front+32:
                    hit=scan(world,(west+25,y,z+h),(west-40,y,z+h),[player])
                    if STEP=='walk' and lo<y<hi:assert not hit,('East roof opening blocked',y,h)
                    else:require(hit,[shared],f'East divider at Y{y} Z{h}')
    if STEP in ('edge','walk'):
        for x in range(west+8,east-8,25):
            for y,offset in ((front,1),(back,-1)):
                for h in (1,55,103):
                    hit=scan(world,(x,y+offset*35,z+h),(x,y-offset*8,z+h),[player])
                    plant=DESCRIPTION['plant_opening']
                    if y==front and plant and plant[0]<x<plant[1]:
                        assert not hit or part_name(hit[9]).startswith('SM_PH_GalleryFrame_'),('Plant opening blocked by east guard',x,h)
                    else:require(hit,[guard],f'East terrace end at X{x} Y{y} Z{h}')
    if STEP=='walk':RESULT['terrace_entry_cm']=hi-lo
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_family_roof_terrace(world,player):
    deck=mesh_actor(world,PARTS['pave']['name'])
    shared=mesh_actor(world,PARTS['walk']['name'])
    z=DESCRIPTION['floor']
    west,front,_,east,back,_=PARTS['pave']['pieces'][0]
    guards=[shared]
    if STEP in ('edge','walk'):guards.append(mesh_actor(world,PARTS['edge']['name']))
    bearings=[mesh_actor(world,name) for name in (
        'SM_Mansion_MasterBedroomCeiling','SM_Mansion_MasterBathCeiling','SM_Mansion_MasterDressingCeiling',
        'SM_Mansion_SuiteDBedroomCeiling','SM_Mansion_SuiteDBathCeiling','SM_Mansion_SuiteDDressingCeiling',
        'SM_Mansion_UpperCeiling','SM_Mansion_UpperWalls','SM_Mansion_FamilyPatioRoof')]
    for y in range(front+20,back-15,25):
        for x in range(west+20,east-15,25):
            hit=scan(world,(x,y,z+5),(x,y,z-12),[player,*guards])
            require(hit,[deck],f'Family roof floor X{x} Y{y}')
            if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5].z)
        for x in range(west+25,east-25,50):
            hit=scan(world,(x,y,z-31),(x,y,z-48),[player,deck])
            require(hit,bearings,f'Family roof bearing X{x} Y{y}')
            if hit:assert abs(hit[5].z-z+35)<.25,(x,y,hit[5].z)
    path=mesh_actor(world,'SM_Mansion_RoofWalkWestDeck')
    for x in range(west+25,east-25,25):
        for y in (1299.6,1300.,1300.4):
            hit=scan(world,(x,y,z+5),(x,y,z-10),[player,*guards])
            require(hit,[deck,path],f'Family terrace join X{x} Y{y:g}')
            if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5].z)
    if STEP in ('edge','walk'):
        guard=guards[-1]
        for y in range(front+12,back-24,25):
            for a,b in ((west+26,west-5),(east-26,east+5)):
                for h in (1,55,103):
                    hit=scan(world,(a,y,z+h),(b,y,z+h),[player])
                    opening=DESCRIPTION['service_opening']
                    if b>east and opening and opening[0]<y<opening[1]:assert not hit,('Service roof opening blocked',y,h)
                    else:require(hit,[guard],f'Family roof side at {a}, {y}, {h}')
        for x in range(west+13,east-12,25):
            for h in (1,55,103):
                require(scan(world,(x,back+6,z+h),(x,back-25,z+h),[player]),[guard],f'Family roof north edge {x}, {h}')
            hit=scan(world,(x,back-10,z+113),(x,back-10,z+101),[player])
            require(hit,[guard],f'Family roof north cap {x}')
            if hit:assert abs(hit[5].z-z-105)<.25
    if STEP=='walk':
        lo,hi=DESCRIPTION['door']
        y=1290
        for x in range(west+25,east-25,30):
            hit=scan(world,(x,y-20,z+60),(x,y+20,z+60),[player])
            if lo<x<hi:assert not hit,('Fitted family terrace entry blocked',x)
            else:require(hit,[shared],f'Protected edge beside terrace entry at {x}')
        RESULT['terrace_entry_cm']=hi-lo
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_south_roof_floor(world,player):
    fields=south_roof_decks()
    decks=[mesh_actor(world,part['name']) for part in fields]
    bearings=[mesh_actor(world,name) for name in (
        'SM_Mansion_UpperCeiling','SM_Mansion_UpperWalls','SM_Mansion_UpperServiceHallSouth',
        *(f'SM_Mansion_Suite{suite}{space}Ceiling' for suite in 'ABC' for space in ('Bedroom','Bath','Dressing')))]
    suite_a_bearing=mesh_actor(world,'SM_Mansion_SuiteABedroomSouth')
    shared=mesh_actor(world,PARTS['walk']['name'])
    guards=[shared]
    protected=STEP in ('edge','walk','glazing')
    if protected:guards.append(mesh_actor(world,PARTS['edge']['name']))
    for field,deck in zip(fields,decks):
        left,front,_,right,back,top=field['pieces'][0]
        for y in range(front+20,back-18,25):
            for x in range(left+15,right-15,25):
                hit=scan(world,(x,y,top+5),(x,y,top-12),[player,*guards])
                require(hit,[deck],f'South roof deck X{x} Y{y}')
                if hit:assert abs(hit[5].z-top)<.25,(x,y,hit[5].z)
            for x in range(left+30,right-25,50):
                hit=scan(world,(x,y,top-31),(x,y,top-48),[player,deck])
                expected=[*bearings,suite_a_bearing] if x<610 and 290<y<310 else bearings
                require(hit,expected,f'South roof bearing X{x} Y{y}')
                if hit:assert abs(hit[5].z-top+35)<.25,(x,y,hit[5].z)
    skylights=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
               if actor.actor_has_tag(SKYLIGHT_TAG)]
    if STEP=='glazing':assert skylights,'The rooflight modules are missing'
    if skylights:
        check_entry_skylights(world,player,skylights,decks)
    else:
        for x in range(630,1170,25):
            for y in range(30,990,40):
                assert not scan(world,(x,y,745),(x,y,715),[player]),('Entry daylight shaft covered',x,y)
    if protected:
        local=guards[-1]
        for y in range(30,975,25):
            for a,b in ((-8,26),(633,583),(1165,1230),(3652,3610)):
                for h in (1,55,103):
                    require(scan(world,(a,y,740+h),(b,y,740+h),[player]),[local],f'South roof side at {a}, {y}, {h}')
        for field in fields:
            left,_,_,right,_,top=field['pieces'][0]
            for x in range(left+9,right-7,25):
                for h in (1,55,103):
                    require(scan(world,(x,-8,top+h),(x,31,top+h),[player]),[local],f'South roof outside at {x}, {h}')
                hit=scan(world,(x,8,top+112),(x,8,top+100),[player])
                require(hit,[local],f'South roof cap at {x}')
                if hit:assert abs(hit[5].z-top-105)<.25
        for x in range(633,1178,25):
            require(scan(world,(x,982,805),(x,1033,805),[player]),[shared],f'Atrium edge at {x}')
    if STEP in ('walk','glazing'):
        old_walk=[mesh_actor(world,name) for name in (
            'SM_Mansion_RoofWalkWestDeck','SM_Mansion_RoofWalkEastDeck',ROOF_STAIR_DECK['name'])]
        for lo,hi in DESCRIPTION['openings']:
            for x in range(lo+23,hi-22,23):
                for y in (999.6,1000.,1000.4):
                    hit=scan(world,(x,y,745),(x,y,732),[player])
                    require(hit,[*decks,*old_walk],f'South roof passage at {x}, {y:g}')
                    if hit:assert abs(hit[5].z-740)<.25
            center=(lo+hi)/2
            for a,b in ((1070,942),(942,1070)):
                hit=unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(center,a,833),V(center,b,833),42.,90.,
                                                                        'Pawn',False,[player],unreal.DrawDebugTrace.NONE,True)
                assert not hit,('South roof passage blocked',center)
                RESULT['probes']+=1
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_entry_skylights(world,player,skylights,decks):
    assert len(skylights)==len(ENTRY_SKYLIGHTS)
    curb=mesh_actor(world,PARTS['glazing']['name'])
    for index,(x,y) in enumerate(ENTRY_SKYLIGHTS,1):
        actor,=[item for item in skylights if item.actor_has_tag(f'{SKYLIGHT_TAG}_{index:02d}')]
        component=actor.static_mesh_component
        assert component.static_mesh.get_path_name().split('.')[0]==SKYLIGHT_MESH
        assert str(component.get_collision_profile_name())=='BlockAll'
        assert any('ClearGlass' in component.get_material(i).get_name() for i in range(component.get_num_materials()))
        scale=actor.get_actor_scale3d()
        center,extent=actor.get_actor_bounds(False)
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        assert abs(center.x-x)<.2 and abs(center.y-y)<.2 and abs(center.z-extent.z-739)<.2
        for u in (-57,0,57):
            for v in (-67,0,67):
                require(scan(world,(x+u,y+v,788),(x+u,y+v,712),[player]),[actor],f'Rooflight tile {index} at {u}, {v}')
        for u,v in ((-103,0),(103,0),(0,-111),(0,111)):
            hit=scan(world,(x+u,y+v,745),(x+u,y+v,735),[player,*skylights])
            require(hit,[curb],f'Rooflight curb {index} at {u}, {v}')
            if hit:assert abs(hit[5].z-740)<.25
    for y in range(15,994,15):
        for x in (*range(615,1190,15),609.6,610.0,610.4,1189.6,1190.0,1190.4):
            require(scan(world,(x,y,788),(x,y,705),[player]),[curb,*skylights,*decks],f'Entry roof joint at {x:g}, {y}')
    RESULT['native_glazing_panels']=len(skylights)


def check_service_roof_floor(world,player):
    west,front,east,back=DESCRIPTION['room']
    z=DESCRIPTION['floor']
    decks=[mesh_actor(world,part['name']) for part in (*service_roof_decks(PLAN),PARTS['pave'])]
    family=mesh_actor(world,'SM_Mansion_FamilyRoofTerraceDeck')
    shared=mesh_actor(world,PARTS['walk']['name'])
    guards=[shared]
    if STEP in ('edge','walk'):guards.append(mesh_actor(world,PARTS['edge']['name']))

    def floor_at(x,y,expected=decks):
        hit=scan(world,(x,y,z+5),(x,y,z-10),[player,*guards])
        require(hit,expected,f'Service roof walking surface at {x:g}, {y:g}')
        if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5].z)

    for y in range(front+26,back-20,25):
        for x in range(west+11,east-20,25):floor_at(x,y)
        for x in (2799.6,2800.,2800.4):floor_at(x,y)
    for x in range(west+11,2800,22):
        for y in (2399.6,2400.,2400.4):floor_at(x,y)
    lo,hi=DESCRIPTION['door']
    for y in range(lo+14,hi-13,14):
        for x in (2379.6,2380.,2380.4,2394.6,2395.,2395.4):floor_at(x,y,[*decks,family])
    if STEP in ('edge','walk'):
        perimeter=guards[-1]
        for x in range(west+12,east-11,25):
            for h in (1,55,103):
                for a,b in ((front-6,front+26),(back+6,back-26)):
                    require(scan(world,(x,a,z+h),(x,b,z+h),[player]),[perimeter],f'Service roof end edge at {x}, {a}, {h}')
        for y in range(front+26,back-25,25):
            for h in (1,55,103):
                east_hit=scan(world,(east+12,y,z+h),(east-26,y,z+h),[player])
                east_opening=DESCRIPTION['east_opening']
                if east_opening and east_opening[0]<y<east_opening[1]:
                    assert not east_hit,('East roof entry blocked',y,h)
                else:require(east_hit,[perimeter],f'Service roof east edge at {y}, {h}')
                hit=scan(world,(west+24,y,z+h),(west-27,y,z+h),[player])
                if STEP=='walk' and lo<y<hi:assert not hit,('Service roof entry blocked',y,h)
                else:require(hit,[shared],f'Service roof west edge at {y}, {h}')
    if STEP=='walk':RESULT['terrace_entry_cm']=hi-lo
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_roof_lift(world,player):
    z=DESCRIPTION['floor']
    ceiling=DESCRIPTION['ceiling']
    west,front,east,back=DESCRIPTION['room']
    lo,hi=DESCRIPTION['door']
    rail=mesh_actor(world,ground_shaft_guard(z)['name'])
    floor=mesh_actor(world,ROOF_LIFT_DECK['name'])
    stair_cap=mesh_actor(world,'SM_Mansion_RoofStairCap')
    path=mesh_actor(world,DESCRIPTION['approach'])
    old_guard=mesh_actor(world,'SM_Mansion_RoofWalkPerimeter')
    left,near,right,far=SHAFT
    frames=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            if actor.actor_has_tag('MansionRoomFrame_R_LIFT')]
    ignored=[player,rail,old_guard,*frames]

    def floor_probe(x,y,allowed):
        hit=scan(world,(x,y,z+4),(x,y,z-8),ignored)
        require(hit,allowed,f'Roof lift deck X{x:g} Y{y:g}')
        if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5].z)

    for x in range(west+9,east-12,17):
        for y in range(front+8,back-7,20):
            if left<x<right and near<y<far:
                assert not scan(world,(x,y,z+5),(x,y,z-8),ignored),('Roof lift aperture covered',x,y)
            else:
                floor_probe(x,y,[floor])
    for x in range(lo+10,hi-10,12):
        for y in (1299.6,1300.,1300.4,1320.):
            floor_probe(x,y,[floor,path])
    for before,after in (
        ((3030,1570),(2930,1570)),((3030,1740),(2930,1740)),((2910,1390),(2910,1530)),
    ):
        hit=unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(*before,z+92),V(*after,z+92),
                         42.,90.,'Pawn',True,[player],unreal.DrawDebugTrace.NONE,True)
        assert hit and hit.to_tuple()[9]==rail,('Roof shaft guard must block the player',before,after)
        RESULT['probes']+=1
    for x,y in ((2956,1474),(2956,1579),(2956,1684),(2956,1796)):
        floor_probe(x,y,[floor])

    order=('floor','north','east','south','west','ceiling','edgefloor','edgewalls','edgetop','door','walk','light')
    stage=order.index(STEP)
    walls={}
    for side in order[1:5]:
        if stage<order.index(side):continue
        spec=PARTS[side]
        walls[side]=[mesh_actor(world,name) for name in (spec['name'],*spec.get('others',[]))]
    for side,actors in walls.items():
        if side in ('north','south'):
            border,direction=(back,1) if side=='north' else (front,-1)
            points=(x for x in range(west+10,east-4,25) if x not in (lo,hi))
            for x in points:
                for height in (1,*range(25,ceiling-z,25),ceiling-z-1):
                    a,b=(x,border-27*direction,z+height),(x,border+40*direction,z+height)
                    hit=scan(world,a,b,ignored)
                    if side=='south' and lo<x<hi and height<220:assert not hit,('Roof lift opening blocked',x,height)
                    else:require(hit,actors,f'Roof lift {side} wall join at X{x}, Z{z+height}')
        else:
            border,direction=(east,1) if side=='east' else (west,-1)
            points=(*range(front+8,back-3,25),1369.6,1370.,1370.4)
            for y in points:
                for height in (1,*range(25,ceiling-z,25),ceiling-z-1):
                    a,b=(border-30*direction,y,z+height),(border+50*direction,y,z+height)
                    height_hit=scan(world,a,b,[*ignored,stair_cap] if side=='west' else ignored)
                    require(height_hit,actors,f'Roof lift {side} wall join Y{y:g}, Z{z+height}')
    if stage>=order.index('ceiling'):
        slab=mesh_actor(world,PARTS['ceiling']['name'])
        for y in (*range(front+10,back-8,22),1326.6,1327.,1327.4):
            for x in (*range(west+13,east-8,22),2822.6,2823.,2823.4):
                hit=scan(world,(x,y,ceiling-15),(x,y,ceiling+6),ignored)
                require(hit,[slab,stair_cap],f'Roof lift ceiling at X{x:g} Y{y:g}')
                if hit:assert abs(hit[5].z-ceiling)<.25 or hit[9]==stair_cap and abs(hit[5].z-1012)<.25
    if stage>=order.index('door'):
        frame,=frames
        assert str(frame.static_mesh_component.get_collision_profile_name())=='BlockAll'
        point=frame.get_actor_location()
        center=(lo+hi)/2
        for height in (55,110,175):
            hits=[scan(world,(center,point.y,z+height),(edge,point.y,z+height),[player]) for edge in (lo-15,hi+15)]
            assert all(hit and hit[9]==frame for hit in hits),(height,hits)
            assert abs(hits[1][5].x-hits[0][5].x-100)<.3
        RESULT['clear_frame_cm']=100
        for a,b in ((1220,1410),(1410,1220)):
            hit=unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(center,a,z+93),V(center,b,z+93),
                         42.,90.,'Pawn',True,[player],unreal.DrawDebugTrace.NONE,True)
            assert not hit,('Roof lift threshold blocks the player',hit)
            RESULT['probes']+=1
    if STEP=='light':
        lamps=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
               if actor.actor_has_tag('MansionRoomLamp_R_LIFT')]
        verify_lights(world,[*ignored,*lamps],lamps,[slab])
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_front_hall(world,player):
    slab=mesh_actor(world,PARTS['floor']['name'])
    actors=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    upper=[actor for actor in actors
           if actor.actor_has_tag('UpperAccess') or actor.actor_has_tag('UpperStructure')]
    doors=[actor for actor in actors if actor.actor_has_tag('MansionFrontHall_door')]
    windows=[actor for actor in actors if actor.actor_has_tag('MansionFrontHall_window')]
    cabinet=[actor for actor in actors if actor.actor_has_tag(FRONT_HALL_CABINET_TAG)]
    plant=[actor for actor in actors if actor.actor_has_tag(FRONT_HALL_PLANT_TAG)]
    lamps=[actor for actor in actors if actor.actor_has_tag('MansionRoomLamp_FOY')]
    ignored=[player,*upper,*doors,*windows,*cabinet,*plant]
    for x in range(625,1586,45):
        for y in range(20,986,45):
            hit=scan(world,(x,y,8),(x,y,-32),ignored)
            require(hit,[slab],'Front hall finish still has its supported slab')
            if hit:assert -.6<hit[5].z<.2,(x,y,hit[5].z)
    thresholds=[]
    for x in (877,910,940,970,1003):
        near=scan(world,(x,-1,8),(x,-1,-32),ignored)
        far=scan(world,(x,1,8),(x,1,-32),ignored)
        assert near and far and near[9]!=slab and far[9]==slab
        thresholds.append(abs(near[5].z-far[5].z))
    assert max(thresholds)<1.,thresholds
    finish,=[slab.static_mesh_component.get_material(i) for i in range(slab.static_mesh_component.get_num_materials())
             if slab.static_mesh_component.get_material(i).get_name()=='MI_FrontHallFloor']
    assert finish.get_editor_property('parent').get_name()=='M_Surface_Master'
    assert finish.get_path_name().startswith('/Game/Assets/PolyHaven/')
    RESULT['entry_step_mm']=round(max(thresholds)*10,2)
    RESULT['front_hall_floor']=finish.get_name()
    if STEP not in ('study','finishfloor'):
        upper_band=mesh_actor(world,PARTS['upperband']['name'])
        for x in range(625,1186,25):
            for z in (*range(400,716,25),385,715.5):
                require(scan(world,(x,18,z),(x,-44,z),[player]),[upper_band],f'Entrance facade infill at {x}, {z}')
        RESULT['front_hall_upper_wall']='Continuous from lower facade to skylight curb'
    if STEP not in ('study','finishfloor','upperband'):
        layout_root=ROOT/'SourceArt/MansionFrontHall'
        sides={side:mesh_actor(world,PARTS[side]['name']) for side in ('south','west','east','north')}
        for side,actor in sides.items():
            component=actor.static_mesh_component
            plaster,=[component.get_material(index) for index,slot in enumerate(component.static_mesh.get_editor_property('static_materials'))
                      if str(slot.material_slot_name)=='Plaster']
            if side!='north':assert plaster.get_name()=='MI_FrontHallWall'
            spec=json.loads((layout_root/f'{side}.json').read_text(encoding='utf-8'))
            if side=='south':
                openings=spec['openings']
            else:
                openings=[spec['opening']] if spec['opening'] else []
            across_x=side in ('west','east')
            inner,outer={'south':(26,-45),'north':(970,1040),'west':(630,555),'east':(1570,1640)}[side]
            for along in (range(35,966,25) if across_x else range(635,1566,25)):
                for z in (1,70,150,215,285,335):
                    if any(low-2<along<high+2 and bottom<z<top for low,high,bottom,top in openings):
                        continue
                    start,end=((inner,along,z),(outer,along,z)) if across_x else ((along,inner,z),(along,outer,z))
                    require(scan(world,start,end,ignored),[actor],f'Front hall {side} wall at {along}, {z}')
        RESULT['front_hall_finished_walls']=len(sides)
        assert len(windows)==1
        for x in (1212,1230,1255,1280,1310,1335,1360,1385,1408):
            for z in (61,73,116,156,194,236,266,279):
                hit=scan(world,(x,26,z),(x,-61,z),[player,*upper,*plant])
                require(hit,[sides['south'],*windows],f'Framed entrance window closure at {x}, {z}')
        RESULT['front_hall_window_checked']=True
    if STEP not in ('study','finishfloor','upperband','finishwall'):
        bridge=mesh_actor(world,PARTS['ceiling']['name'])
        component=bridge.static_mesh_component
        assert any(component.get_material(index).get_name()=='MI_FrontHallCeiling'
                   for index in range(component.get_num_materials()))
        upper_spec=json.loads((ROOT/'SourceArt/MansionUpstairs/structure.json').read_text(encoding='utf-8'))
        layout,=[row for row in upper_spec if row['name']==PARTS['ceiling']['name']]
        (x0,y0,bottom,x1,y1,top),=layout['pieces']
        (a,b,_,c,d,_),=layout['cuts']
        soffit_ignore=[player,*[actor for actor in upper if actor!=bridge],*doors,*lamps]
        for x in range(x0+12,x1-7,25):
            for y in range(y0+12,y1-7,25):
                hit=scan(world,(x,y,bottom-5),(x,y,top+5),soffit_ignore)
                if a+2<x<c-2 and b+2<y<d-2:
                    assert not hit or hit[9]!=bridge,('Stair opening covered',x,y)
                elif not (a-2<x<c+2 and b-2<y<d+2):
                    require(hit,[bridge],f'Front hall soffit at {x}, {y}')
        RESULT['front_hall_soffit']='Matte plaster on existing bridge'
    if cabinet or STEP=='primarything':
        check_front_hall_prop(world,ignored,slab,cabinet,'cabinet')
    if plant or STEP=='smallthings':
        check_front_hall_prop(world,ignored,slab,plant,'plant')
    if STEP in ('light','lightcheck','westjoint','match'):
        assert cabinet and plant
        skylight_curb=mesh_actor(world,'SM_Mansion_EntrySkylightCurbs')
        verify_lights(world,[player,*lamps],lamps,[bridge,skylight_curb])
    if STEP in ('lightcheck','westjoint','match'):
        joints=[]
        for y in range(40,960,25):
            for z in (378.25,379.5,380.25):
                hit=scan(world,(625,y,z),(580,y,z),ignored)
                if not hit or abs(hit[5].x-610)>.6:
                    joints.append({'y':y,'z':z,'face_x':round(hit[5].x,2) if hit else None,
                                   'actor':part_name(hit[9]) if hit else None})
        RESULT['front_hall_west_joint_review']=joints
        if STEP in ('westjoint','match'):assert not joints,joints[:12]
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_front_hall_prop(world,ignored,slab,assembly,kind):
    record=json.loads((ROOT/'AI'/f'front_hall_{kind}_layout.json').read_text(encoding='utf-8'))
    verify_native_group(assembly,record)
    part_id=CLOSED_CUPBOARD_IDS[0] if kind=='cabinet' else 'potted_plant_02_pot'
    base,=[actor for actor in assembly if part_name(actor)==part_id]
    origin=base.get_actor_location()
    center,extent=base.get_actor_bounds(False)
    assert abs(center.z-extent.z)<.25
    if kind=='cabinet':
        assert record['yaw']==-90 and 610<record['minimum_cm'][0]<620 and record['maximum_cm'][0]<680
        assert record['minimum_cm'][1]>580 and record['maximum_cm'][1]<870
        support=[(origin.x+dx,origin.y+dy) for dx in (-11.5,11.5) for dy in (-111.5,0,111.5)]
        facing=[actor for actor in assembly if actor!=base]
        for y in (665,805):
            hit=scan(world,(710,y,38),(620,y,38),[actor for actor in ignored if actor not in assembly])
            require(hit,facing,'Cabinet doors face the hall')
    else:
        assert record['minimum_cm'][0]>1060 and record['maximum_cm'][0]<1150
        assert record['minimum_cm'][1]>50 and record['maximum_cm'][1]<145
        support=[(center.x+dx,center.y+dy) for dx in (-7,7) for dy in (-7,7)]
    for x,y in support:
        floor=scan(world,(x,y,4),(x,y,-3),ignored)
        require(floor,[slab],f'Front hall {kind} rests on the slab')
        if floor:assert abs(floor[5].z)<.3
        contacts=[actor for actor in ignored if actor!=base]
        foot=scan(world,(x,y,-1.5),(x,y,4),[*contacts,slab])
        require(foot,[base],f'Front hall {kind} support at {x:.1f}, {y:.1f}')
        if foot:assert abs(foot[5].z)<1.
    RESULT[f'front_hall_{kind}_support']=len(support)


def check_public_gallery_floor(world,player):
    slab=mesh_actor(world,PARTS['floor']['name'])
    hall=mesh_actor(world,'SM_Mansion_FrontHallSlab')
    component=slab.static_mesh_component
    material,=[component.get_material(i) for i in range(component.get_num_materials())
               if component.get_material(i).get_name()=='MI_GuestGalleryFloor']
    assert material.get_editor_property('parent').get_name()=='M_Surface_Master'
    assert material.get_path_name().startswith('/Game/Assets/PolyHaven/MansionRoomFinishes/GuestGallery/')
    furniture=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
               if actor.actor_has_tag('GalleryFurniture')]
    for x in range(30,2380,25):
        for y in (1035,1060,1085,1110,1135,1160,1185,1210,1235,1260,1285):
            hit=scan(world,(x,y,4),(x,y,-27),[player,*furniture])
            require(hit,[slab],f'Guest gallery slab at {x}, {y}')
            if hit:assert -.35<hit[5].z<.22
    differences=[]
    for x in (950,975,1000,1025,1050):
        a=scan(world,(x,1009,5),(x,1009,-28),[player])
        b=scan(world,(x,1011,5),(x,1011,-28),[player])
        require(a,[hall],f'Front hall side of gallery joint at {x}')
        require(b,[slab],f'Guest gallery side of floor joint at {x}')
        if a and b:differences.append(abs(a[5].z-b[5].z))
    assert len(differences)==5 and max(differences)<1.
    RESULT['gallery_threshold_max_mm']=round(max(differences)*10,2)
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def check_room(world,player):
    if ROOM=='FOY':
        check_front_hall(world,player)
        return
    if ROOM=='Y_COURT' and STEP!='study':
        check_visitor_court(world,player)
        return
    if ROOM=='Y_GUARD' and STEP!='study':
        check_guard_booth(world,player)
        return
    if ROOM=='Y_PARK' and STEP!='study':
        check_visitor_parking(world,player)
        return
    if ROOM=='Y_ACCENTS' and STEP!='study':
        check_garden_accents(world,player)
        if STEP=='edge':check_estate_ground_edges()
        if STEP=='finishfloor':check_estate_hardscape_contacts(world,player)
        return
    if ROOM=='Y_GATE' and STEP!='study':
        check_driveway_gate(world,player)
        return
    if ROOM=='Y_LAWN' and STEP!='study':
        check_north_lawn(world,player)
        return
    if ROOM=='Y_STEPS' and STEP!='study':
        check_garden_stair(world,player)
        return
    if ROOM=='Y_NEARBY' and STEP!='study':
        check_nearby_houses(world,player)
        return
    if ROOM=='Y_WALL' and STEP!='study':
        check_boundary_wall(world,player)
        return
    if ROOM=='Y_ROAD' and STEP!='study':
        check_service_road(world,player)
        return
    if ROOM=='Y_POOL' and STEP!='study':
        check_outdoor_pool(world,player)
        return
    if ROOM=='Y_POOLHOUSE' and STEP!='study':
        check_poolhouse(world,player)
        return
    if ROOM=='Y_PAD' and STEP=='match':
        check_helipad_scene(world,player)
        return
    if ROOM=='Y_TERRACE' and STEP=='match':
        terrace=mesh_actor(world,'SM_Mansion_GardenTerrace')
        for x in range(450,2890,125):
            for y in range(2860,3485,125):
                hit=scan(world,(x,y,22),(x,y,-32),[player])
                if hit and part_name(hit[9]).startswith('SM_Mansion_GardenStair'):
                    hit=scan(world,(x,y,22),(x,y,-32),[player,hit[9]])
                require(hit,[terrace],f'Garden terrace support at X{x} Y{y}')
        assert not RESULT['gaps'],RESULT['gaps'][:8]
        return
    if ROOM=='Y_DRIVE' and STEP=='match':
        for surface in ('DrivePaving','WestDriveCurb','EastDriveCurb'):
            mesh_actor(world,'SM_Mansion_'+surface)
        return
    if ROOM=='PUBLIC':
        check_public_gallery_floor(world,player)
        return
    if STEP=='study':
        reference=ROOT/'AI/references'/DESCRIPTION['reference']
        sources=json.loads((reference/'sources.json').read_text(encoding='utf-8'))
        assert len(sources)>=5 and len({row['media'] for row in sources})>=5
        assert all((reference/row['file']).stat().st_size>10000 for row in sources)
        assert (reference/'notes.md').stat().st_size>900
        RESULT['reference_photos']=len(sources)
        if ROOM=='R_WALK':
            x0,y0,x1,y1=DESCRIPTION['room']
            z=DESCRIPTION['floor']
            sections=[]
            for y in (y0+40,(y0+y1)//2,y1-40):
                for x in range(x0+5,x1,10):
                    hit=scan(world,(x,y,z+6),(x,y,z-90),[player])
                    sections.append((x,y,round(hit[5].z,1),part_name(hit[9])) if hit else (x,y,None,None))
            RESULT['roof_support_sections']=sections
        if ROOM in ('R_TERR','R_SOUTH','R_DECK','R_EAST','PLANT_R'):
            x0,y0,x1,y1=DESCRIPTION['room']
            z=DESCRIPTION['floor']
            sections=[]
            for y in range(y0+20,y1,50):
                for x in range(x0+20,x1,50):
                    hit=scan(world,(x,y,z+6),(x,y,z-395),[player])
                    sections.append((x,y,round(hit[5].z,1),part_name(hit[9])) if hit else (x,y,None,None))
            RESULT['roof_support_sections']=sections
        return
    if ROOM=='R_TERR':
        if STEP=='bearing':check_family_patio_roof(world,player)
        else:check_family_roof_terrace(world,player)
        return
    if ROOM=='R_EAST':
        if STEP=='bearing':check_east_patio_roof(world,player)
        else:check_east_roof_terrace(world,player)
        return
    if ROOM=='R_LIFT':
        check_roof_lift(world,player)
        return
    if ROOM=='R_SOUTH':
        check_south_roof_floor(world,player)
        return
    if ROOM=='R_DECK':
        check_service_roof_floor(world,player)
        return
    if ROOM=='TER_E':
        check_service_terrace(world,player)
        return
    if ROOM=='TER_F':
        check_family_terrace(world,player)
        return
    if ROOM=='R_WALK':
        check_roof_walk_floor(world,player)
        return
    if ROOM=='R_SVC' and STEP!='study':
        if STEP in ('door','walk','light'):
            RESULT['clear_frame_cm']=audit_roof_stair(world,player,scan,require,mesh_actor)
            if STEP=='light':
                lamps=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                       if actor.actor_has_tag('MansionRoomLamp_R_SVC')]
                verify_lights(world,[player,*lamps],lamps,[mesh_actor(world,PARTS['ceiling']['name'])])
        else:
            audit_roof_house(STEP,DESCRIPTION,world,player,scan,require,mesh_actor)
        assert not RESULT['gaps'],RESULT['gaps'][:10]
        return
    if ROOM=='F1_SVC' and STEP!='study':
        if STEP in ('floor','edgefloor'):
            audit_existing_upper_floor(world,player,scan,require,mesh_actor,DESCRIPTION['approach'])
        elif STEP in ('north','east','south','west'):
            audit_f1_wall(STEP,DESCRIPTION,world,player,scan,require,mesh_actor)
        elif STEP in ('ceiling','edgewalls','edgetop'):
            audit_roof_deck(STEP,DESCRIPTION,world,player,scan,require,mesh_actor)
        else:
            RESULT['clear_frame_cm']=audit_roof_stair(world,player,scan,require,mesh_actor)
        assert not RESULT['gaps'],RESULT['gaps'][:10]
        return
    if ROOM in ('G_LIFT','F1_LIFT') and STEP!='study':
        if STEP in ('floor','edgefloor'):
            audit_staff_lift_floor(world,player)
        elif STEP in ('north','east','south','west'):
            audit_staff_lift_wall(STEP,world,player)
        else:
            audit_staff_lift_enclosure(STEP,world,player)
        assert not RESULT['gaps'],RESULT['gaps'][:10]
        return
    if ROOM=='G_SVC' and STEP!='study':
        if STEP in ('floor','edgefloor'):
            audit_ground_landing(world,player,scan,require,mesh_actor,DESCRIPTION['approach'])
        if STEP in ('north','east','south','west'):
            audit_ground_wall(STEP,DESCRIPTION,world,player,scan,require,mesh_actor)
        if STEP in ('ceiling','edgefloor','edgewalls','edgetop'):
            audit_upper_landing(STEP,DESCRIPTION,world,player,scan,require,mesh_actor)
        if STEP in ('door','walk'):
            RESULT['clear_frame_cm']=audit_upper_stair(world,player,scan,require,mesh_actor)
        assert not RESULT['gaps'],RESULT['gaps'][:10]
        return
    if ROOM=='SVC' and STEP!='study':
        clearance=audit_stair('walk' if STEP in ('lightcheck','rail') else STEP,world,player,scan,require,mesh_actor,ROOT/'AI/asset_manifest.json',DESCRIPTION['door'])
        if clearance is not None:RESULT['clear_frame_cm']=clearance
        if STEP=='lightcheck':verify_service_stair_lights(world,player)
        if STEP=='rail':check_basement_handrails(world,player)
        assert not RESULT['gaps'],RESULT['gaps'][:10]
        return
    x0,y0,x1,y1=DESCRIPTION['room']
    z=DESCRIPTION['floor']
    ceiling=DESCRIPTION['ceiling']
    east_inset=DESCRIPTION.get('east_inset',12)
    west_inset=DESCRIPTION.get('west_inset',12)
    clear_height=ceiling-z
    lo,hi=DESCRIPTION['door']
    entrance=ENTRANCE
    outward=OUTWARD
    edge=EDGE
    frames=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            if any(actor.actor_has_tag(tag) for tag in
                   ('GalleryFrame_'+ROOM,'MansionRoomFrame_'+ROOM,DESCRIPTION.get('shared_frame','None')))]
    legacy_door=[]
    if 'existing_frame' in DESCRIPTION:
        legacy_door=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                     if actor.actor_has_tag('EstateBasement') and part_name(actor).startswith('SM_Mansion_WideDoor')]
        frames=[actor for actor in legacy_door if part_name(actor)==DESCRIPTION['existing_frame']]
        assert len(legacy_door)==3 and len(frames)==1
    ignored=[player,*(legacy_door or frames)]
    # The crawlspace test checks each fitted liner and threshold separately.
    # These room traces measure the supporting floor and the wall around the cut.
    ignored.extend(actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                   if actor.actor_has_tag('MansionMissionPoint.Crawlspace'))
    trim=[]
    finished_floor_with_trim=STEP=='finishfloor' and ROOM in BASEMENT_SCAN_FLOORS and ROOM in FITTED_TRIM
    new_trim=any(actor.actor_has_tag(f'MansionRoom_{ROOM}_finishwall') for actor in
                 unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor))
    painted_wall_only=('PLANT','B_BACK','SEC','WORK','STORE','B_HALL','B_SPINE','SERVICE','PLANT_R')
    if (STEP=='finishwall' and ROOM not in painted_wall_only) or new_trim or finished_floor_with_trim or (STEP in FINISH_STEPS and STEP!='finishfloor' and ROOM in FITTED_TRIM):
        trim=[mesh_actor(world,skirting(DESCRIPTION)['name'])]
        ignored+=trim
    lamps=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
           if actor.actor_has_tag('MansionRoomLamp_'+ROOM)]
    ignored+=lamps
    floor_part=PARTS['floor']
    slabs=[mesh_actor(world,name) for name in (floor_part['name'],*floor_part.get('others',[]))]
    slab=slabs[0]
    static_actors=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    terrace_frames=[actor for actor in static_actors if ROOM=='LIVING' and actor.actor_has_tag('MansionRoomFrame_LIVING_Terrace')]
    late_props=[actor for actor in static_actors if any(actor.actor_has_tag('MansionFitting.'+key)
        for key in {'LIVING':('g_living_sofa',),'KITCHEN':('g_kitchen_wallcounter','g_kitchen_cooking'),
                    'SEC':('obj_server',),'PLANT':('power_b1',),'PLANT_R':('power_r',),
                    'UTILITY':('power_g',),'CLEAN':('power_f1',)}.get(ROOM,()))]
    ignored+=terrace_frames+late_props
    blind=[actor for actor in static_actors if ROOM=='A_BED' and actor.actor_has_tag('MansionRoom_A_BED_blind')]
    ignored+=blind
    if ROOM=='PANIC':
        fitout=[actor for actor in static_actors if any(actor.actor_has_tag('MansionFitting.'+key)
                 for key in ('f1_panic_primarything','f1_panic_smallthings','obj_safe'))]
        ignored+=fitout
        if fitout:
            RESULT['safe_room_fittings']=len(fitout)
    powder_windows=[actor for actor in static_actors if ROOM=='WC_G' and actor.actor_has_tag(POWDER_WINDOW_TAG)]
    library_windows,library_jambs=[],[]
    if ROOM in SOUTH_GLAZING:
        window_tag,jamb_tag,_=SOUTH_GLAZING[ROOM]
        library_windows=[actor for actor in static_actors if actor.actor_has_tag(window_tag)]
        library_jambs=[actor for actor in static_actors if actor.actor_has_tag(jamb_tag)]
    west_windows,west_casings=[],[]
    if ROOM in WEST_GLAZING:
        window_tag,casing_tag,_=WEST_GLAZING[ROOM]
        west_windows=[actor for actor in static_actors if actor.actor_has_tag(window_tag)]
        west_casings=[actor for actor in static_actors if actor.actor_has_tag(casing_tag)]
    north_windows,north_casings=[],[]
    if ROOM in NORTH_GLAZING:
        window_tag,casing_tag,_=NORTH_GLAZING[ROOM]
        north_windows=[actor for actor in static_actors if actor.actor_has_tag(window_tag)]
        north_casings=[actor for actor in static_actors if actor.actor_has_tag(casing_tag)]
    bath_windows=[actor for actor in static_actors if ROOM=='G_BATH' and actor.actor_has_tag(GUEST_BATH_WINDOW_TAG)]
    upper_bath_side,upper_bath_tag,*_=UPPER_PRIVACY_GLAZING.get(ROOM,('',None))
    upper_bath_windows=[actor for actor in static_actors if upper_bath_tag and actor.actor_has_tag(upper_bath_tag)]
    service_windows=[actor for actor in static_actors if ROOM in SERVICE_EAST_GLAZING
                     and actor.actor_has_tag(f'MansionServiceEastWindow_{ROOM}')]
    bath_shower=[actor for actor in static_actors if ROOM in BATH_SHOWER_SITES
                 and actor.actor_has_tag(BATH_SHOWER_SITES[ROOM][0])]
    guest_beds=[actor for actor in static_actors if ROOM=='GUEST' and actor.actor_has_tag(GUEST_BED_TAG)]
    guest_bedside=[actor for actor in static_actors if ROOM=='GUEST' and actor.actor_has_tag(GUEST_BEDSIDE_TAG)]
    guest_pillows=[actor for actor in static_actors if ROOM=='GUEST' and actor.actor_has_tag(GUEST_PILLOWS_TAG)]
    upstairs_beds,upstairs_pillows,upstairs_bedside=[],[],[]
    if ROOM in UPSTAIRS_BEDS:
        upstairs_bed_site,bed_tag,table_tag,_,bedside_receipt=UPSTAIRS_BEDS[ROOM]
        _,pillow_tag,_=BED_PILLOWS[ROOM]
        upstairs_beds=[actor for actor in static_actors if actor.actor_has_tag(bed_tag)]
        upstairs_bedside=[actor for actor in static_actors if actor.actor_has_tag(table_tag)]
        upstairs_pillows=[actor for actor in static_actors if actor.actor_has_tag(pillow_tag)]
    ignored+=guest_beds+guest_bedside+guest_pillows+bath_shower+upstairs_beds+upstairs_bedside+upstairs_pillows
    library_seating=[actor for actor in static_actors if ROOM in READING_ROOMS and actor.actor_has_tag(READING_ROOMS[ROOM][0])]
    pool_parts=[actor for actor in static_actors if ROOM=='SPA' and actor.actor_has_tag('MansionRoom_SPA_basin')]
    pool_fixtures=[actor for actor in static_actors if ROOM=='SPA' and actor.actor_has_tag(POOL_LAMP_TAG)]
    if ROOM=='SPA' and (pool_parts or STEP=='basin'):
        check_pool_basin(world,player,slab,pool_parts,pool_fixtures)
    if ROOM=='SPA' and (pool_fixtures or STEP=='basinlights'):
        verify_pool_basin_lights(world,player,pool_parts,pool_fixtures)
    water=[actor for actor in static_actors if ROOM=='SPA' and actor.actor_has_tag('MansionRoom_SPA_water')]
    if ROOM=='SPA' and (water or STEP=='water'):
        verify_pool_water(water,pool_parts)
    pool_seats=[actor for actor in static_actors if ROOM=='SPA' and actor.actor_has_tag(POOL_SEATING_TAG)]
    ignored+=pool_seats
    if ROOM=='SPA' and (pool_seats or STEP=='primarything'):
        verify_pool_loungers(world,player,slab,pool_seats)
    towels=[actor for actor in static_actors if ROOM=='SPA' and actor.actor_has_tag(POOL_TOWEL_TAG)]
    ignored+=towels
    if ROOM=='SPA' and (towels or STEP=='smallthings'):
        verify_pool_towels(world,player,slab,towels)
    changing=[actor for actor in static_actors if ROOM=='CHANGE' and actor.actor_has_tag(CHANGING_FURNITURE_TAG)]
    ignored+=changing
    if ROOM=='CHANGE' and (changing or STEP=='primarything'):
        verify_changing_room_furniture(world,player,slab,changing)
    changing_linen=[actor for actor in static_actors if ROOM=='CHANGE' and actor.actor_has_tag(CHANGING_LINEN_TAG)]
    ignored+=changing_linen
    if ROOM=='CHANGE' and (changing_linen or STEP=='smallthings'):
        verify_changing_room_linen(world,player,changing,changing_linen)
    shower=[actor for actor in static_actors if ROOM=='CHANGE' and actor.actor_has_tag(CHANGING_SHOWER_TAG)]
    ignored+=shower
    if ROOM=='CHANGE' and (shower or STEP=='shower'):
        verify_changing_shower(world,player,slab,shower)
    gym_weights=[actor for actor in static_actors if ROOM=='GYM' and actor.actor_has_tag(GYM_WEIGHTS)]
    ignored+=gym_weights
    if ROOM=='GYM' and (gym_weights or STEP=='primarything'):
        verify_gym_weights(world,player,slab,gym_weights)
    hydration=[actor for actor in static_actors if ROOM=='GYM' and actor.actor_has_tag(GYM_HYDRATION)]
    ignored+=hydration
    mirrors=[actor for actor in static_actors if ROOM=='GYM' and actor.actor_has_tag(GYM_MIRROR_TAG)]
    ignored+=mirrors
    treadmills=[actor for actor in static_actors if ROOM=='GYM' and actor.actor_has_tag(GYM_CARDIO_TAG)]
    ignored+=treadmills
    if ROOM=='GYM' and (treadmills or STEP=='cardio'):
        treadmill,=treadmills
        verify_gym_treadmill(world,player,slab,treadmill)
    tables=[actor for actor in static_actors if ROOM=='MASS' and actor.actor_has_tag(TREATMENT_TABLE_TAG)]
    ignored+=tables
    treatment_linen=[actor for actor in static_actors if ROOM=='MASS' and actor.actor_has_tag(TREATMENT_LINEN_TAG)]
    ignored+=treatment_linen
    if ROOM=='MASS' and (tables or STEP=='primarything'):
        table,=tables
        verify_treatment_table(world,player,slab,table,treatment_linen)
        if treatment_linen or STEP=='smallthings':verify_treatment_linen(world,player,table,treatment_linen)
    if ROOM=='GYM' and (hydration or STEP=='smallthings'):
        verify_gym_hydration(world,player,slab,hydration)
    seating=[actor for actor in static_actors if ROOM=='LIVING' and actor.actor_has_tag('MansionLivingSeats')]
    dining_furniture=[actor for actor in static_actors if ROOM=='DINING' and actor.actor_has_tag(DINING_FURNITURE_TAG)]
    kitchen_island=[actor for actor in static_actors if ROOM=='KITCHEN' and actor.actor_has_tag(KITCHEN_ISLAND_TAG)]
    tabletop=[actor for actor in static_actors if actor.actor_has_tag(TABLETOP_TAG+ROOM)]
    ignored+=seating+dining_furniture+kitchen_island+tabletop
    washers=[actor for actor in static_actors if ROOM=='LAUNDRY' and actor.actor_has_tag(LAUNDRY_WASHER_TAG)]
    if ROOM=='LAUNDRY' and (washers or STEP=='primarything'):
        washer,=washers
        verify_family_laundry_washer(world,player,slabs,washer)
    laundry_baskets=[actor for actor in static_actors if ROOM=='LAUNDRY' and actor.actor_has_tag(LAUNDRY_BASKET_TAG)]
    if ROOM=='LAUNDRY' and (laundry_baskets or STEP=='smallthings'):
        washer,=washers
        verify_tabletop_prop(world,player,washer,laundry_baskets,'laundry_basket_layout.json')
    ignored+=washers+laundry_baskets
    staff_seats=[actor for actor in static_actors if ROOM=='STAFF' and actor.actor_has_tag(STAFF_SEATING_TAG)]
    ignored+=staff_seats
    staff_tabletop=[actor for actor in static_actors if ROOM=='STAFF' and actor.actor_has_tag(STAFF_TABLETOP_TAG)]
    staff_cupboard=[actor for actor in static_actors if ROOM=='STAFF' and actor.actor_has_tag(STAFF_CUPBOARD_TAG)]
    ignored+=staff_tabletop+staff_cupboard
    coat_furniture=[actor for actor in static_actors if ROOM=='COAT' and actor.actor_has_tag(COAT_FURNITURE_TAG)]
    coat_basket=[actor for actor in static_actors if ROOM=='COAT' and actor.actor_has_tag(COAT_BASKET_TAG)]
    library_shelves=[actor for actor in static_actors if ROOM=='LIB' and actor.actor_has_tag(LIBRARY_SHELF_TAG)]
    library_books=[actor for actor in static_actors if ROOM=='LIB' and actor.actor_has_tag(LIBRARY_BOOK_TAG)]
    ignored+=coat_furniture+coat_basket+library_shelves+library_books+library_seating
    dress_storage=[actor for actor in static_actors if ROOM in DRESS_STORAGE_ROOMS and actor.actor_has_tag(dress_tag(GUEST_DRESS_STORAGE_TAG))]
    dress_linen=[actor for actor in static_actors if ROOM in DRESS_STORAGE_ROOMS and actor.actor_has_tag(dress_tag(GUEST_DRESS_LINEN_TAG))]
    clothes_rail=[actor for actor in static_actors if ROOM in DRESS_RAILS and actor.actor_has_tag(DRESS_RAILS[ROOM][0])]
    ignored+=dress_storage+dress_linen+clothes_rail
    media_equipment=[actor for actor in static_actors if ROOM=='MEDIA' and actor.actor_has_tag(MEDIA_EQUIPMENT_TAG)]
    media_accessories=[actor for actor in static_actors if ROOM=='MEDIA' and actor.actor_has_tag(MEDIA_ACCESSORIES_TAG)]
    media_racks=[actor for actor in static_actors if ROOM=='MEDIA' and actor.actor_has_tag(MEDIA_RACK_TAG)]
    ignored+=media_equipment+media_accessories+media_racks
    wine_furniture=[actor for actor in static_actors if ROOM=='WINE' and actor.actor_has_tag(WINE_FURNITURE_TAG)]
    wine_bottles=[actor for actor in static_actors if ROOM=='WINE' and actor.actor_has_tag(WINE_BOTTLES_TAG)]
    ignored+=wine_furniture+wine_bottles
    linen_storage=[actor for actor in static_actors if ROOM=='TOWEL' and actor.actor_has_tag(LINEN_STORAGE_TAG)]
    linen_baskets=[actor for actor in static_actors if ROOM=='TOWEL' and actor.actor_has_tag(LINEN_BASKETS_TAG)]
    ignored+=linen_storage+linen_baskets
    washroom=[actor for actor in static_actors if WASHROOM_FITTINGS and actor.actor_has_tag(WASHROOM_TAG)]
    washroom_small=[actor for actor in static_actors if WASHROOM_SMALL and actor.actor_has_tag(WASHROOM_SMALL_TAG)]
    bath_vanities=[actor for actor in static_actors if ROOM in VANITY_ROOMS and actor.actor_has_tag(VANITY_TAG)]
    ignored+=washroom+washroom_small+bath_vanities
    service_shelves=[actor for actor in static_actors if ROOM in SERVICE_SHELVES and actor.actor_has_tag(service_shelf_tag())]
    mud_bench=[actor for actor in static_actors if ROOM=='MUD' and actor.actor_has_tag(MUDROOM_BENCH)]
    service_props={key:[actor for actor in static_actors if actor.actor_has_tag(service_prop_tag(key))]
                   for key,_,_,_ in SERVICE_SCAN_PROPS.get(ROOM,{}).values()}
    ignored+=service_shelves+mud_bench+[actor for actors in service_props.values() for actor in actors]
    plant_air=[actor for actor in static_actors if ROOM=='PLANT' and actor.actor_has_tag(PLANT_AIR_HANDLER_TAG)]
    roof_air=[actor for actor in static_actors if ROOM=='PLANT_R' and actor.actor_has_tag(ROOF_AIR_HANDLER_TAG)]
    extinguisher_tag='MansionRoofFireExtinguisher' if ROOM=='PLANT_R' else PLANT_EXTINGUISHER_TAG
    plant_extinguisher=[actor for actor in static_actors if ROOM in ('PLANT','PLANT_R') and actor.actor_has_tag(extinguisher_tag)]
    ignored+=plant_air+roof_air+plant_extinguisher
    back_alarm=[actor for actor in static_actors if ROOM=='B_BACK' and actor.actor_has_tag(BACK_HALL_ALARM_TAG)]
    floor_alarm=[actor for actor in static_actors if ROOM in FLOOR_ALARM_SITES and actor.actor_has_tag(FLOOR_ALARM_TAG)]
    hall_switches=[actor for actor in static_actors if actor.actor_has_tag(HALL_SWITCH_TAG+ROOM)]
    staff_lockers=[actor for actor in static_actors if ROOM=='LOCKERS' and actor.actor_has_tag(STAFF_LOCKERS_TAG)]
    lockers_basket=[actor for actor in static_actors if ROOM=='LOCKERS' and actor.actor_has_tag(STAFF_LOCKERS_BASKET_TAG)]
    ignored+=staff_lockers+lockers_basket+hall_switches
    ignored+=back_alarm+floor_alarm
    racks=[actor for actor in static_actors if ROOM=='SEC' and actor.actor_has_tag(MONITORING_RACK_TAG)]
    ignored+=racks
    monitoring_desk=[actor for actor in static_actors if ROOM=='SEC' and actor.actor_has_tag(MONITORING_DESK_TAG)]
    ignored+=monitoring_desk
    screens=[actor for actor in static_actors if ROOM=='SEC' and actor.actor_has_tag(MONITORING_DISPLAY_TAG)]
    ignored+=screens
    bench=[actor for actor in static_actors if ROOM=='WORK' and actor.actor_has_tag(WORKSHOP_BENCH_TAG)]
    ignored+=bench
    chests=[actor for actor in static_actors if ROOM=='WORK' and actor.actor_has_tag(WORKSHOP_CHEST_TAG)]
    ignored+=chests
    stored_shelves=[actor for actor in static_actors if ROOM=='STORE' and actor.actor_has_tag(STORE_SHELF_TAG)]
    stored_crates=[actor for actor in static_actors if ROOM=='STORE' and actor.actor_has_tag(STORE_CRATE_TAG)]
    ignored+=stored_shelves+stored_crates
    if ROOM=='STORE' and (stored_shelves or STEP=='primarything'):
        verify_store_shelves(world,player,slab,stored_shelves,stored_crates)
    if ROOM=='WORK' and (bench or STEP=='primarything'):
        verify_workshop_bench(world,player,slab,bench)
    if ROOM=='WORK' and (chests or STEP=='smallthings'):
        chest,=chests
        workbench,=[actor for actor in bench if part_name(actor)==WORKSHOP_BENCH_ID]
        verify_workshop_tool_chest(world,player,workbench,chest)
    if ROOM=='SEC' and (racks or STEP=='primarything'):
        rack,=racks
        verify_monitoring_rack(world,player,slab,rack)
    if ROOM=='SEC' and (monitoring_desk or STEP=='smallthings'):
        verify_monitoring_workstation(world,player,slab,monitoring_desk)
    if ROOM=='SEC' and (screens or STEP=='monitor'):
        screen,=screens
        desk,=[actor for actor in monitoring_desk if part_name(actor)=='wooden_table_02_2k']
        verify_monitoring_display(world,player,desk,screen)
    if ROOM=='PLANT' and (plant_air or STEP=='primarything'):
        verify_plant_air_handler(world,player,slab,plant_air)
    if ROOM=='PLANT_R' and (roof_air or STEP=='primarything'):
        verify_roof_air_handler(world,player,slab,roof_air)
    if ROOM in ('PLANT','PLANT_R') and (plant_extinguisher or STEP=='smallthings'):
        extinguisher,=plant_extinguisher
        verify_plant_extinguisher(world,player,slab,extinguisher)
    cinema_panels=[actor for actor in static_actors if ROOM=='CIN' and actor.actor_has_tag('MansionRoom_CIN_acoustic')]
    cinema_seats=[actor for actor in static_actors if ROOM=='CIN' and actor.actor_has_tag(CINEMA_SEATING_TAG)]
    cinema_screen_parts=[actor for actor in static_actors if ROOM=='CIN' and any(
        actor.actor_has_tag('MansionRoom_CIN_'+tag) for tag in ('ScreenFrame','ProjectionSurface'))]
    cinema_controller=[actor for actor in static_actors if ROOM=='CIN' and actor.actor_has_tag(CINEMA_TABLE_TAG)]
    cinema_projector=[actor for actor in static_actors if ROOM=='CIN' and actor.actor_has_tag(CINEMA_PROJECTOR_TAG)]
    cinema_speakers=[actor for actor in static_actors if ROOM=='CIN' and actor.actor_has_tag(CINEMA_SPEAKER_TAG)]
    cinema_wash=[actor for actor in static_actors if ROOM=='CIN' and actor.actor_has_tag(CINEMA_WASH_TAG)]
    ignored+=cinema_panels+cinema_seats+cinema_screen_parts+cinema_controller+cinema_projector+cinema_speakers+cinema_wash
    spa_storage=[actor for actor in static_actors if ROOM=='WELL_STORE' and actor.actor_has_tag(SPA_STORAGE_TAG)]
    spa_store_linen=[actor for actor in static_actors if ROOM=='WELL_STORE' and actor.actor_has_tag(SPA_STORE_LINEN)]
    ignored+=spa_storage+spa_store_linen
    linked_frames=[actor for actor in static_actors if any(
        actor.actor_has_tag('MansionRoomFrame_'+key) for key,entry_room in ENTRY_ROOMS.items() if entry_room==ROOM)]
    rear_frames=[actor for actor in static_actors
                 if (ROOM in ('LIFT','B_BACK') and actor.actor_has_tag('MansionRoomFrame_LIFT_Rear')) or
                 (ROOM=='PLANT_R' and actor.actor_has_tag('MansionRoomFrame_PLANT_R_Rear'))]
    stair_frames=[actor for actor in static_actors if
                  (ROOM=='SERVICE' and actor.actor_has_tag('MansionRoomFrame_G_SVC_UpStart')) or
                  (ROOM in ('F_SPINE','SAFE_HALL') and any(actor.actor_has_tag(tag) for tag in
                   ('MansionRoomFrame_G_SVC_UpperExit','MansionRoomFrame_F1_SVC_UpStart')))]
    # Fit checks measure structural backing behind neighboring door trim.
    # Player movement and each room's frame clearance still use its collision.
    ignored+=linked_frames+rear_frames+stair_frames
    if ROOM=='PLANT_R':
        guard_names=('SM_Mansion_RoofWalkPerimeter','SM_Mansion_EastRoofTerracePerimeter')
        ignored.extend(actor for actor in static_actors if part_name(actor) in guard_names)
        bearings=[mesh_actor(world,name) for name in ('SM_Mansion_ControlledVestibuleCeiling',
                   'SM_Mansion_UpperSafeRoomCeiling','SM_Mansion_UpperServiceHallCeiling','SM_Mansion_UpperServiceHallNorth')]
        for y in (1300.4,1305,1309,1330,*range(1360,1880,25),1885,1899.6):
            for x in range(3135,3600,25):
                hit=scan(world,(x,y,z-31),(x,y,z-48),[player,*slabs])
                require(hit,bearings,f'Roof plant support X{x} Y{y:g}')
                if hit:assert abs(hit[5].z-z+35)<.3,(x,y,hit[5].z)
        if not ENTRY_STAGED:
            upper_decks=[mesh_actor(world,name) for name in ('SM_Mansion_RoofWalkEastDeck','SM_Mansion_EastRoofTerraceDeck')]
            for x in range(lo+12,hi-8,8):
                for y in (1299.6,1300.,1300.4,1899.6,1900.,1900.4):
                    hit=scan(world,(x,y,z+5),(x,y,z-8),ignored)
                    require(hit,[*slabs,*upper_decks],f'Roof room entrance join X{x} Y{y:g}')
                    if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5].z)
    floor_extras=[actor for actor in static_actors if part_name(actor) in (
        'SM_Mansion_UpperLoungeSupport','SM_Mansion_DiningRoofPiers')]
    service_door=[]
    if ROOM=='SERVICE':
        guard=[actor for actor in static_actors if part_name(actor)=='SM_Mansion_G_ServiceLandingGuard']
        service_door=[actor for actor in static_actors if actor.actor_has_tag('MansionE2Fit')
                      and part_name(actor).startswith('SM_Mansion_WideDoor')]
        ignored+=guard
        floor_extras+=service_door
    if ROOM=='DINING':
        old_names={'SM_Mansion_UpperLoungeFoundation','SM_Mansion_UpperLoungeSupport'}
        assert not any(part_name(actor) in old_names for actor in static_actors)
        pier_step=STEP if STEP in ('floor','north') else 'east'
        piers,=[actor for actor in floor_extras if part_name(actor)==dining_piers(pier_step)['name']]
        bearing=PARTS['ceiling']['name'] if STEP not in ('floor','north','east','south','west') else 'SM_Mansion_UpperLoungeFloor'
        decks=[actor for actor in static_actors if part_name(actor)==bearing]
        assert len(decks)==1
        for ax,ay,_,bx,by,_ in dining_piers(pier_step)['pieces']:
            x,y=(ax+bx)/2,(ay+by)/2
            require(scan(world,(x,y,4),(x,y,-9),[player,piers]),[slab],f'Pier base at X{x} Y{y}')
            require(scan(world,(x,y,351),(x,y,364),[player,piers]),decks,f'Pier cap at X{x} Y{y}')
    for x in (*range(x0+west_inset+3,x1-east_inset+2,25),x1-east_inset):
        for y in (y0+11,*range(y0+20,y1-11,25),y1-11):
            if pool_parts and POOL_CLEAR[0]<=x<=POOL_CLEAR[2] and POOL_CLEAR[1]<=y<=POOL_CLEAR[3]:
                continue
            hit=scan(world,(x,y,z+5),(x,y,z-12),[*ignored,*floor_extras])
            require(hit,slabs,f'Floor at X{x} Y{y}')
            if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5])
    if ROOM=='A_BED':
        joins=[(x,710+offset) for x in range(25,585,25) for offset in (-.4,0,.4)]
        joins.extend((300+offset,y) for y in range(725,990,25) for offset in (-.4,0,.4))
        for x,y in joins:
            hit=scan(world,(x,y,z+3),(x,y,z-8),ignored)
            require(hit,slabs,f'Upper floor join at X{x} Y{y}')
            if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5])
    if ROOM=='M_DRESS':
        for x in range(x0+16,x1-east_inset,15):
            for y in (2309.65,2310,2310.35):
                hit=scan(world,(x,y,z+3),(x,y,z-8),ignored)
                require(hit,slabs,f'Dining to kitchen deck join at X{x} Y{y}')
                if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5])
    if ROOM in ('F_BACK','LAUNDRY'):
        join_ignored=ignored
        if ROOM=='F_BACK':
            joins=[(x,2300+offset) for x in range(x0+12,x1-11,12) for offset in (-.4,0,.4)]
            joins.extend((3000+offset,y) for y in range(y0+12,2300,12) for offset in (-.4,0,.4))
        else:
            joins=[(x,2300+offset) for x in range(x0+22,x1-11,12) for offset in (-.4,0,.4)]
            joins.extend((2415+offset,y) for y in range(y0+22,2300,12) for offset in (-.4,0,.4))
            join_ignored=[*ignored,mesh_actor(world,'SM_Mansion_UpperWalls')]
        for x,y in joins:
            hit=scan(world,(x,y,z+3),(x,y,z-8),join_ignored)
            require(hit,slabs,f'Service gallery slab join at X{x:g} Y{y:g}')
            if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5])
    approach=mesh_actor(world,DESCRIPTION['approach'])
    if not ENTRY_STAGED:
        for coordinate in range(math.ceil(lo+8),math.ceil(hi-5),8):
            for amount in (12,10.4,10,9.6,8,.4,0,-.4,-8):
                x,y=door_point(coordinate,edge-amount*outward)
                hit=scan(world,(x,y,z+5),(x,y,z-10),ignored)
                require(hit,[*slabs,approach],f'Threshold at X{x} Y{y}')
                if hit:assert abs(hit[5].z-z)<.25,(x,y,hit[5])

    order=('floor','north','east','south','west','ceiling','edgefloor','edgewalls','edgetop','door','walk')
    progress=order.index('walk' if STEP in FINISH_STEPS else STEP)
    targets={side:[mesh_actor(world,name) for name in [part['name'],*part.get('others',[])]]
             for side,part in PARTS.items() if order.index(side)<=progress}
    occupied_ceilings={'SM_Mansion_StudyCeiling','SM_Mansion_GuestGalleryCeiling','SM_Mansion_FrontHallCeiling','SM_Mansion_UpperLoungeFloor','SM_Mansion_UpperCeiling',
                       'SM_Mansion_UpperBridge',PARTS['ceiling']['name']}
    occupied_ceilings.update(f'SM_Mansion_{stem}Ceiling' for stem,_ in ROOMS.values())
    ceiling_meshes=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                    if actor.static_mesh_component.static_mesh and actor.static_mesh_component.static_mesh.get_name() in occupied_ceilings]
    for side,walls in targets.items():
        if side in ('floor','ceiling'):continue
        stations=range(x0+west_inset+2,x1-east_inset+1,14) if side in ('north','south') else range(y0+18,y1-11,14)
        cuts=PARTS[side].get('cuts',[])
        cut_axis=0 if side in ('north','south') else 1
        jamb_edges={bounds[index] for bounds in cuts for index in (cut_axis,cut_axis+3)}
        if side==entrance:jamb_edges.update((lo,hi))
        stations=[value for u in stations for value in ((u-.5,u+.5) if u in jamb_edges else (u,))]
        opening_edges={bounds[index] for bounds in cuts for index in (2,5)}
        heights=[]
        for h in (1,*range(15,clear_height,25),clear_height-1,clear_height+1):
            # Check both faces of a beveled opening edge, avoiding a tangent hit.
            heights.extend((h-.5,h+.5) if z+h in opening_edges else (h,))
        shared_guard=PARTS[side].get('shared_guard')
        if shared_guard:
            boundary,height=shared_guard
            heights.extend((height-z-.5,height-z+.5))
            stations=[value for u in stations for value in ((u-.5,u+.5) if u==boundary else (u,))]
        for u in stations:
            for h in heights:
                height=z+h
                opening=any(bounds[cut_axis]<u<bounds[cut_axis+3] and bounds[2]<height<bounds[5]
                            for bounds in cuts)
                opening=opening or (side==entrance and lo<u<hi and h<220)
                if side in ('north','south'):
                    marker,direction=(y1,1) if side=='north' else (y0,-1)
                    a,b=(u,marker-24*direction,height),(u,marker+50*direction,height)
                else:
                    border=x1 if side=='east' else x0
                    sign=1 if side=='east' else -1
                    a,b=(border-32*sign,u,height),(border+40*sign,u,height)
                excluded=[*ignored,*ceiling_meshes] if height>=ceiling else ignored
                if side=='east' and service_door:excluded=[*excluded,*service_door]
                if side==entrance and legacy_door:excluded=[*excluded,*legacy_door]
                if side=='west' and opening and powder_windows:excluded=[*excluded,*powder_windows]
                if side=='west' and west_windows:excluded=[*excluded,*west_windows,*west_casings]
                if side==upper_bath_side and upper_bath_windows:excluded=[*excluded,*upper_bath_windows]
                if side=='north' and bath_windows:excluded=[*excluded,*bath_windows]
                if side=='north' and north_windows:excluded=[*excluded,*north_windows,*north_casings]
                if side=='east' and service_windows:excluded=[*excluded,*service_windows]
                if side=='south' and library_windows:excluded=[*excluded,*library_windows,*library_jambs]
                hit=scan(world,a,b,excluded)
                if opening:assert not hit,('planned opening blocked',side,u,h,part_name(hit[9]) if hit else None)
                else:
                    expected=walls
                    if shared_guard:
                        boundary,top=shared_guard
                        expected=[walls[1] if u<boundary and height<top else walls[0]]
                    require(hit,expected,f'{side} joint at {u}, {h}')

    if 'ceiling' in targets:
        for x in (*range(x0+west_inset+1,x1-east_inset+2,22),x1-east_inset):
            for y in (y0+11,*range(y0+20,y1-11,22),y1-11):
                hit=scan(world,(x,y,ceiling-6),(x,y,ceiling+9),ignored)
                if ROOM=='LIFT':
                    left,front,right,back=DESCRIPTION['shaft']
                    if left<=x<=right and front<=y<=back:
                        assert not hit,('Shaft mouth covered',x,y)
                        continue
                require(hit,targets['ceiling'],f'Ceiling at X{x} Y{y}')
                if hit:assert abs(hit[5].z-ceiling)<.25,(x,y,hit[5])
    if ROOM=='C_BED' and 'west' in targets:
        for y in (389.6,390.,390.4,396.,409.6,410.,410.4):
            for h in range(10,clear_height,25):
                hit=scan(world,(2430,y,z+h),(2370,y,z+h),ignored)
                require(hit,targets['west'],f'B to C shared wall return at Y{y} Z{z+h}')
                # At the beveled meeting edges the nested support tabs may be the first faces.
                if hit:assert 2405.5<hit[5].x<2410.2,(y,h,hit[5])
    if progress>=order.index('edgefloor'):
        for x,y in ([(x,y) for x in range(x0+west_inset,x1-east_inset+1,8) for y in (y0+11,y0+15,y1-15,y1-11)]
                    +[(x,y) for x in (x0+west_inset,x1-east_inset) for y in range(y0+11,y1-10,8)]):
            require(scan(world,(x,y,z+4),(x,y,z-9),[*ignored,*floor_extras]),slabs,f'Floor edge {x}, {y}')
    if progress>=order.index('edgewalls'):
        for a,b,eastwest in ((x0+22,x0-31,'west'),(x1-22,x1+31,'east')):
            for near,far,northsouth in ((y0+25,y0-41,'south'),(y1-25,y1+25,'north')):
                if ROOM=='B_DRESS' and (northsouth,eastwest)==('south','east'):
                    # Keep the diagonal on the dressing return until it crosses the wall face.
                    far=y0-25
                candidates=targets[eastwest]+targets[northsouth]
                for h in range(6,clear_height,8):
                    require(scan(world,(a,near,z+h),(b,far,z+h),ignored),candidates,f'Corner {northsouth} {eastwest} at Z{h}')
        if ROOM=='STAFF':
            for x in (2391.75,2392.25,*range(2393,2411)):
                for h in (1,4,*range(25,clear_height,25)):
                    require(scan(world,(x,975,z+h),(x,998,z+h),ignored),
                            targets['north'],f'Hall wall splice at X{x:g} Z{z+h}')
    if progress>=order.index('edgetop'):
        for x,y in ([(x,y) for x in range(x0+west_inset,x1-east_inset+1,8) for y in (y0+12,y1-12)]
                    +[(x,y) for x in (x0+west_inset,x1-east_inset) for y in range(y0+12,y1-11,8)]):
            require(scan(world,(x,y,ceiling-3),(x,y,ceiling+8),ignored),targets['ceiling'],f'Ceiling edge {x}, {y}')
        wall_actors=[actor for side in ('north','east','south','west') for actor in targets[side]]
        if ROOM=='LIFT':
            left,front,right,back=DESCRIPTION['shaft']
            lips=[(x,y) for x in range(left+5,right,25) for y in (front-2,back+2)]
            lips.extend((x,y) for x in (left-2,right+2) for y in range(front+5,back,25))
            for x,y in lips:
                hit=scan(world,(x,y,ceiling-4),(x,y,ceiling+7),ignored)
                require(hit,targets['ceiling'],f'Shaft-side ceiling edge X{x} Y{y}')
                if hit:assert abs(hit[5].z-ceiling)<.25
        outer_north=y1+5 if PARTS['north'].get('exterior')=='north' else y1-5
        outer_south=y0-5 if PARTS['south'].get('exterior')=='south' else y0+5
        bearings=[(x,y) for x in range(x0+20,x1-17,25) for y in (outer_north,outer_south)]
        bearings.extend((x,y) for x in (x0+5,x1-5) for y in range(y0+20,y1-17,25))
        for x,y in bearings:
            if ROOM=='SERVICE' and x>=3385:
                # The existing vestibule uses one mesh for its soffit and walls.
                # Sample the soffit just inside its flush return instead of starting in the solid wall.
                sx,sy=min(x,3575),min(max(y,1013),1287)
                hit=scan(world,(sx,sy,ceiling-7),(sx,sy,ceiling+10),ignored)
                require(hit,[targets['ceiling'][1]],f'E2 integrated soffit at {sx}, {sy}')
                if hit:assert abs(hit[5].z-ceiling)<.3,(sx,sy,hit[5])
                continue
            hit=scan(world,(x,y,ceiling-7),(x,y,ceiling+10),[*ignored,*wall_actors,*floor_extras])
            require(hit,[*ceiling_meshes,*targets['ceiling']],f'Ceiling bearing {x}, {y}')
            if hit:assert abs(hit[5].z-ceiling)<.3,(x,y,hit[5])
        if ROOM=='SERVICE':
            for y in range(1030,1271,20):
                for offset in (-.4,0.,.4):
                    x=3385+offset
                    require(scan(world,(x,y,ceiling-4),(x,y,ceiling+7),ignored),targets['ceiling'],f'E2 soffit join at X{x} Y{y}')
                    x=3400+offset
                    hit=scan(world,(x,y,z+3),(x,y,z-8),[*ignored,*floor_extras])
                    require(hit,slabs,f'E2 floor join at X{x} Y{y}')
                    if hit:assert abs(hit[5].z-z)<.3,(x,y,hit[5])
    if progress>=order.index('door'):
        frame,=frames
        assert str(frame.static_mesh_component.get_collision_profile_name())=='BlockAll'
        width=[]
        center=(lo+hi)/2
        location=frame.get_actor_location()
        pivot=(location.x,location.y)
        frame_depth=pivot[DOOR_AXIS]
        assert abs(pivot[CROSS_AXIS]-center)<.1 and abs(frame_depth-edge)<=10
        for h in (55,110,175):
            start=(*door_point(center,frame_depth),z+h)
            hits=[scan(world,start,(*door_point(at,frame_depth),z+h),[player]) for at in (lo-15,hi+15)]
            assert all(hit and hit[9] in (legacy_door or [frame]) for hit in hits),hits
            width.append(hits[1][5].y-hits[0][5].y if DOOR_AXIS==0 else hits[1][5].x-hits[0][5].x)
        if legacy_door:
            assert min(width)>=135,width
            for coordinate in (center-35,center,center+35):
                for depth in (edge-9,edge,edge+9):
                    x,y=door_point(coordinate,depth)
                    surface=scan(world,(x,y,z+6),(x,y,z-8),[player])
                    assert surface and surface[9] in (frame,*slabs) and abs(surface[5].z-z)<2.6,(x,y,surface)
        else:assert abs(min(width)-(hi-lo-10))<.3,width
        RESULT['clear_frame_cm']=round(min(width),2)
        for before,after in ((edge-60*outward,edge+70*outward),(edge+70*outward,edge-60*outward)):
            hit=unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(*door_point(center,before),z+93),
                                                                    V(*door_point(center,after),z+93),42.,90.,
                                                                    'Pawn',False,[player],unreal.DrawDebugTrace.NONE,True)
            assert not hit,('Door blocks the player',hit)
            RESULT['probes']+=1
        if ROOM in ('LIFT','PLANT_R'):
            rear,=rear_frames
            assert str(rear.static_mesh_component.get_collision_profile_name())=='BlockAll'
            rear_lo,rear_hi=DESCRIPTION['rear_opening']
            point=rear.get_actor_location()
            assert abs(point.x-(rear_lo+rear_hi)/2)<.1 and abs(point.y-y1)<=10 and abs(point.z-z)<.1
            for height in (55,110,175):
                start=(point.x,point.y,z+height)
                hits=[scan(world,start,(x,point.y,z+height),[player]) for x in (rear_lo-15,rear_hi+15)]
                assert all(hit and hit[9]==rear for hit in hits),hits
                assert abs(hits[1][5].x-hits[0][5].x-(rear_hi-rear_lo-10))<.3,hits
            if ROOM=='PLANT_R':
                for before,after in ((y1-75,y1+125),(y1+125,y1-75)):
                    hit=unreal.SystemLibrary.capsule_trace_single_by_profile(world,V(point.x,before,z+93),
                        V(point.x,after,z+93),42.,90.,'Pawn',False,[player],unreal.DrawDebugTrace.NONE,True)
                    assert not hit,('North roof doorway blocked',hit)
                    RESULT['probes']+=1
    if STEP in FINISH_STEPS:
        verify_finish(world,player,slabs,targets,trim)
    if STEP=='wall_face' or (ROOM=='CIN' and (cinema_panels or STEP=='finishwall')):
        verify_basement_wall_finish(targets['south'])
    if ROOM in ('SPA','CHANGE','WELL_STORE') and new_trim:
        verify_basement_wall_finish(targets['north'])
    if ROOM in ('PLANT','SEC','B_SPINE') and STEP=='finishwall':
        verify_basement_wall_finish(targets['east'])
    if ROOM=='B_HALL' and STEP=='finishwall':
        verify_basement_wall_finish(targets['west'])
    if ROOM=='B_SPINE' and STEP in ('joinwall','match'):
        wall,=targets['west']
        component=wall.static_mesh_component
        finish=component.get_material(0)
        assert component.get_num_materials()==1 and finish.get_name()=='MI_LowerServiceHallCrossHallWall'
        assert finish.get_editor_property('parent').get_name()=='M_Surface_Master'
        assert finish.get_path_name().startswith('/Game/Assets/PolyHaven/')
        RESULT['cross_hall_finish']=finish.get_name()
    if ROOM=='SCULL' and STEP=='joinwall':
        walls=targets['north']
        for x in (2799.7,2799.96,2800.04,2800.3):
            for h in range(24,350,25):
                hit=scan(world,(x,2286,h),(x,2299,h),[player,*hall_switches])
                require(hit,walls,f'Staff kitchen wall seam X{x} Z{h}')
                if hit:assert abs(hit[5].y-2290)<.11,(x,h,hit[5])
    if ROOM in ('WORK','STORE') and STEP=='finishwall':
        verify_basement_wall_finish(targets['north'])
    if ROOM=='WORK' and STEP=='benchwall':
        verify_basement_wall_finish(targets['north'],'WORK_BENCH')
    if ROOM=='B_BACK' and STEP=='finishwall':
        for side in ('north','south'):
            wall=mesh_actor(world,PARTS[side]['name'])
            component=wall.static_mesh_component
            materials=[component.get_material(i) for i in range(component.get_num_materials())]
            plaster,=[item for item in materials if item.get_name()=='MI_BackServiceHallHallWall']
            assert plaster.get_editor_property('parent').get_name()=='M_Surface_Master'
            assert plaster.get_path_name().startswith('/Game/Assets/PolyHaven/')
        RESULT['service_hall_finished_walls']=2
    if ROOM=='B_BACK' and (back_alarm or STEP=='smallthings'):
        verify_back_hall_alarm(world,player,targets['north'],back_alarm)
    if ROOM in FLOOR_ALARM_SITES and (floor_alarm or STEP=='alarm'):
        verify_floor_alarm(world,player,targets[FLOOR_ALARM_SITES[ROOM][3]],floor_alarm)
    if ROOM in HALL_SWITCH_SITES and (hall_switches or STEP=='smallthings'):
        verify_wall_switch(world,player,targets['north'],hall_switches)
    if ROOM=='SERVICE' and STEP in ('finishwall','match'):
        for side in ('north','south','east'):
            component=mesh_actor(world,PARTS[side]['name']).static_mesh_component
            installed=[component.get_material(i) for i in range(component.get_num_materials())]
            material,=[item for item in installed if item.get_name()=='MI_StaffCorridorHallWall']
            assert material.get_editor_property('parent').get_name()=='M_Surface_Master'
        RESULT['service_corridor_painted_walls']=3
    if ROOM=='PLANT_R' and STEP in ('finishwall','match'):
        for side in ('north','south','east','west'):
            part=PARTS[side]
            component=mesh_actor(world,part['name']).static_mesh_component
            assert any(component.get_material(i).get_name()==f'MI_RoofPlantWashable{part["finish"]}'
                       for i in range(component.get_num_materials())),side
    if ROOM=='LOCKERS' and (staff_lockers or STEP=='primarything'):
        verify_staff_lockers(world,player,slab,staff_lockers)
    if ROOM=='LOCKERS' and (lockers_basket or STEP=='smallthings'):
        body,=[actor for actor in staff_lockers if part_name(actor)==CLOSED_CUPBOARD_IDS[0]]
        verify_tabletop_prop(world,player,body,lockers_basket,'staff_lockers_basket_layout.json')
    if ROOM=='CIN' and (cinema_panels or STEP=='finishwall'):
        verify_cinema_wall_panels(world,player,targets,cinema_panels)
    if ROOM=='CIN' and (cinema_seats or STEP=='primarything'):
        verify_cinema_seating(world,player,slab,cinema_seats)
    if ROOM=='CIN' and (cinema_screen_parts or STEP=='screen'):
        verify_cinema_screen(world,player,targets['west'],cinema_screen_parts)
    if ROOM=='CIN' and (cinema_controller or STEP=='smallthings'):
        verify_cinema_controller(world,player,slab,cinema_controller)
    if ROOM=='CIN' and (cinema_projector or STEP=='projector'):
        projector,=cinema_projector
        verify_cinema_projector(world,player,projector,targets['ceiling'])
    if ROOM=='CIN' and (cinema_speakers or STEP=='speakers'):
        verify_cinema_speakers(world,player,cinema_speakers,cinema_panels,targets['east'])
    if ROOM=='CIN' and (cinema_wash or STEP=='ceilingfill'):
        wash,=cinema_wash
        verify_cinema_ceiling_fill(world,player,wash,targets['south'])
    if ROOM=='GYM' and (mirrors or STEP=='mirror'):
        mirror,=mirrors
        verify_gym_mirror(world,player,mirror,targets['west'])
    if STEP in ('light','lightcheck') or (lamps and STEP in FINISH_STEPS):
        verify_lights(world,ignored,lamps,targets['ceiling'])
    if ROOM=='LIVING' and (STEP=='primarything' or seating):
        verify_living_seats(world,player,slab,seating)
    if ROOM=='LIVING' and (STEP=='smallthings' or tabletop):
        table,=[actor for actor in seating if actor.actor_has_tag('GalleryGroup_LivingTable')]
        verify_tabletop_prop(world,player,table,tabletop,'living_tabletop_layout.json')
    if ROOM=='LIVING' and (STEP=='terraceframe' or terrace_frames):
        frame,=terrace_frames
        assert frame.get_actor_scale3d()==V(1,1,1)
        assert str(frame.static_mesh_component.get_collision_profile_name())=='BlockAll'
        for h in (2,25,50,75,100,125,150,175,200,225):
            west,east=[scan(world,(1250,2811.5,h),(side,2811.5,h),[player]) for side in (1120,1380)]
            assert west and east and west[9]==frame and east[9]==frame,(h,west,east)
            assert 229.5<east[5].x-west[5].x<230.5
        for x in range(1150,1351,25):
            header=scan(world,(x,2811.5,222),(x,2811.5,249),[player])
            assert header and header[9]==frame and 229<header[5].z<232,(x,header)
            surfaces=[scan(world,(x,y,9),(x,y,-22),[player,frame]) for y in (2797,2801,2814,2832,2836)]
            assert all(surfaces),(x,surfaces)
            assert max(surface[5].z for surface in surfaces)-min(surface[5].z for surface in surfaces)<8,(x,surfaces)
        RESULT['terrace_clear_frame_cm']=230
    if ROOM=='DINING' and (dining_furniture or STEP in ('primarything','smallthings')):
        verify_dining_furniture(world,player,slab,dining_furniture,tabletop)
    if ROOM=='KITCHEN' and (kitchen_island or STEP=='primarything'):
        verify_kitchen_island(world,player,slab,kitchen_island)
    if ROOM=='KITCHEN' and (tabletop or STEP=='smallthings'):
        trim,=[actor for actor in kitchen_island if part_name(actor)==KITCHEN_ISLAND_TRIM]
        verify_tabletop_prop(world,player,trim,tabletop,'kitchen_tabletop_layout.json')
    if ROOM=='STAFF' and (STEP=='primarything' or staff_seats):
        verify_staff_seats(world,player,slab,staff_seats)
    if ROOM=='STAFF' and (STEP=='cabinetface' or staff_cupboard):
        verify_staff_cupboard(world,player,slab,staff_cupboard)
    if ROOM=='COAT' and (coat_furniture or STEP in ('primarything','smallthings')):
        verify_coat_room(world,player,slab,coat_furniture,coat_basket)
    if ROOM=='LIB' and (library_shelves or STEP in ('primarything','smallthings')):
        verify_library(world,player,slab,library_shelves,library_books)
    if ROOM in DRESS_STORAGE_ROOMS and (dress_storage or STEP in ('primarything','smallthings')):
        verify_guest_dress_storage(world,player,slabs,dress_storage,dress_linen)
    if ROOM in DRESS_RAILS and (STEP=='rail' or clothes_rail):
        verify_dressing_rail(world,player,targets[DRESS_RAILS[ROOM][1]],clothes_rail)
    if ROOM in SOUTH_GLAZING and (STEP=='glazing' or library_windows):
        verify_south_windows(world,player,targets['south'],library_windows,library_jambs)
    if ROOM in WEST_GLAZING and (STEP=='glazing' or west_windows):
        verify_west_windows(world,player,targets['west'],west_windows,west_casings,blind)
    if ROOM in NORTH_GLAZING and (STEP in ('glazing','glazingeast') or north_windows):
        verify_north_windows(world,player,targets['north'],north_windows,north_casings)
    if ROOM=='KITCHEN' and north_windows:
        corner_walls=targets['north']+targets['west']
        for h in range(18,340,25):
            for offset in (-1,0,1):
                first=(1614+offset,2796,h)
                last=(1606+offset,2804,h)
                require(scan(world,first,last,[player]),corner_walls,f'Kitchen north-west corner at height {h}')
    if ROOM=='G_BATH' and (STEP=='glazing' or bath_windows):
        verify_guest_bath_windows(world,player,targets['north'],bath_windows)
    if ROOM in UPPER_PRIVACY_GLAZING and (STEP=='glazing' or upper_bath_windows):
        verify_upper_bath_window(world,player,targets[upper_bath_side],upper_bath_windows)
    if ROOM in SERVICE_EAST_GLAZING and (STEP=='glazing' or service_windows):
        verify_service_east_window(world,player,targets['east'],service_windows)
    if ROOM in BATH_SHOWER_SITES and (STEP=='shower' or bath_shower):
        verify_room_shower(world,player,slabs,targets['east'],bath_shower)
    if ROOM in BATH_SHOWER_SITES and (STEP=='wetwall' or bath_wet_wall_receipt().is_file()):
        verify_bath_wet_wall(world,player,targets,bath_shower,trim)
    if ROOM=='GUEST' and (STEP=='primarything' or guest_beds):
        bed,=guest_beds
        verify_sleeping_bed(world,player,[slab],bed,guest_pillows,GUEST_BED_POSITION)
    if ROOM=='GUEST' and (STEP=='smallthings' or guest_bedside):
        verify_guest_bedside(world,player,[slab],guest_bedside,'guest_bedside_layout.json')
    if ROOM in UPSTAIRS_BEDS and (STEP=='primarything' or upstairs_beds):
        bed,=upstairs_beds
        verify_sleeping_bed(world,player,slabs,bed,upstairs_pillows,upstairs_bed_site)
    if ROOM in UPSTAIRS_BEDS and (STEP=='smallthings' or upstairs_bedside):
        verify_guest_bedside(world,player,slabs,upstairs_bedside,bedside_receipt)
    if ROOM=='A_BED' and (STEP=='blind' or blind):
        shade,=blind
        assert shade.get_actor_scale3d()==V(1,1,1)
        assert any('Fabric' in shade.static_mesh_component.get_material(i).get_name()
                   for i in range(shade.static_mesh_component.get_num_materials()))
        for y in (521,540,570,620,670,700,719):
            mount=scan(world,(12,y,666),(4,y,666),[player,shade,*west_windows,*west_casings])
            require(mount,targets['west'],f'Shade head attached at Y{y}')
        for y in (530,550,620,680,710):
            require(scan(world,(32,y,635),(12,y,635),[player]),[shade],f'Shade cloth at Y{y}')
        RESULT['shade_width_cm']=209
    if ROOM=='GUEST' and (STEP=='pillows' or guest_pillows):
        verify_guest_pillows(world,player,guest_beds,guest_pillows)
    if ROOM in UPSTAIRS_BEDS and (STEP=='pillows' or upstairs_pillows):
        verify_guest_pillows(world,player,upstairs_beds,upstairs_pillows)
    if ROOM in READING_ROOMS and (STEP=='readingseats' or library_seating):
        verify_library_seating(world,player,slabs,library_seating)
    if ROOM=='STAFF' and (STEP=='smallthings' or staff_tabletop):
        verify_staff_tabletop(world,player,staff_seats,staff_tabletop)
    if ROOM=='MEDIA' and (STEP=='primarything' or media_equipment):
        verify_media_equipment(world,player,slab,media_equipment)
    if ROOM=='MEDIA' and (STEP=='monitor' or media_racks):
        rack,=media_racks
        verify_media_rack(world,player,slab,rack)
    if ROOM=='MEDIA' and (STEP=='smallthings' or media_accessories):
        verify_media_accessories(world,player,media_equipment,media_accessories)
    if ROOM=='WINE' and (STEP in ('primarything','smallthings') or wine_furniture):
        verify_wine_furnishings(world,player,slab,wine_furniture,wine_bottles)
    if ROOM=='TOWEL' and (STEP in ('primarything','smallthings') or linen_storage):
        verify_linen_furnishings(world,player,slab,linen_storage,linen_baskets)
    if WASHROOM_FITTINGS and (STEP in ('primarything','smallthings') or washroom):
        verify_staff_washroom(world,player,slabs,targets['east'],washroom)
    if WASHROOM_SMALL and (STEP=='smallthings' or washroom_small):
        verify_staff_washroom_accessories(world,player,targets,washroom_small)
    if ROOM in VANITY_ROOMS and (STEP in ('vanity','vanitytop') or bath_vanities):
        verify_bath_vanity(world,player,targets['east'],washroom,bath_vanities)
    if ROOM in SERVICE_SHELVES and (STEP=='primarything' or service_shelves):
        verify_service_shelves(world,player,slabs,service_shelves)
    if ROOM=='MUD' and (STEP=='primarything' or mud_bench):
        verify_mudroom_bench(world,player,slabs,mud_bench)
    for task,(key,yaw,sites,_) in SERVICE_SCAN_PROPS.get(ROOM,{}).items():
        if STEP==task or service_props[key]:
            verify_service_prop(world,player,slabs,service_props[key],service_shelves,key,yaw,sites)
    if ROOM=='WC_G' and (STEP=='glazing' or powder_windows):
        verify_powder_room_window(world,player,targets['west'],powder_windows)
    if ROOM=='WELL_STORE' and (STEP=='primarything' or spa_storage):
        verify_spa_shelves(world,player,slab,spa_storage)
        if spa_store_linen or STEP=='smallthings':verify_spa_store_linen(world,player,spa_storage,spa_store_linen)
    assert not RESULT['gaps'],RESULT['gaps'][:10]


def verify_plant_air_handler(world,player,slab,actors):
    assert len(actors)==3
    cabinet,=[actor for actor in actors if part_name(actor)=='SM_Mansion_BasementAirHandler']
    z=DESCRIPTION['floor']
    x,y=PLANT_AIR_SITE
    center,extent=cabinet.get_actor_bounds(False)
    assert abs(center.z-extent.z-z)<.1 and abs(2*extent.z-150)<.2
    assert center.x-extent.x>3125 and center.x+extent.x<3220
    for actor in actors:
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
    for offset in (-28,28):
        require(scan(world,(x+offset,y,z+3),(x+offset,y,z-2),[player,*actors]),[slab],
                'Air handler base meets the slab')
        require(scan(world,(x+offset,y,z-.2),(x+offset,y,z+5),[player,slab]),[cabinet],
                'Air handler base has collision at the mounting foot')
    ducts=sorted((actor for actor in actors if actor!=cabinet),key=lambda actor:actor.get_actor_bounds(False)[0].z)
    last=center.z+extent.z
    for duct in ducts:
        assert duct.static_mesh_component.static_mesh.get_path_name().startswith(PLANT_DUCT_ROOT)
        point,half=duct.get_actor_bounds(False)
        assert abs(last-(point.z-half.z))<.13
        assert abs(point.x-x)<.1 and abs(point.y-y)<.1
        hit=scan(world,(x+68,y,point.z),(x,y,point.z),[player])
        require(hit,[duct],'The duct has collision on the aisle side')
        last=point.z+half.z
    assert abs(last-DESCRIPTION['ceiling'])<.2
    RESULT['plant_air_handler_parts']=len(actors)


def verify_roof_air_handler(world,player,slab,actors):
    pad,=[actor for actor in actors if part_name(actor)=='SM_Mansion_RoofAirHandlerPad']
    cabinet,=[actor for actor in actors if part_name(actor)=='SM_Mansion_BasementAirHandler']
    duct,=[actor for actor in actors if actor not in (pad,cabinet)]
    assert duct.static_mesh_component.static_mesh.get_path_name().startswith(PLANT_DUCT_ROOT)
    x,y=ROOF_AIR_SITE
    z=DESCRIPTION['floor']
    for actor in actors:
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
    point,extent=duct.get_actor_bounds(False)
    assert abs(point.z+extent.z-DESCRIPTION['ceiling'])<.18
    for offset in (-28,28):
        u=x+offset
        require(scan(world,(u,y,z+3),(u,y,z-3),[player,*actors]),[slab],'Plant plinth rests on roof slab')
        require(scan(world,(u,y,z+15),(u,y,z+7),[player,cabinet,duct]),[pad],'The plinth supports each cabinet foot')
        require(scan(world,(u,y,z+8.5),(u,y,z+16),[player,pad,slab,duct]),[cabinet],'Air handler foot makes contact')
    for sign in (-1,1):
        hit=scan(world,(x+65*sign,y,z+218),(x,y,z+218),[player])
        require(hit,[duct],'Air duct has real walls at the service height')
    RESULT['roof_air_handler_parts']=len(actors)


def verify_plant_extinguisher(world,player,slab,actor):
    assert part_name(actor)=='korean_fire_extinguisher_01_1k'
    assert actor.get_actor_scale3d()==V(1,1,1)
    assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
    center,extent=actor.get_actor_bounds(False)
    z=DESCRIPTION['floor']
    assert abs(center.z-extent.z-z)<.12 and abs(extent.z*2-65.925)<.15
    assert center.x-extent.x>3440 and center.y+extent.y<1380
    p=actor.get_actor_location()
    for x in (p.x-4,p.x+4):
        require(scan(world,(x,p.y,z+.6),(x,p.y,z-3),[player,actor]),[slab],'Extinguisher stand floor contact')
        top=scan(world,(x,p.y,z+9),(x,p.y,z),[player,slab])
        require(top,[actor],'Extinguisher stand collision')
        if top:assert abs(top[5].z-z-5.22)<.2
    RESULT['plant_extinguisher']=True


def verify_monitoring_rack(world,player,slab,rack):
    z=DESCRIPTION['floor']
    x,y=MONITORING_RACK_SITE
    center,half=rack.get_actor_bounds(False)
    assert rack.get_actor_scale3d()==V(1,1,1) and abs(center.z-half.z-z)<.1
    assert abs(half.z*2-154.5)<.15
    assert center.x-half.x>3512 and center.x+half.x<3592
    assert center.y+half.y<2006
    assert str(rack.static_mesh_component.get_collision_profile_name())=='BlockAll'
    for dx in (-28,28):
        for dy in (-25,25):
            a,b=(x+dx,y+dy,z+5),(x+dx,y+dy,z-3)
            hit=scan(world,a,b,[player,rack])
            require(hit,[slab],'Monitoring rack foot rests on slab')
            if hit:assert abs(hit[5].z-z)<.15
            a=(x+dx,y+dy,z+4.8)
            require(scan(world,a,b,[player,slab]),[rack],'Rack foot blocks a probe')
    for base_height in (30,65,108,137):
        hit=scan(world,(x-75,y,z+base_height),(x,y,z+base_height),[player])
        require(hit,[rack],'Fitted equipment face blocks a probe')
    RESULT['monitoring_rack_supports']=4


def verify_media_rack(world,player,slab,rack):
    x,y=MEDIA_RACK_SITE
    z=DESCRIPTION['floor']
    p,h=rack.get_actor_bounds(False)
    assert part_name(rack)=='SM_Mansion_MonitoringRack' and rack.get_actor_scale3d()==V(1,1,1)
    assert abs(p.z-h.z-z)<.1 and abs(h.z*2-154.5)<.15
    assert p.x-h.x>1970 and p.x+h.x<2085 and p.y+h.y+42<550
    assert str(rack.static_mesh_component.get_collision_profile_name())=='BlockAll'
    for dx in (-25,25):
        for dy in (-28,28):
            a,b=(x+dx,y+dy,z+4.8),(x+dx,y+dy,z-3)
            hit=scan(world,a,b,[player,rack])
            require(hit,[slab],'Media equipment rack foot rests on slab')
            if hit:assert abs(hit[5].z-z)<.15
            require(scan(world,a,b,[player,slab]),[rack],'Media rack foot blocks a probe')
    for height in (30,65,108,137):
        require(scan(world,(x,y+75,z+height),(x,y,z+height),[player]),[rack],
                'Equipment controls face the media aisle')
    RESULT['media_rack_supports']=4


def verify_monitoring_workstation(world,player,slab,actors):
    assert len(actors)==2
    desk,=[actor for actor in actors if part_name(actor)=='wooden_table_02_2k']
    chair,=[actor for actor in actors if part_name(actor)=='dining_chair_02_1k']
    desk_center,desk_half=desk.get_actor_bounds(False)
    seat,seat_half=chair.get_actor_bounds(False)
    assert desk_center.x+desk_half.x+8<seat.x-seat_half.x
    assert abs(desk_center.y-seat.y)<.2
    yaw=chair.get_actor_rotation().yaw
    assert abs(yaw-90)<.01,yaw
    z=DESCRIPTION['floor']
    for actor in actors:
        p,h=actor.get_actor_bounds(False)
        assert p.x-h.x>3120 and p.x+h.x<3293 and p.y-h.y>1865 and p.y+h.y<2008
        assert abs(p.z-h.z-z)<.16
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
        assert all(actor.static_mesh_component.get_material(i).get_path_name().startswith('/Game/Assets/PolyHaven/')
                   for i in range(actor.static_mesh_component.get_num_materials()))
        for dx in (-.8,.8):
            for dy in (-.8,.8):
                x,y=p.x+dx*h.x,p.y+dy*h.y
                hit=scan(world,(x,y,z+3),(x,y,z-5),[player,*actors])
                require(hit,[slab],'Monitoring furniture has floor under the whole footprint')
                if hit:assert abs(hit[5].z-z)<.2
    RESULT['monitoring_workstation_pieces']=len(actors)


def verify_monitoring_display(world,player,desk,screen):
    point,half=screen.get_actor_bounds(False)
    floor=point.z-half.z
    x,y=MONITORING_DISPLAY_SITE
    assert screen.get_actor_scale3d()==V(1,1,1)
    assert str(screen.static_mesh_component.get_collision_profile_name())=='BlockAll'
    assert 54.2<half.y*2<54.7 and 46.1<half.z*2<46.5
    for xx in (x-7,x+7):
        for yy in (y-9,y+9):
            hit=scan(world,(xx,yy,floor+3),(xx,yy,floor-2),[player,screen])
            require(hit,[desk],'Monitor stand contacts the desk')
            if hit:assert abs(hit[5].z-floor)<.26
            require(scan(world,(xx,yy,floor+5),(xx,yy,floor-1),[player,desk]),[screen],'Monitor stand has collision')
    view=scan(world,(x+60,y,floor+30),(x,y,floor+30),[player])
    require(view,[screen],'The display faces the chair')
    RESULT['monitor_stand_contacts']=4


def verify_workshop_bench(world,player,slab,actors):
    assert {part_name(actor) for actor in actors}==set(WORKSHOP_BENCH_PARTS)
    body,=[actor for actor in actors if part_name(actor)==WORKSHOP_BENCH_ID]
    origin=body.get_actor_location()
    z=DESCRIPTION['floor']
    point,half=body.get_actor_bounds(False)
    assert abs(half.y*2-200)<.3 and abs(point.z-half.z-z)<.16
    assert 2405<point.x-half.x and point.x+half.x<2520 and 2455<point.y-half.y and point.y+half.y<2665
    for actor in actors:
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert (actor.get_actor_location()-origin).length()<.1
        assert abs(actor.get_actor_rotation().yaw+90)<.01
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
    for dx in (-34.65,34.65):
        for dy in (-72.45,72.45):
            x,y=origin.x+dx,origin.y+dy
            a,b=(x,y,z+8),(x,y,z-3)
            hit=scan(world,a,b,[player,*actors])
            require(hit,[slab],'Measured workshop bench foot meets the slab')
            if hit:assert abs(hit[5].z-z)<.2
            require(scan(world,(x-6,y,z+1.5),(x+6,y,z+1.5),[player,slab]),[body],
                    'Measured workbench leg has collision')
    for actor in actors:
        if 'drawer_' not in part_name(actor):continue
        q,h=actor.get_actor_bounds(False)
        require(scan(world,(q.x+h.x+14,q.y,q.z),(q.x,q.y,q.z),[player]),[actor],
                'Workshop drawer opens toward the aisle')
    RESULT['workshop_bench_pieces']=len(actors)


def verify_workshop_tool_chest(world,player,bench,chest):
    center,half=chest.get_actor_bounds(False)
    x,y=WORKSHOP_CHEST_SITE
    base=center.z-half.z
    assert chest.get_actor_scale3d()==V(1,1,1)
    assert abs(half.y*2-68.539)<.2 and abs(half.z*2-65.184)<.3
    assert abs(chest.get_actor_rotation().yaw+90)<.01
    assert str(chest.static_mesh_component.get_collision_profile_name())=='BlockAll'
    for dx in (-10,10):
        for dy in (-22,22):
            hit=scan(world,(x+dx,y+dy,base+3),(x+dx,y+dy,base-3),[player,chest])
            require(hit,[bench],'Tool chest is supported by the worktop')
            if hit:assert abs(hit[5].z-base)<.35
    require(scan(world,(x+55,y,base+22),(x,y,base+22),[player]),[chest],
            'Tool chest front has collision')
    RESULT['workshop_chest_contacts']=4


def verify_store_shelves(world,player,slab,shelves,crates):
    assert len(shelves)==len(STORE_SHELF_SITES)
    if STEP=='smallthings':assert len(crates)==len(shelves)
    floor=DESCRIPTION['floor']
    for x,y in STORE_SHELF_SITES:
        shelf,=[actor for actor in shelves if abs(actor.get_actor_bounds(False)[0].x-x)<.4]
        p,h=shelf.get_actor_bounds(False)
        assert part_name(shelf)==STORE_SHELF_ID and shelf.get_actor_scale3d()==V(1,1,1)
        assert str(shelf.static_mesh_component.get_collision_profile_name())=='BlockAll'
        assert abs(p.z-h.z-floor)<.2 and abs(p.y-y)<.3
        assert 2368<p.y-h.y and p.y+h.y<2420 and p.x+h.x<3466
        assert abs(h.z*2-214.05)<.3
        for dx in (-53.3,53.3):
            for dy in (-23.6,23.6):
                xx,yy=x+dx,y+dy
                hit=scan(world,(xx,yy,floor+3),(xx,yy,floor-3),[player,*shelves,*crates])
                require(hit,[slab],'Store shelf is supported by the room slab')
                if hit:assert abs(hit[5].z-floor)<.15
                require(scan(world,(xx+6,yy,floor+1.4),(xx-6,yy,floor+1.4),[player,slab]),[shelf],
                        'Store shelf feet have collision')
        for crate in crates:
            q,e=crate.get_actor_bounds(False)
            if abs(q.x-x)>.4:continue
            base=q.z-e.z
            assert crate.get_actor_scale3d()==V(1,1,1)
            assert str(crate.static_mesh_component.get_collision_profile_name())=='BlockAll'
            assert abs(base-floor-STORE_CRATE_HEIGHT)<.22 and abs(q.y-y)<.3
            for dx in (-8,8):
                for dy in (-12,12):
                    hit=scan(world,(x+dx,y+dy,base+3),(x+dx,y+dy,base-4),[player,*crates])
                    require(hit,[shelf],'Crate base meets the lower shelf')
                    if hit:assert abs(hit[5].z-base)<.28
    RESULT['store_shelf_rows']=len(shelves)
    RESULT['store_supply_crates']=len(crates)


def turn_offset(dx,dy,yaw):
    angle=math.radians(yaw)
    cosine,sine=math.cos(angle),math.sin(angle)
    return dx*cosine-dy*sine,dx*sine+dy*cosine


def verify_service_shelves(world,player,slabs,shelves):
    yaw,sites=SERVICE_SHELVES[ROOM]
    records=json.loads((ROOT/f'AI/{ROOM.lower()}_shelves_layout.json').read_text(encoding='utf-8'))
    assert len(shelves)==len(records)==len(sites)
    z=DESCRIPTION['floor']
    for record,(x,y) in zip(records,sites):
        shelf,=[actor for actor in shelves if actor.actor_has_tag('GalleryGroup_'+record['group'])]
        verify_native_group([shelf],record)
        center,extent=shelf.get_actor_bounds(False)
        assert abs(center.x-x)<.3 and abs(center.y-y)<.3 and abs(center.z-extent.z-z)<.2
        for dx in (-53.3,53.3):
            for dy in (-23.6,23.6):
                ox,oy=turn_offset(dx,dy,yaw)
                a,b=x+ox,y+oy
                support=scan(world,(a,b,z+3),(a,b,z-3),[player,*shelves])
                require(support,slabs,'Service shelf support')
                if support:assert abs(support[5].z-z)<.2
                u,v=turn_offset(6,0,yaw)
                require(scan(world,(a+u,b+v,z+1.4),(a-u,b-v,z+1.4),[player,*slabs]),[shelf],
                        'Service shelf leg contact')
    RESULT['service_shelves']=len(shelves)


def verify_mudroom_bench(world,player,slabs,actors):
    seat,=[actor for actor in actors if part_name(actor)=='SM_ChangingBenchSeat']
    supports=[actor for actor in actors if part_name(actor)=='SM_ChangingBenchSupport']
    assert len(actors)==3 and len(supports)==2
    x,y=MUDROOM_BENCH_SITE
    z=DESCRIPTION['floor']
    for actor in actors:
        assert actor.get_actor_scale3d()==V(1,1,1) and str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
        assert abs(actor.get_actor_rotation().yaw-90)<.1
    for station in (y-72,y+72):
        leg,=[actor for actor in supports if abs(actor.get_actor_bounds(False)[0].y-station)<.2]
        center,extent=leg.get_actor_bounds(False)
        assert abs(center.z-extent.z-z)<.12 and abs(center.z+extent.z-z-45)<.12
        # The bow-shaped legs narrow to a centered foot, well inside the seat supports.
        probes=[scan(world,(x+offset,station-12,z+height),(x+offset,station+12,z+height),[player])
                for offset in (-4,0,4) for height in (1.,4.)]
        foot=next((hit[5] for hit in probes if hit and hit[9]==leg),None)
        assert foot is not None,('Bench foot at the support center',x,station)
        floor=scan(world,(foot.x,foot.y,z+4),(foot.x,foot.y,z-3),[player,*actors])
        require(floor,slabs,'Bench foot rests on the slab')
        if floor:assert abs(floor[5].z-z)<.25
        for offset in (-22,22):
            xx=x+offset
            seat_contact=scan(world,(xx,station,z+49),(xx,station,z+42),[player,seat])
            require(seat_contact,[leg],'Bench top rests on its support')
            if seat_contact:assert abs(seat_contact[5].z-z-45)<.2
    RESULT['mudroom_bench_parts']=len(actors)


def verify_service_prop(world,player,slabs,actors,shelves,key,yaw,sites):
    records=json.loads((ROOT/f'AI/{ROOM.lower()}_{key}_layout.json').read_text(encoding='utf-8'))
    source=f'https://polyhaven.com/a/{key}'
    manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
    sources={entry['path']:(entry['source'],entry['license']) for entry in manifest}
    assert len(records)==len(actors)==len(sites)
    contacts=[]
    terrain=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Landscape)
    for record,(x,y) in zip(records,sites):
        actor,=[item for item in actors if item.actor_has_tag('GalleryGroup_'+record['group'])]
        verify_native_group([actor],record)
        center,extent=actor.get_actor_bounds(False)
        assert abs(center.x-x)<.3 and abs(center.y-y)<.3
        path=actor.static_mesh_component.static_mesh.get_path_name()
        assert record['source']==[source] and sources[path]==(source,'CC0-1.0'),(path,sources.get(path))
        base=center.z-extent.z
        if key in SERVICE_SHELF_ITEM_HEIGHT:
            assert abs(base-DESCRIPTION['floor']-SERVICE_SHELF_ITEM_HEIGHT[key])<1.1
            allowed=[item for item in shelves if item.actor_has_tag('GalleryGroup_'+record['support'])]
        else:
            assert abs(base-DESCRIPTION['floor'])<.2
            allowed=slabs
        if key=='plastic_crate_01':
            for dx in (-8,8):
                for dy in (-12,12):
                    u,v=turn_offset(dx,dy,yaw)
                    support=scan(world,(x+u,y+v,base+3),(x+u,y+v,base-4),[player,*actors])
                    require(support,allowed,'Supply crate supported by the lower shelf')
                    if support:assert abs(support[5].z-base)<.28
            continue
        origin=actor.get_actor_location()
        for dx,dy in SERVICE_FOOT_SITES[key]:
            ox,oy=turn_offset(dx,dy,yaw)
            candidates=[]
            spread=(-5,-2,0,2,5) if key in ('covered_car','tool_cart') else (-2,0,2)
            for u in spread:
                for v in spread:
                    a,b=origin.x+ox+u,origin.y+oy+v
                    # Check the object independently of the slab and landscape underneath.
                    hit=scan(world,(a,b,base-3),(a,b,base+2.5),[player,*allowed,*terrain])
                    if hit and hit[9]==actor:candidates.append(hit)
            assert candidates,(key,'Could not find contact geometry',dx,dy)
            contact=min(candidates,key=lambda hit:hit[5].z)[5]
            offset=contact.z-base
            assert -2.0<=offset<=1.0,(key,'Fit at support',contact)
            contacts.append(round(offset,3))
            floor=scan(world,(contact.x,contact.y,base+4),(contact.x,contact.y,base-4),[player,*actors])
            require(floor,allowed,f'{key} support under each contact')
            if floor:assert abs(floor[5].z-base)<.29
    RESULT[key+'_verified']=len(actors)
    if contacts:RESULT[key+'_contact_offsets_cm']=contacts


def verify_back_hall_alarm(world,player,walls,parts):
    assert len(parts)==2 and {part_name(actor) for actor in parts}=={'fire_alarm','fire_alarm_lever'}
    body,=[actor for actor in parts if part_name(actor)=='fire_alarm']
    point,half=body.get_actor_bounds(False)
    assert abs(point.y+half.y-2340)<.1
    assert 2.5<2*half.y<2.8 and 14.2<2*half.z<14.5
    for actor in parts:
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
    for x in (point.x-2.5,point.x+2.5):
        a,b=(x,2330,point.z+4),(x,2344,point.z+4)
        hit=scan(world,a,b,[player,*parts])
        require(hit,walls,'Alarm back contacts workshop wall')
        if hit:assert abs(hit[5].y-(point.y+half.y))<.2
        require(scan(world,a,b,[player,*walls]),[body],'Alarm body blocks a probe from the aisle')
    RESULT['back_hall_alarm_parts']=len(parts)


def verify_floor_alarm(world,player,walls,actors):
    code,x,wall_y,wall=FLOOR_ALARM_SITES[ROOM]
    toward=1 if wall=='north' else -1
    record=json.loads((ROOT/f'AI/{ROOM.lower()}_floor_alarm.json').read_text(encoding='utf-8'))
    verify_native_group(actors,record)
    body,=[actor for actor in actors if part_name(actor)=='fire_alarm']
    assert body.actor_has_tag(f'MansionMissionAlarm.{code}')
    point,half=body.get_actor_bounds(False)
    back=point.y+toward*half.y
    assert abs(point.x-x)<.2 and abs(back-wall_y)<.2
    assert abs(point.z-half.z-DESCRIPTION['floor']-117)<.2
    for dx in (-2.5,2.5):
        a=(x+dx,wall_y-10*toward,point.z+4)
        b=(x+dx,wall_y+4*toward,point.z+4)
        hit=scan(world,a,b,[player,*actors])
        require(hit,walls,'Alarm mounting back meets its wall')
        if hit:assert abs(hit[5].y-back)<.2,(code,hit[5].y,back)
        require(scan(world,a,b,[player,*walls]),[body],'Alarm body faces the hallway')
    RESULT['fitted_alarm']=code


def verify_wall_switch(world,player,walls,switches):
    switch,=switches
    asset,x,wall_y,_=HALL_SWITCH_SITES[ROOM]
    p,h=switch.get_actor_bounds(False)
    assert part_name(switch)==asset and switch.get_actor_scale3d()==V(1,1,1)
    assert str(switch.static_mesh_component.get_collision_profile_name())=='BlockAll'
    assert abs(p.x-x)<.2 and abs(p.y+h.y-wall_y-.04)<.15
    assert abs(p.z-h.z-DESCRIPTION['floor']-117)<.2
    assert 4<2*h.y<6
    for dx in (-1.3,1.3):
        a,b=(x+dx,wall_y-11,p.z),(x+dx,wall_y+4,p.z)
        hit=scan(world,a,b,[player,switch])
        require(hit,walls,'Switch rear meets the hallway wall')
        if hit:assert abs(hit[5].y-(p.y+h.y))<.2
        require(scan(world,a,b,[player,*walls]),[switch],'Switch housing blocks a probe')
    RESULT['hall_switch']=asset


def verify_basement_wall_finish(south_walls,zone=None):
    wall,=south_walls
    component=wall.static_mesh_component
    slots=component.static_mesh.get_editor_property('static_materials')
    named={str(slot.material_slot_name):component.get_material(i) for i,slot in enumerate(slots)}
    room_zone=zone or ROOM
    finish=named['PlanWall_'+room_zone]
    assert finish.get_name()==f'MI_{ROOMS[ROOM][0]}RetainingWall'
    assert finish.get_editor_property('parent').get_name()=='M_Surface_Master'
    assert finish.get_path_name().startswith('/Game/Assets/PolyHaven/') and named['Concrete']!=finish
    receipt=json.loads((ROOT/'SourceArt/MansionAnterooms/basement_wall_zones.json').read_text(encoding='utf-8'))
    assert receipt['areas_m2'][room_zone]>0
    RESULT['retaining_wall_finish_m2']=receipt['areas_m2'][room_zone]


def check_pool_basin(world,player,slab,parts,fixtures):
    basin,=parts
    assert basin==mesh_actor(world,POOL_SHELL_NAME)
    assert basin.static_mesh_component.get_material(0).get_name()=='MI_IndoorPoolBasinTile'
    left,near,right,far=POOL_CLEAR
    floor=DESCRIPTION['floor']
    for x in range(left+10,right-3,25):
        for y in range(near+10,far-3,25):
            desired=pool_surface(x,y,floor)
            site=scan(world,(x,y,floor+6),(x,y,floor-POOL_DEPTH-12),[player])
            require(site,[basin],f'Pool lining at X{x} Y{y}')
            if site and site[9]==basin:
                assert abs(site[5].z-desired)<.3,(x,y,site[5].z,desired)
    for extent,positions,along_x,inward in ((left,range(near+15,far-9,25),True,1),
        (right,range(near+15,far-9,25),True,-1),(near,range(left+15,right-9,25),False,1),
        (far,range(left+15,right-9,25),False,-1)):
        for position in positions:
            def point(offset,height):
                value=extent+offset*inward
                return (value,position,height) if along_x else (position,value,height)

            require(scan(world,point(-4,floor+3),point(-4,floor-6),[player]),[slab],'Pool deck rim')
            require(scan(world,point(4,floor-10),point(-8,floor-10),[player]),[slab,basin],'Pool rim backing')
            enters_stair=not along_x and extent==near and POOL_STEP_X[0]<position<POOL_STEP_X[1]
            start=2.5*POOL_STEP_RUN if enters_stair else 4
            require(scan(world,point(start,floor-45),point(-8,floor-45),[player,*fixtures]),[basin],
                    f'Pool continuous side at {extent}, {position}')
    RESULT['pool_basin']={'width_cm':right-left,'length_cm':far-near,'depth_cm':POOL_DEPTH}


def verify_pool_basin_lights(world,player,pool_parts,fixtures):
    sources=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.SpotLight)
             if actor.actor_has_tag(POOL_LAMP_TAG)]
    assert len(sources)==len(fixtures)==len(POOL_LAMP_SITES) and len(pool_parts)==1
    z=DESCRIPTION['floor']-POOL_LAMP_LEVEL
    for index,(x,y) in enumerate(POOL_LAMP_SITES,1):
        tag=f'{POOL_LAMP_TAG}_{index}'
        fixture,=[actor for actor in fixtures if actor.actor_has_tag(tag)]
        component=fixture.static_mesh_component
        assert fixture.get_actor_scale3d()==V(1,1,1) and part_name(fixture)==POOL_LAMP_NAME
        assert str(component.get_collision_profile_name())=='BlockAll'
        center,half=fixture.get_actor_bounds(False)
        assert abs(half.y*2-16)<.1 and abs(half.z*2-16)<.1
        assert center.x+half.x>669.75 and center.x-half.x>667.9
        a,b=(x-12,y,z),(x+8,y,z)
        require(scan(world,a,b,[player]),[fixture],'Underwater fixture collision')
        require(scan(world,a,b,[player,*fixtures]),pool_parts,'Underwater fixture wall contact')
        light,=[actor for actor in sources if actor.actor_has_tag(tag)]
        assert (light.get_actor_location()-V(x-4,y,z)).length()<.05
        assert abs(light.get_actor_rotation().pitch+23)<.1
        source=light.get_component_by_class(unreal.SpotLightComponent)
        assert source.get_editor_property('intensity')==1240. and source.get_editor_property('cast_shadows')
        assert source.get_editor_property('use_temperature') and source.get_editor_property('temperature')==5500.
    RESULT['pool_basin_lights']=len(fixtures)


def verify_pool_water(actors,pool_parts):
    actor,=actors
    assert len(pool_parts)==1 and actor.get_actor_scale3d()==V(1,1,1)
    center,half=actor.get_actor_bounds(False)
    left,near,right,far=POOL_CLEAR
    assert 0<left-(center.x-half.x)<1 and 0<center.x+half.x-right<1
    assert 0<near-(center.y-half.y)<1 and 0<center.y+half.y-far<1
    assert abs(center.z+half.z-(DESCRIPTION['floor']-POOL_WATER_DROP))<.08
    component=actor.static_mesh_component
    assert str(component.get_collision_profile_name())=='NoCollision'
    assert not component.get_editor_property('cast_shadow')
    material=component.get_material(0)
    assert material.get_name()=='MI_IndoorPoolWater'
    assert material.get_editor_property('parent').get_name()=='M_IndoorPoolWater'
    RESULT['pool_waterline_cm']=round(center.z+half.z,2)


def verify_pool_loungers(world,player,slab,seats):
    assert len(seats)==len(POOL_SEATING)
    z=DESCRIPTION['floor']
    for x,y in POOL_SEATING:
        actor,=[chair for chair in seats if (chair.get_actor_location()-V(x,y,z)).length()<.05]
        assert actor.get_actor_scale3d()==V(1,1,1) and abs(actor.get_actor_rotation().yaw-90)<.05
        center,half=actor.get_actor_bounds(False)
        assert abs(center.z-half.z-z)<.08 and center.x-half.x>850 and center.x+half.x<1060
        assert center.y+half.y<2330 and 185<half.x*2<190
        component=actor.static_mesh_component
        assert str(component.get_collision_profile_name())=='BlockAll'
        assert component.static_mesh.get_name()=='SM_Mansion_IndoorPoolLounger'
        for index in range(component.get_num_materials()):
            material=component.get_material(index)
            assert material.get_path_name().startswith('/Game/Assets/PolyHaven/')
        for dx in (-73,73):
            for dy in (-33,33):
                start,end=(x+dx,y+dy,z+3),(x+dx,y+dy,z-3)
                require(scan(world,start,end,[player,*seats]),[slab],'Pool lounger floor support')
        require(scan(world,(x,y,z+95),(x,y,z+10),[player]),[actor],'Pool lounger blocking seat')
    RESULT['pool_loungers']=len(seats)


def verify_pool_towels(world,player,slab,actors):
    assert len(actors)==3
    table,basket,towels=([actor for actor in actors if actor.actor_has_tag('GalleryGroup_'+label)][0]
                         for label in ('PoolTowelTable','PoolLinenBasket','PoolFreshTowels'))
    center,half=table.get_actor_bounds(False)
    floor=DESCRIPTION['floor']
    top=center.z+half.z
    assert abs(center.z-half.z-floor)<.1 and center.x-half.x>875 and center.y-half.y>2490
    for actor in actors:
        component=actor.static_mesh_component
        assert str(component.get_collision_profile_name())=='BlockAll' and actor.get_actor_scale3d()==V(1,1,1)
        assert all('/Game/Assets/PolyHaven/' in component.get_material(index).get_path_name()
                   for index in range(component.get_num_materials()))
    require(scan(world,(center.x,center.y,floor+3),(center.x,center.y,floor-3),[player,*actors]),[slab],
            'Pool linen table floor contact')
    for actor in (basket,towels):
        point,extent=actor.get_actor_bounds(False)
        assert abs(point.z-extent.z-top)<.25
        assert abs(point.x-center.x)+extent.x<half.x-3 and abs(point.y-center.y)+extent.y<half.y-3
        require(scan(world,(point.x,point.y,top+4),(point.x,point.y,top-4),[player,basket,towels]),[table],
                'Pool linen accessory tabletop contact')
    RESULT['pool_towel_station']=len(actors)


def verify_changing_room_furniture(world,player,slab,actors):
    assert len(actors)==6
    seat,=[actor for actor in actors if actor.actor_has_tag('MansionChangingBenchSeat')]
    legs=[actor for actor in actors if actor.actor_has_tag('MansionChangingBenchSupport')]
    assert len(legs)==2
    cabinet=[actor for actor in actors if actor.actor_has_tag('GalleryGroup_ChangingTowelCupboard')]
    assert len(cabinet)==3
    floor=DESCRIPTION['floor']
    for actor in actors:
        component=actor.static_mesh_component
        assert str(component.get_collision_profile_name())=='BlockAll' and actor.get_actor_scale3d()==V(1,1,1)
        assert component.static_mesh.get_path_name().startswith('/Game/Assets/PolyHaven/')
        assert all(component.get_material(index).get_path_name().startswith('/Game/Assets/PolyHaven/')
                   for index in range(component.get_num_materials()))
    center,half=seat.get_actor_bounds(False)
    assert abs((center.z-half.z)-(floor+45))<.12 and center.y-half.y>2489
    for leg in legs:
        site,extent=leg.get_actor_bounds(False)
        assert abs(site.z-extent.z-floor)<.12 and abs(site.z+extent.z-(center.z-half.z))<.12
        # The metal foot lies under the center of the native bow-shaped leg.
        probes=[scan(world,(site.x-12,site.y+offset,floor+height),
                     (site.x+12,site.y+offset,floor+height),[player])
                for offset in (-4,0,4) for height in (1.,4.)]
        assert any(hit and hit[9]==leg for hit in probes),site
        require(scan(world,(site.x,site.y,floor+3),(site.x,site.y,floor-4),[player,*actors]),[slab],
                'Changing bench floor support')
    body,=[actor for actor in cabinet if part_name(actor)=='modern_wooden_cabinet_body']
    c,e=body.get_actor_bounds(False)
    assert abs(c.z-e.z-floor)<.12 and c.y-e.y>2700 and c.x+e.x<1450
    for door in cabinet:
        if door==body:continue
        middle,_=door.get_actor_bounds(False)
        require(scan(world,(middle.x,c.y-e.y-32,floor+42),(middle.x,c.y,floor+42),[player]),
                [door],'Cupboard doors face the aisle')
    require(scan(world,(c.x,c.y,floor+3),(c.x,c.y,floor-4),[player,*actors]),[slab],'Towel cupboard floor support')
    RESULT['changing_room_furniture']=len(actors)


def verify_changing_room_linen(world,player,furniture,linen):
    assert len(linen)==2
    cabinet,=[actor for actor in furniture if part_name(actor)=='modern_wooden_cabinet_body']
    c,h=cabinet.get_actor_bounds(False)
    limits=[]
    paths={'ChangingLinenBasket':'/Game/Assets/PolyHaven/',
           'ChangingFreshTowels':'/Game/EchoProtocol/Mansion/Anterooms/Pool/SM_Mansion_IndoorPoolTowels'}
    for name,path in paths.items():
        actor,=[a for a in linen if a.actor_has_tag('GalleryGroup_'+name)]
        component=actor.static_mesh_component
        assert component.static_mesh.get_path_name().startswith(path)
        assert str(component.get_collision_profile_name())=='BlockAll' and actor.get_actor_scale3d()==V(1,1,1)
        p,e=actor.get_actor_bounds(False)
        bottom=p.z-e.z
        assert abs(bottom-(c.z+h.z))<.18,(name,bottom,c.z+h.z)
        assert c.x-h.x<p.x-e.x and p.x+e.x<c.x+h.x
        assert c.y-h.y<p.y-e.y and p.y+e.y<c.y+h.y
        for x in (p.x-e.x*.65,p.x+e.x*.65):
            for y in (p.y-e.y*.65,p.y+e.y*.65):
                require(scan(world,(x,y,bottom+2),(x,y,bottom-3),[player,*linen]),
                        [cabinet],f'{name} rests on the cupboard')
        limits.append((p.x-e.x,p.x+e.x))
    assert limits[0][0]-limits[1][1]>4,limits
    RESULT['changing_room_linen']=len(linen)


def verify_changing_shower(world,player,slab,actors):
    assert len(actors)==len(CHANGING_SHOWER_PARTS)
    floor=DESCRIPTION['floor']
    for suffix,x,y,_ in CHANGING_SHOWER_PARTS:
        name='SM_Mansion_Changing'+suffix
        actor,=[a for a in actors if part_name(a)==name]
        mesh=actor.static_mesh_component
        assert str(mesh.get_collision_profile_name())=='BlockAll' and actor.get_actor_scale3d()==V(1,1,1)
        assert mesh.static_mesh.get_num_triangles(0)>12
        p,e=actor.get_actor_bounds(False)
        if suffix=='Shower':
            assert abs(p.y-y)<14,(suffix,p)
            assert abs(p.x+e.x-x)<.6 and p.z+e.z-floor>=215
            for height in (112,186):
                point=floor+height
                require(scan(world,(x-12,y,point),(x+3,y,point),[player]),[actor],'Shower fixing')
                hit=scan(world,(x-2,y,point),(x+3,y,point),[player,*actors])
                assert hit and abs(hit[5].x-x)<.15,'Shower fixing has no backing'
        elif suffix=='ShowerScreen':
            assert 14<DESCRIPTION['ceiling']-(p.z+e.z) and p.z+e.z-floor>212
            assert abs(p.z-e.z-floor)<.4
            for x2 in (x-103,x-55,x-8):
                require(scan(world,(x2,y-7,floor+100),(x2,y+7,floor+100),[player]),[actor],
                        'Shower screen blocks the wet edge')
                require(scan(world,(x2,y,floor+3),(x2,y,floor-3),[player,*actors]),[slab],
                        'Shower screen floor support')
            for height in (35,90,170):
                hit=scan(world,(x-2,y,floor+height),(x+4,y,floor+height),[player,*actors])
                assert hit and abs(hit[5].x-x)<.15,'Shower channel has no backing'
        elif suffix=='ShowerDrain':
            assert abs(p.y-y)<.15,(suffix,p)
            assert abs(p.z+e.z-floor)<.5
            require(scan(world,(p.x,y,floor+3),(p.x,y,floor-3),[player]),[actor],'Drain grate surface')
            require(scan(world,(p.x,y,floor+3),(p.x,y,floor-3),[player,*actors]),[slab],'Drain floor support')
        else:
            assert 220<p.z+e.z-floor<222 and abs(p.z-e.z-floor-7.4)<.15
            for y2 in (2515,2585,2665,2755):
                for height in (20,102,209):
                    point=floor+height
                    require(scan(world,(1695,y2,point),(1702,y2,point),[player]),[actor],'Shower tile face')
                    hit=scan(world,(1697,y2,point),(1705,y2,point),[player,*actors])
                    assert hit and abs(hit[5].x-x)<.15,'Shower tile has no wall behind it'
            for x2 in (1540,1600,1660,1680):
                point=floor+102
                require(scan(world,(x2,2795,point),(x2,2803,point),[player]),[actor],'Shower return tile face')
                hit=scan(world,(x2,2796,point),(x2,2804,point),[player,*actors])
                assert hit and abs(hit[5].y-2800)<.15,'Shower return tile has no wall behind it'
    RESULT['changing_room_shower']=len(actors)


def verify_gym_weights(world,player,slab,actors):
    floor=DESCRIPTION['floor']
    assert len(actors)==len(GYM_STATIONS)
    for label,x,y,dy,dx in GYM_STATIONS:
        actor,=[item for item in actors if item.actor_has_tag(f'{GYM_WEIGHTS}_{label}')]
        component=actor.static_mesh_component
        p,e=actor.get_actor_bounds(False)
        assert abs(p.z-e.z-floor)<.15 and actor.get_actor_scale3d()==V(1,1,1)
        assert str(component.get_collision_profile_name())=='BlockAll' and component.static_mesh.get_num_triangles(0)>1000
        assert part_name(actor)=='SM_Mansion_Gym'+label and p.x-e.x>1110 and p.x+e.x<1320
        assert all(component.get_material(i).get_path_name().startswith('/Game/Assets/PolyHaven/')
                   for i in range(component.get_num_materials()))
        for fx in (x-dx,x+dx):
            for fy in (y-dy,y+dy):
                require(scan(world,(fx,fy,floor+3),(fx,fy,floor-3),[player]),[actor],f'{label} foot collision')
                support=scan(world,(fx,fy,floor+2),(fx,fy,floor-3),[player,*actors])
                require(support,[slab],f'{label} foot support')
                if support:assert abs(support[5].z-floor)<.15
    RESULT['gym_weights']=len(actors)


def verify_gym_hydration(world,player,slab,actors):
    stand,=[a for a in actors if a.actor_has_tag('GalleryGroup_GymBottleStand')]
    bottle,=[a for a in actors if a.actor_has_tag('GalleryGroup_GymWaterBottle')]
    assert len(actors)==2
    floor=DESCRIPTION['floor']
    for actor,slug in ((stand,'metal_stool_02'),(bottle,'modified_thermos')):
        component=actor.static_mesh_component
        assert component.static_mesh.get_path_name().startswith(f'/Game/Assets/PolyHaven/Props/{slug}/')
        assert actor.get_actor_scale3d()==V(1,1,1) and str(component.get_collision_profile_name())=='BlockAll'
    point,half=stand.get_actor_bounds(False)
    assert abs(point.z-half.z-floor)<.15 and point.x-half.x>1608 and point.x+half.x<1680
    for x,y in ((point.x,point.y),(point.x-18,point.y),(point.x+18,point.y)):
        support=scan(world,(x,y,floor+4),(x,y,floor-4),[player,*actors])
        require(support,[slab],'Gym stand floor support')
        if support:assert abs(support[5].z-floor)<.15
    center,extent=bottle.get_actor_bounds(False)
    assert (center.x-point.x)**2+(center.y-point.y)**2<16
    base=center.z-extent.z
    hit=scan(world,(point.x,point.y,base+2),(point.x,point.y,base-3),[player,bottle])
    require(hit,[stand],'Water bottle seat contact')
    if hit:assert abs(hit[5].z-base)<.15
    RESULT['gym_hydration']=len(actors)


def verify_gym_mirror(world,player,actor,walls):
    x,y=GYM_MIRROR_SITE
    z=DESCRIPTION['floor']
    p,e=actor.get_actor_bounds(False)
    assert actor.get_actor_scale3d()==V(1,1,1)
    assert abs(e.y*2-303)<.15 and abs(e.z*2-152.1)<.15
    assert 1.7<e.x*2<2.2 and abs(p.x-e.x-x+.27)<.3
    component=actor.static_mesh_component
    assert str(component.get_collision_profile_name())=='BlockAll'
    assert part_name(actor)==GYM_MIRROR_NAME and component.static_mesh.get_num_triangles(0)>900
    for cy in (y-101,y,y+101):
        for point in (cy-36,cy+36):
            for height in (119,181,245):
                start,end=(x+5,point,z+height),(x-3,point,z+height)
                require(scan(world,start,end,[player]),[actor],'Gym mirror surface')
                wall=scan(world,start,end,[player,actor])
                require(wall,walls,'Gym mirror wall backing')
                if wall:assert abs(wall[5].x-x)<.15
    RESULT['gym_mirror_panels']=3


def verify_gym_treadmill(world,player,slab,actor):
    x,y=GYM_CARDIO_SITE
    floor=DESCRIPTION['floor']
    p,e=actor.get_actor_bounds(False)
    assert abs(p.z-e.z-floor)<.12 and 135<e.z*2<147
    assert 78<e.x*2<82 and 190<e.y*2<200
    assert p.x-e.x>1576 and p.x+e.x<1674
    assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
    assert actor.get_actor_scale3d()==V(1,1,1) and part_name(actor)=='SM_Mansion_GymTreadmill'
    for side in (-1,1):
        a=x+34*side
        for b in (y-75,y+74):
            require(scan(world,(x+44*side,b,floor+3),(a,b,floor+3),[player]),[actor],'Treadmill foot contact')
            hit=scan(world,(a,b,floor+2),(a,b,floor-4),[player,actor])
            require(hit,[slab],'Treadmill slab support')
            if hit:assert abs(hit[5].z-floor)<.15
    for lane,depth in ((x,y-50),(x,y),(x+18,y+35)):
        hit=scan(world,(lane,depth,floor+28),(lane,depth,floor+6),[player])
        require(hit,[actor],'Continuous treadmill belt')
        if hit:assert abs(hit[5].z-floor-20.6)<.2
    RESULT['gym_treadmill']=True


def verify_treatment_table(world,player,slab,actor,linen):
    x,y=TREATMENT_TABLE_SITE
    floor=DESCRIPTION['floor']
    center,extent=actor.get_actor_bounds(False)
    component=actor.static_mesh_component
    assert str(component.get_collision_profile_name())=='BlockAll' and actor.get_actor_scale3d()==V(1,1,1)
    assert component.static_mesh.get_num_triangles(0)>1000
    assert 73<extent.x*2<76 and 213<extent.y*2<222 and 77<extent.z*2<81,extent
    assert abs(center.z-extent.z-floor)<.12
    for ox in (-27,27):
        for oy in (-68,68):
            a,b=x+ox,y+oy
            require(scan(world,(a+7,b,floor+.8),(a,b,floor+.8),[player]),[actor],'Treatment table foot')
            hit=scan(world,(a,b,floor+2),(a,b,floor-3),[player,actor])
            require(hit,[slab],'Treatment table slab support')
            if hit:assert abs(hit[5].z-floor)<.15
    for oy in (-64,0,62):
        hit=scan(world,(x,y+oy,floor+88),(x,y+oy,floor+70),[player,*linen])
        require(hit,[actor],'Treatment table upholstery')
        if hit:assert abs(hit[5].z-floor-79.6)<.22
    RESULT['treatment_table']=True


def verify_treatment_linen(world,player,table,actors):
    assert len(actors)==len(TREATMENT_LINEN_SITES)
    x,y=TREATMENT_TABLE_SITE
    for index,(side,height) in enumerate(TREATMENT_LINEN_SITES,1):
        shelf=DESCRIPTION['floor']+height
        actor,=[a for a in actors if a.actor_has_tag(f'{TREATMENT_LINEN_TAG}_{index}')]
        p,e=actor.get_actor_bounds(False)
        assert abs(p.z-e.z-shelf)<.12 and p.z+e.z-shelf<15
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
        assert part_name(actor)=='SM_Mansion_IndoorPoolTowels'
        for offset in (-8,0,8):
            hit=scan(world,(x+offset,y+side,shelf+2),(x+offset,y+side,shelf-4),[player,*actors])
            require(hit,[table],'Towel stack rests on the table')
            if hit:assert abs(hit[5].z-shelf)<.14
    RESULT['treatment_towel_stacks']=len(actors)


def verify_cinema_wall_panels(world,player,targets,actors):
    panels,=actors
    assert panels==mesh_actor(world,'SM_Mansion_CinemaAcousticPanels')
    material=panels.static_mesh_component.get_material(0)
    assert material.get_name()=='MI_CinemaAcousticFabric' and '/Assets/AmbientCG/' in material.get_path_name()
    rectangles=cinema_wall_panels(DESCRIPTION)['pieces']
    for x0,y0,z0,x1,y1,z1 in rectangles:
        south=y0<410
        ends=(y1+1,y0) if south else (y0-1,y1)
        for x in (x0+3,(x0+x1)/2,x1-3):
            for z in (z0+3,z1-3):
                start,end=(x,ends[0],z),(x,ends[1],z)
                require(scan(world,start,end,[player]),[panels],'Acoustic panel collision')
                require(scan(world,start,end,[player,panels]),targets['south' if south else 'north'],
                        'Acoustic panel wall mount')
    RESULT['acoustic_wall_panels']=len(rectangles)


def verify_cinema_seating(world,player,slab,seats):
    records=json.loads((ROOT/'AI/cinema_seating_layout.json').read_text(encoding='utf-8'))
    assert len(records)==len(seats)==6
    floor=DESCRIPTION['floor']
    for record in records:
        actor,=[item for item in seats if item.actor_has_tag('GalleryGroup_'+record['group'])]
        component=actor.static_mesh_component
        assert component.static_mesh.get_path_name()==record['paths'][0]
        assert str(component.get_collision_profile_name())=='BlockAll'
        assert actor.get_actor_scale3d()==V(1,1,1) and abs(actor.get_actor_rotation().yaw-90)<.1
        center,half=actor.get_actor_bounds(False)
        assert abs(center.z-half.z-floor)<.2 and 483<center.y-half.y<738
        for x,y in ((center.x-12,center.y),(center.x+12,center.y)):
            require(scan(world,(x,y,floor+6),(x,y,floor-8),[player,*seats]),[slab],'Cinema seat under floor support')
        require(scan(world,(center.x,center.y,floor+100),(center.x,center.y,floor+15),[player]),[actor],'Seat blocks trace')
    assert min(row['minimum_cm'][0] for row in records[3:])-max(row['maximum_cm'][0] for row in records[:3])>110
    assert 990-max(row['maximum_cm'][1] for row in records)>150
    RESULT['cinema_seating']=len(seats)


def verify_cinema_screen(world,player,west_walls,parts):
    assert len(parts)==2
    frame,surface=(mesh_actor(world,part['name']) for part in cinema_screen(DESCRIPTION))
    assert frame in parts and surface in parts
    center,half=surface.get_actor_bounds(False)
    assert abs(half.y*2-336.24)<.15 and abs(half.z*2-189.24)<.15
    assert abs(center.x+half.x-4.2)<.1
    z=DESCRIPTION['floor']
    for y in (545,700,855):
        for height in (72,158,245):
            require(scan(world,(16,y,z+height),(-1,y,z+height),[player]),[surface],'Projection surface collision')
        for height in (63,258):
            start,end=(12,y,z+height),(-1,y,z+height)
            require(scan(world,start,end,[player]),[frame],'Fixed screen frame')
            require(scan(world,start,end,[player,*parts]),west_walls,'Fixed screen wall contact')
    RESULT['screen_width_cm']=round(half.y*2,2)


def verify_cinema_projector(world,player,actor,ceilings):
    x,y=CINEMA_PROJECTOR_SITE
    z=DESCRIPTION['ceiling']
    floor=DESCRIPTION['floor']
    p,e=actor.get_actor_bounds(False)
    assert abs(p.z+e.z-z)<.2 and p.z-e.z-floor>265
    assert 38<2*e.x<42 and 44<2*e.y<47,(p,e)
    component=actor.static_mesh_component
    assert str(component.get_collision_profile_name())=='BlockAll' and actor.get_actor_scale3d()==V(1,1,1)
    assert part_name(actor)==CINEMA_PROJECTOR_NAME and component.static_mesh.get_num_triangles(0)>900
    for a in (x-5,x,x+5):
        for b in (y-5,y+5):
            require(scan(world,(a,b,z-5),(a,b,z+.06),[player]),[actor],'Projector ceiling bracket')
            hit=scan(world,(a,b,z-2),(a,b,z+8),[player,actor])
            require(hit,ceilings,'Projector mount ceiling contact')
            if hit:assert abs(hit[5].z-z)<.15
    screen=mesh_actor(world,cinema_screen(DESCRIPTION)[1]['name'])
    require(scan(world,(x-23,y-4,z-28),(2,700,floor+190),[player,actor]),[screen],'Clear lens-to-screen path')
    RESULT['projector_headroom_cm']=round(p.z-e.z-floor,2)


def verify_cinema_ceiling_fill(world,player,actor,wall):
    x,y,height=CINEMA_WASH_POINT
    z=DESCRIPTION['floor']+height
    assert actor.get_actor_scale3d()==V(1,1,1) and part_name(actor)==CINEMA_WASH_NAME
    assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
    for offset in (-20,0,20):
        for up in (3,7):
            start,end=(x+offset,y+19,z+up),(x+offset,y-3,z+up)
            require(scan(world,start,end,[player]),[actor],'Cinema light fixture shield')
            hit=scan(world,start,end,[player,actor])
            require(hit,wall,'Cinema light mounting surface')
            if hit:assert abs(hit[5].y-y)<.15
    source,=[light for light in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.RectLight)
             if light.actor_has_tag(CINEMA_WASH_TAG)]
    assert (source.get_actor_location()-V(x,y+11,z+9.4)).length()<.1
    light=source.get_component_by_class(unreal.RectLightComponent)
    assert light.get_editor_property('cast_shadows') and light.get_editor_property('intensity')==2250.
    assert abs(source.get_actor_rotation().pitch-13)<.1
    RESULT['cinema_ceiling_wash']=True


def verify_cinema_speakers(world,player,actors,panels,east):
    assert len(actors)==len(CINEMA_SPEAKERS)
    z=DESCRIPTION['floor']+196
    for index,(name,x,y,yaw,(a,b)) in enumerate(CINEMA_SPEAKERS):
        actor,=[prop for prop in actors if prop.actor_has_tag(f'{CINEMA_SPEAKER_TAG}_{index}')]
        component=actor.static_mesh_component
        assert str(component.get_collision_profile_name())=='BlockAll' and actor.get_actor_scale3d()==V(1,1,1)
        assert abs((actor.get_actor_rotation().yaw-yaw+180)%360-180)<.1
        p,e=actor.get_actor_bounds(False)
        assert part_name(actor)==CINEMA_SPEAKER_NAME and component.static_mesh.get_num_triangles(0)>900
        assert abs(2*e.z-37.6)<.15 and abs(p.z-z)<.15
        assert 8.3<2*(e.x if a else e.y)<8.8,(name,p,e)
        for lateral in (-9,0,9):
            for height in (-12,0,12):
                base_x,base_y=x-lateral*b,y+lateral*a
                start=(base_x+12*a,base_y+12*b,z+height)
                end=(base_x-2*a,base_y-2*b,z+height)
                require(scan(world,start,end,[player]),[actor],f'{name} speaker collision')
                support=scan(world,start,end,[player,*actors])
                require(support,east if a else panels,f'{name} speaker backing')
                if support:assert math.hypot(support[5].x-base_x,support[5].y-base_y)<.15
    RESULT['cinema_speakers']=len(actors)


def verify_cinema_controller(world,player,slab,actors):
    assert len(actors)==2
    records=json.loads((ROOT/'AI/cinema_controller_layout.json').read_text(encoding='utf-8'))
    table,control=[],[]
    for record,group in zip(records,(table,control)):
        actor,=[item for item in actors if item.actor_has_tag('GalleryGroup_'+record['group'])]
        assert actor.static_mesh_component.static_mesh.get_path_name()==record['paths'][0]
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
        assert actor.get_actor_scale3d()==V(1,1,1)
        group.append(actor)
    surface,data=records
    sx0,sy0,floor=surface['minimum_cm']
    sx1,sy1,top=surface['maximum_cm']
    assert abs(floor-DESCRIPTION['floor'])<.05 and sx1<245
    x0,y0,z0=data['minimum_cm']
    x1,y1,_=data['maximum_cm']
    assert sx0+4<x0<x1<sx1-4 and sy0+4<y0<y1<sy1-4 and abs(z0-top)<.1
    for x,y in ((sx0+5,sy0+5),(sx1-5,sy1-5)):
        require(scan(world,(x,y,floor+3),(x,y,floor-3),[player,*actors]),[slab],'Cinema table floor contact')
    x,y=(x0+x1)/2,(y0+y1)/2
    require(scan(world,(x,y,top+2),(x,y,top-3),[player,*control]),table,'Controller tabletop contact')
    RESULT['cinema_tabletop']=len(actors)


def verify_staff_washroom(world,player,slabs,east_walls,fittings):
    z=DESCRIPTION['floor']
    manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))
    sources={entry['id']:entry.get('source','') for entry in manifest['assets']}
    assert len(fittings)==len(WASHROOM_FITTINGS)
    for fitting,x,y,yaw in WASHROOM_FITTINGS:
        actor,=[item for item in fittings if part_name(item)==f'SM_Mansion_Staff{fitting}']
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert (actor.get_actor_location()-V(x,y,z)).length()<.05
        component=actor.static_mesh_component
        assert str(component.get_collision_profile_name())=='BlockAll'
        for index in range(component.get_num_materials()):
            material=component.get_material(index)
            slot=component.static_mesh.get_editor_property('static_materials')[index]
            if (ROOM in ('G_BATH','A_BATH') and fitting=='Mirror'
                    and str(slot.material_slot_name)=='Reflective'
                    and material.get_path_name()==('/Game/EchoProtocol/Mansion/Anterooms/Mirrors/'
                                                  'M_MansionSilverMirror.M_MansionSilverMirror')):
                continue
            assert material.get_editor_property('parent').get_name()=='M_Surface_Master'
            assert sources.get(material.get_name(),'').startswith('https://polyhaven.com/a/'),material
        center,half=actor.get_actor_bounds(False)
        if fitting=='Toilet':
            assert abs(center.z-half.z-z)<.1 and 60<half.y*2<65,(center,half)
            require(scan(world,(x,y+25,z+1),(x,y+25,z-2),[player,*fittings]),slabs,'Toilet floor contact')
            require(scan(world,(x,y+25,z+100),(x,y+25,z+1),[player]),[actor],'Toilet collision')
        else:
            mount_height=72 if fitting=='Basin' else 146
            assert abs(center.x+half.x-x)<.65 and 59<half.y*2<63,(center,half)
            require(scan(world,(x-2,y,z+mount_height),(x+1,y,z+mount_height),[player,*fittings]),east_walls,f'{fitting} wall contact')
            require(scan(world,(x-60,y,z+mount_height),(x+.1,y,z+mount_height),[player]),[actor],f'{fitting} collision')
    RESULT['washroom_fixtures']=len(fittings)


def verify_bath_vanity(world,player,east_walls,washroom,vanities):
    vanity,=vanities
    basin,=[actor for actor in washroom if part_name(actor)=='SM_Mansion_StaffBasin']
    base=basin.get_actor_location()
    assert part_name(vanity)==VANITY_MESH and vanity.get_actor_scale3d()==V(1,1,1)
    assert (vanity.get_actor_location()-base).length()<.05
    assert str(vanity.static_mesh_component.get_collision_profile_name())=='BlockAll'
    center,extent=vanity.get_actor_bounds(False)
    width=extent.y*2
    assert min(abs(width-62),abs(width-62.8))<.15 and abs(center.z-extent.z-base.z-16)<.15
    assert abs(center.z+extent.z-base.z-72)<.15
    for y in (base.y-20,base.y+20):
        wall=scan(world,(base.x-4,y,base.z+50),(base.x+3,y,base.z+50),[player,vanity,*washroom])
        require(wall,east_walls,'Vanity mounting block backed by the east wall')
        fit=scan(world,(base.x-4,y,base.z+50),(base.x+3,y,base.z+50),[player,*east_walls,*washroom])
        require(fit,[vanity],'Vanity mounting plate touches its wall')
        if fit and wall:assert abs(fit[5].x-wall[5].x)<2.4
        require(scan(world,(base.x-55,y,base.z+42),(base.x-35,y,base.z+42),[player]),
                [vanity],'Cabinet fronts face inward toward the bathroom')
    if width>62.5 or STEP=='vanitytop':
        for x,y in ((base.x-29,base.y-21),(base.x-29,base.y+21),(base.x-34,base.y)):
            hit=scan(world,(x,y,base.z+73),(x,y,base.z+68.5),[player,*washroom])
            require(hit,[vanity],'Stone counter closes the exposed support around the basin')
            if hit:assert abs(hit[5].z-base.z-71.99)<.15
        x,y=base.x-24,base.y
        assert not scan(world,(x,y,base.z+73),(x,y,base.z+68.5),[player,*washroom]),'Waste bore must stay open'
        RESULT['continuous_vanity_top']=True
    RESULT['wall_hung_vanity_brackets']=2


def verify_powder_room_window(world,player,walls,windows):
    window,=windows
    p,h=window.get_actor_bounds(False)
    assert abs(p.y-850)<.1 and abs(p.z-215)<.1
    assert abs(h.y-40.7)<.15 and abs(h.z-40.7)<.15
    assert part_name(window)==POWDER_WINDOW_NAME and window.get_actor_scale3d()==V(1,1,1)
    component=window.static_mesh_component
    assert str(component.get_collision_profile_name())=='BlockAll'
    materials={component.get_material(i).get_name() for i in range(component.get_num_materials())}
    assert materials=={'MI_PowderRoomPrivacyGlass','MI_PowderRoomWindowFrame','MI_PowderRoomWindowGasket'}
    for y in (811,822,850,878,889):
        for z in (176,185,200,215,230,245,254):
            require(scan(world,(20,y,z),(-22,y,z),[player]),[window],'Guest bathroom pane or frame blocks the opening')
    for y,z,dy,dz in ((811,215,-1,0),(889,215,1,0),(850,176,0,-1),(850,254,0,1)):
        hit=scan(world,(-7,y,z),(-7,y+4*dy,z+4*dz),[player,window])
        require(hit,walls,'Recessed window frame touches the wall reveal')
    RESULT['window_probes']=39


def verify_guest_bath_windows(world,player,walls,windows):
    assert len(windows)==2
    for index,(a,_,b,c,_,d) in enumerate(PARTS['north']['cuts'],1):
        window,=[actor for actor in windows if actor.actor_has_tag(f'{GUEST_BATH_WINDOW_TAG}_{index}')]
        x,z=(a+c)*.5,(b+d)*.5
        assert window.get_actor_location()==V(x,2800,z)
        assert window.get_actor_scale3d()==V(1,1,1) and part_name(window)==POWDER_WINDOW_NAME
        component=window.static_mesh_component
        assert str(component.get_collision_profile_name())=='BlockAll'
        materials={component.get_material(i).get_name() for i in range(component.get_num_materials())}
        assert materials=={'MI_PowderRoomPrivacyGlass','MI_PowderRoomWindowFrame','MI_PowderRoomWindowGasket'}
        for u in (a+1,a+12,x,c-12,c-1):
            for v in (b+1,b+10,z-10,z,z+10,d-10,d-1):
                require(scan(world,(u,2780,v),(u,2838,v),[player]),[window],f'Guest privacy window {index} closure')
        for u,v,dx,dz in ((a+1,z,-1,0),(c-1,z,1,0),(x,b+1,0,-1),(x,d-1,0,1)):
            hit=scan(world,(u,2807,v),(u+dx*4,2807,v+dz*4),[player,window])
            require(hit,walls,f'Guest privacy window {index} reveal fit')
    RESULT['guest_bath_windows']=len(windows)


def verify_upper_bath_window(world,player,walls,actors):
    window,=actors
    _,_,point,(a,b,c,d),offset,yaw=upper_privacy_aperture()
    center,z=(a+c)*.5,(b+d)*.5
    assert (window.get_actor_location()-V(*point(offset,center,z))).length()<.05
    angle=(window.get_actor_rotation().yaw-yaw+180)%360-180
    assert window.get_actor_scale3d()==V(1,1,1) and abs(angle)<.1
    component=window.static_mesh_component
    assert component.static_mesh.get_name()==POWDER_WINDOW_NAME
    assert str(component.get_collision_profile_name())=='BlockAll'
    assert {'MI_PowderRoomPrivacyGlass','MI_PowderRoomWindowFrame','MI_PowderRoomWindowGasket'}=={
        component.get_material(i).get_name() for i in range(component.get_num_materials())}
    require(scan(world,point(26,center,z),point(-43,center,z),[player]),[window],'Upper bath center glass blocks')
    for along in (a+.25,a+8,center,c-8,c-.25):
        for zz in (b+.25,b+8,z,d-8,d-.25):
            require(scan(world,point(26,along,zz),point(-43,along,zz),[player]),[window,*walls],
                    'Upper bath window closure')
    depth=offset+3
    for along,zz,da,dz in ((a+1,z,-4,0),(c-1,z,4,0),(center,b+1,0,-4),(center,d-1,0,4)):
        require(scan(world,point(depth,along,zz),point(depth,along+da,zz+dz),[player,window]),walls,
                'Upper bath frame meets the reveal')
    measurement='controlled_vestibule_window' if ROOM=='SAFE_HALL' else f'suite_{ROOM[0].lower()}_bath_window'
    RESULT[measurement]=True


def verify_service_east_window(world,player,walls,actors):
    assert len(actors)==2
    casing,=[actor for actor in actors if part_name(actor)==LIBRARY_JAMB_NAME]
    window,=[actor for actor in actors if actor!=casing]
    _,a,b,_,c,d=PARTS['east']['cuts'][0]
    assert c-a==190 and d-b==220
    face=PARTS['east']['pieces'][0][0]
    station,height=(a+c)*.5,(b+d)*.5
    p,h=window.get_actor_bounds(False)
    assert abs(p.x-face-20.1)<.1 and abs(p.y-station)<.1 and abs(p.z-height)<.1
    assert abs(h.y-106)<.1 and abs(h.z-115)<.1 and p.x-h.x>face
    for actor in actors:
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
    component=window.static_mesh_component
    assert component.static_mesh.get_path_name().split('.')[0]==SKYLIGHT_MESH
    assert any(component.get_material(i).get_name()=='M_PilotClearGlass' for i in range(component.get_num_materials()))
    require(scan(world,(face-25,station,height),(face+48,station,height),[player,casing]),[window],
            'East window center glass blocks')
    for y in (a-2,c+2):
        for z in (b+10,height,d-10):
            require(scan(world,(face-9,y,z),(face+3,y,z),[player]),[casing],'East casing covers the reveal')
    for y in (a+.25,*range(math.ceil(a+16),math.floor(c-12),22),c-.25):
        for z in (b+2,*range(b+19,d-12,22),d-2):
            require(scan(world,(face-28,y,z),(face+55,y,z),[player]),[window,casing,*walls],
                    f'East window closure at Y{y:g} Z{z}')
    for y,sign in ((a+.25,1),(c-.25,-1)):
        for z in range(b+6,d-6,13):
            require(scan(world,(face-22,y+sign*8,z),(face+48,y-sign*8,z),[player]),[window,casing,*walls],
                    'East window closes its angled jamb')
    RESULT['east_windows_checked']=1


def verify_room_shower(world,player,slabs,walls,actors):
    z=DESCRIPTION['floor']
    for suffix,x,y,yaw in BATH_SHOWER_SITES[ROOM][1]:
        actor,=[item for item in actors if part_name(item)==f'SM_Mansion_Changing{suffix}']
        component=actor.static_mesh_component
        assert actor.get_actor_scale3d()==V(1,1,1) and str(component.get_collision_profile_name())=='BlockAll'
        assert actor.get_actor_location()==V(x,y,z) and abs(actor.get_actor_rotation().yaw-yaw)<.1
        if suffix=='Shower':
            for height in (z+112,z+186):
                require(scan(world,(x-13,y,height),(x+3,y,height),[player]),[actor],'Guest shower bracket')
                require(scan(world,(x-3,y,height),(x+3,y,height),[player,*actors]),walls,'Guest shower wall support')
        elif suffix=='ShowerScreen':
            require(scan(world,(x-6,y,z+5),(x+1,y,z+5),[player]),[actor],'Guest shower wall channel')
            require(scan(world,(x-6,y,z+5),(x+1,y,z+5),[player,*actors]),walls,'Guest shower channel fits into its wall notch')
            for xx in (x-103,x-55,x-8):
                require(scan(world,(xx,y-7,z+100),(xx,y+7,z+100),[player]),[actor],'Guest shower glass blocks the wet edge')
                require(scan(world,(xx,y,z+3),(xx,y,z-3),[player,*actors]),slabs,'Guest shower glass floor support')
        else:
            require(scan(world,(x,y,z+3),(x,y,z-3),[player]),[actor],'Guest shower drain contact')
            require(scan(world,(x,y,z+3),(x,y,z-3),[player,*actors]),slabs,'Guest shower drain rests on the floor')
    RESULT['room_shower_parts']=len(actors)


def verify_bath_wet_wall(world,player,targets,shower,trim):
    records=json.loads(bath_wet_wall_receipt().read_text(encoding='utf-8'))
    assert set(records)=={'east','south' if ROOM=='A_BATH' else 'north'}
    area=0.
    expected_area=0.
    for side,data in records.items():
        wall,=[actor for actor in targets[side] if part_name(actor)==data['mesh']]
        component=wall.static_mesh_component
        names=[str(slot.material_slot_name) for slot in component.static_mesh.get_editor_property('static_materials')]
        assert set(names)==set(data['base_slots'])|{'WetWall'}
        finish=component.get_material(names.index('WetWall'))
        assert finish.get_name()==f'MI_{ROOMS[ROOM][0]}WetWall'
        assert finish.get_editor_property('parent').get_name()=='M_Surface_Master'
        assert LIB.get_metadata_tag(finish,'AI_Source')==LIB.get_metadata_tag(LIB.load_asset(FINISHES['Tile']),'AI_Source')
        start,end,bottom,top=data['extent_cm']
        face=data.get('wall_face_cm',290 if side=='east' else 0)
        openings=data.get('openings_cm',[])
        for along in range(start+10,end-8,25):
            for z in range(bottom+15,top-8,25):
                if any(x0-.5<=along<=x1+.5 and z0-.5<=z<=z1+.5 for x0,x1,z0,z1 in openings):continue
                if side=='east':a,b=(face-5,along,z),(face+5,along,z)
                else:
                    inside=5 if side=='south' else -5
                    a,b=(along,face+inside,z),(along,face-inside,z)
                hit=scan(world,a,b,[player,*shower,*trim])
                require(hit,[wall],f'{side} shower wall has continuous backing at {along}, {z}')
                if hit:assert abs((hit[5].x if side=='east' else hit[5].y)-face)<.3
        area+=data['area_m2']
        expected_area+=((end-start)*(top-bottom)-sum((x1-x0)*(z1-z0) for x0,x1,z0,z1 in openings))/10000
    assert expected_area*.96<area<expected_area*1.001
    RESULT['bath_wet_wall_area_m2']=area


def verify_staff_washroom_accessories(world,player,targets,accessories):
    assert len(accessories)==len(WASHROOM_SMALL)
    for name,x,y,_,height,wall in WASHROOM_SMALL:
        actor,=[item for item in accessories if part_name(item)==f'SM_Mansion_Staff{name}']
        component=actor.static_mesh_component
        assert str(component.get_collision_profile_name())=='BlockAll' and actor.get_actor_scale3d()==V(1,1,1)
        assert all(component.get_material(slot).get_path_name().startswith('/Game/Assets/PolyHaven/')
                   for slot in range(component.get_num_materials()))
        z=DESCRIPTION['floor']+height
        start,end=((x-16,y,z),(x+.2,y,z)) if wall=='east' else ((x,y+16,z),(x,y-.2,z))
        require(scan(world,start,end,[player]),[actor],f'{name} collision')
        require(scan(world,start,end,[player,*accessories]),targets[wall],f'{name} wall contact')
    RESULT['washroom_accessories']=len(accessories)


def verify_living_seats(world,player,slab,seating):
    records=json.loads((ROOT/'AI/living_seating_layout.json').read_text(encoding='utf-8'))
    assert len(seating)==len(records)==3
    for record in records:
        seat,=[actor for actor in seating if actor.actor_has_tag('GalleryGroup_'+record['group'])]
        component=seat.static_mesh_component
        assert component.static_mesh.get_path_name()==record['paths'][0]
        assert str(component.get_collision_profile_name())=='BlockAll'
        scale=seat.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        center,extent=seat.get_actor_bounds(False)
        assert abs(center.z-extent.z)<.15 and center.x+extent.x<1100
        hit=scan(world,(center.x,center.y,5),(center.x,center.y,-12),[player,*seating])
        require(hit,[slab],record['group']+' ground contact')
        if hit:assert abs(hit[5].z)<.25
    assert records[1]['minimum_cm'][1]-records[0]['maximum_cm'][1]>=35
    assert records[2]['minimum_cm'][1]-records[1]['maximum_cm'][1]>=35
    RESULT['approved_furniture']=len(seating)


def verify_family_laundry_washer(world,player,slabs,washer):
    component=washer.static_mesh_component
    z=DESCRIPTION['floor']
    assert washer.get_actor_scale3d()==V(1,1,1)
    assert str(component.get_collision_profile_name())=='BlockAll'
    manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
    provenance,=[row for row in manifest if row['path']==component.static_mesh.get_path_name()]
    assert (provenance['source'],provenance['license'])==(LAUNDRY_WASHER_SOURCE,'CC-BY-4.0')
    assert all(component.get_material(i).get_path_name().startswith(LAUNDRY_WASHER_FOLDER+'/')
               for i in range(component.get_num_materials()))
    center,extent=washer.get_actor_bounds(False)
    assert abs(center.x-2535)<.1 and abs(center.y+extent.y-2385)<.1 and abs(center.z-extent.z-z)<.1
    assert (extent*2-V(66.26,63.94,84)).length()<1
    for x in (2515,2555):
        for y in (2338,2364):
            hit=scan(world,(x,y,z+6),(x,y,z-9),[player,washer])
            require(hit,slabs,f'Washer floor at {x}, {y}')
            assert hit and abs(hit[5].z-z)<.2
    for x in (2518,2535,2552):
        require(scan(world,(x,2220,z+45),(x,2375,z+45),[player]),[washer],'Washer front blocks the player')
    RESULT['laundry_washer_cm']=[round(extent.x*2,2),round(extent.y*2,2),round(extent.z*2,2)]


def verify_native_group(parts,record):
    assert {actor.static_mesh_component.static_mesh.get_path_name() for actor in parts}==set(record['paths'])
    assert len(parts)==len(record['paths']) and record['license']=='CC0-1.0'
    for actor in parts:
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'


def check_visitor_court(world,player):
    actors=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            if actor.actor_has_tag('MansionVisitorCourtPlanter')]
    slab=mesh_actor(world,'SM_Mansion_ForecourtPaving')
    records=json.loads((ROOT/'AI/visitor_court_planting.json').read_text(encoding='utf-8'))
    assert len(records)==2 and len(actors)==6
    for record in records:
        group=[actor for actor in actors if actor.actor_has_tag('GalleryGroup_'+record['group'])]
        verify_native_group(group,record)
        pot,=[actor for actor in group if part_name(actor)=='potted_plant_02_pot']
        center,extent=pot.get_actor_bounds(False)
        base=center.z-extent.z
        assert abs(base-record['minimum_cm'][2])<.15
        for dx,dy in ((-8,-8),(-8,8),(8,-8),(8,8)):
            x,y=center.x+dx,center.y+dy
            contact=scan(world,(x,y,base+3),(x,y,base-4),[player,*actors])
            require(contact,[slab],'Planter base contact')
            if contact:assert abs(contact[5].z-base)<.2
        assert abs(center.x-940)>200 and -95<center.y<-52
    RESULT['complete_pots']=2
    assert not RESULT['gaps'],RESULT['gaps']


def check_guard_booth(world,player):
    booth,=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            if actor.actor_has_tag(GUARD_BOOTH_TAG)]
    slab=mesh_actor(world,PARTS['floor']['name'])
    body=booth.static_mesh_component
    assert booth.get_actor_scale3d()==V(1,1,1) and slab.get_actor_scale3d()==V(1,1,1)
    assert str(body.get_collision_profile_name())=='BlockAll'
    assert booth.get_actor_location()==V(1580,-3050,0)
    assert all(body.get_material(i).get_path_name().startswith(GUARD_BOOTH_FOLDER+'/')
               for i in range(body.get_num_materials()))
    manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
    source,=[item for item in manifest if item['path']==body.static_mesh.get_path_name()]
    assert (source['source'],source['license'])==(GUARD_BOOTH_SOURCE,'CC-BY-4.0')
    widths=[]
    for z in (25,90,160,205):
        for y in (-2917,-2913):
            a,b=[scan(world,(1685,y,z),(x,y,z),[player]) for x in (1545,1800)]
            assert a and b and a[9]==booth and b[9]==booth,('Booth door sides',y,z)
            widths.append(b[5].x-a[5].x)
    assert 100<min(widths)<max(widths)<140,widths
    for x in range(1410,1760,25):
        for y in range(-3160,-2930,25):
            support=scan(world,(x,y,8),(x,y,-23),[player,booth])
            require(support,[slab],'Booth standing surface')
            if support:assert abs(support[5].z)<.2
            base=scan(world,(x,y,4),(x,y,-36),[player,booth,slab])
            assert base and isinstance(base[9],unreal.Landscape) and -28<base[5].z<=0,(x,y,base)
    RESULT['clear_frame_cm']=round(min(widths),2)
    assert not RESULT['gaps'],RESULT['gaps']


def check_visitor_parking(world,player):
    court=mesh_actor(world,'SM_Mansion_ForecourtPaving')
    fittings=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
              if actor.actor_has_tag('MansionVisitorCourtPlanter') or part_name(actor)=='SM_Mansion_WideDoorFrame']
    c=court.static_mesh_component
    assert str(c.get_collision_profile_name())=='BlockAll' and court.get_actor_scale3d()==V(1,1,1)
    assert c.get_num_materials()==2
    assert {c.get_material(i).get_name() for i in range(2)}=={'MI_LandingMark','MI_concrete_floor'}
    receipt=json.loads((ROOT/'SourceArt/MansionAnterooms/parking.json').read_text(encoding='utf-8'))
    assert receipt['visitor_bay_widths_cm']==[306,291]
    specs=receipt['parts'][0]
    for x,y,expected in specs['probes']:
        sample=scan(world,(x,y,expected+11),(x,y,expected-8),[player,*fittings])
        require(sample,[court],f'Painted forecourt continuous support at {x:g} {y:g}')
        if sample:assert abs(sample[5].z-expected)<.15,(x,y,sample[5].z,expected)
    for x0,y0,x1,y1 in receipt['paint_bounds_cm']:
        for x,y in (((x0+x1)/2,(y0+y1)/2),(x0+2,y0+2),(x1-2,y1-2)):
            hit=scan(world,(x,y,10),(x,y,-8),[player,*fittings])
            require(hit,[court],f'Grade at parking paint X{x:g} Y{y:g}')
            assert hit and abs(hit[5].z-.1288)<.15
    RESULT['visitor_parking_bays']=2
    assert not RESULT['gaps'],RESULT['gaps']


def check_driveway_gate(world,player):
    gate=mesh_actor(world,PARTS['gates']['name'])
    piers=mesh_actor(world,PARTS['gateposts']['name'])
    ignored=[player,gate,piers]
    for actor in (gate,piers):
        component=actor.static_mesh_component
        assert actor.get_actor_scale3d()==V(1,1,1) and str(component.get_collision_profile_name())=='BlockAll'
        assert component.get_material(0).get_path_name().startswith('/Game/Assets/PolyHaven/')
    for y in (-3150,-3105,-3060,-3015,-2970,-2925):
        for z in (34,179):
            sides=[scan(world,(1000,y,z),(x,y,z),[player]) for x in (675,1322)]
            assert all(hit and hit[9]==gate for hit in sides),('Gate edge',y,z)
            assert abs(sides[1][5].x-sides[0][5].x-600)<.25
    for x in (668,685,1319,1333):
        for y in (-3225,-3205,-3185):
            hit=scan(world,(x,y,224),(x,y,171),[player,gate])
            require(hit,[piers],f'Gate pier top X{x} Y{y}')
            ground=scan(world,(x,y,20),(x,y,-30),ignored)
            assert ground and ground[5].z>-15,(x,y,ground)
    RESULT['driveway_width_cm']=600
    assert not RESULT['gaps'],RESULT['gaps']


def check_garden_accents(world,player):
    actors=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            if actor.actor_has_tag(GARDEN_ACCENT_TAG)]
    assert len(actors)==len(GARDEN_SITES)
    bounds=[]
    for name,kind,x,y,_ in GARDEN_SITES:
        actor,=[item for item in actors if item.get_actor_label()==name]
        assert actor.get_actor_scale3d()==V(1,1,1)
        c=actor.static_mesh_component
        assert str(c.get_collision_profile_name())=='BlockAll'
        assert c.static_mesh.get_path_name().startswith(GARDEN_PACKAGE)
        assert all(c.get_material(i).get_path_name().startswith('/Game/Assets/PolyHaven/') for i in range(c.get_num_materials()))
        center,half=actor.get_actor_bounds(False)
        height=scan(world,(x,y,25),(x,y,-420),[player,*actors])
        assert height and isinstance(height[9],unreal.Landscape),(name,height)
        ground=height[5].z
        burial=ground-center.z+half.z
        assert abs(burial-(7 if kind=='tree' else 10))<.25,(name,burial)
        start,end=(x-40,x+44) if kind=='tree' else (center.x-half.x-10,center.x+half.x+10)
        for along in (-3,0,3):
            require(scan(world,(start,y+along,ground+9),(end,y+along,ground+9),[player]),[actor],name+' ground contact')
        for other_center,other_half in bounds:
            assert abs(center.x-other_center.x)>half.x+other_half.x+10 or abs(center.y-other_center.y)>half.y+other_half.y+10,name
        bounds.append((center,half))
    RESULT['garden_trees']=4
    RESULT['garden_stones']=2
    assert not RESULT['gaps'],RESULT['gaps']


def check_estate_ground_edges():
    latest=ROOT/'AI/test_runs/estate_ground_latest.json'
    latest.unlink(missing_ok=True)
    unreal.SystemLibrary.execute_console_command(EDITOR.get_editor_world(),'Faultline.EstateGroundCheck')
    result=json.loads(latest.read_text(encoding='utf-8-sig'))
    assert result['ground_probes']>=250000 and result['eye_points']>=68
    for key in ('ground_holes','height_errors','component_join_errors','below_horizon_void'):
        assert not result[key],(key,result[key][:15])
    RESULT['estate_ground']=result


def check_north_lawn(world,player):
    trees=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
           if actor.actor_has_tag(NORTH_TREE_TAG)]
    assert len(trees)==len(NORTH_TREE_SITES)
    for name,x,y,_ in NORTH_TREE_SITES:
        tree,=[item for item in trees if item.get_actor_label()==name]
        component=tree.static_mesh_component
        assert tree.get_actor_scale3d()==V(1,1,1) and str(component.get_collision_profile_name())=='BlockAll'
        assert component.static_mesh.get_path_name().startswith(GARDEN_PACKAGE)
        assert all(component.get_material(i).get_path_name().startswith('/Game/Assets/PolyHaven/')
                   for i in range(component.get_num_materials()))
        center,extent=tree.get_actor_bounds(False)
        height=scan(world,(x,y,350),(x,y,-450),[player,*trees])
        assert height and isinstance(height[9],unreal.Landscape),(name,height)
        assert abs(height[5].z-center.z+extent.z-7)<.2
        z=height[5].z+10
        require(scan(world,(x-40,y,z),(x+44,y,z),[player]),[tree],name+' ground contact')
    turf=[]
    for x in range(-350,2640,100):
        for y in range(4450,5040,100):
            h=scan(world,(x,y,200),(x,y,-250),[player,*trees])
            assert h,(x,y)
            turf.append(isinstance(h[9],unreal.Landscape))
    assert sum(turf)>len(turf)*.97
    assert not RESULT['gaps'],RESULT['gaps']
    RESULT['north_lawn_trees']=len(trees)
    RESULT['lawn_grid_sections']=len(turf)


def check_garden_stair(world,player):
    g=garden_stair
    visible,rail,support,ramp=[mesh_actor(world,name) for name in g.MESHES]
    lo,hi=g.LEFT+15,g.RIGHT-15
    for step in range(1,g.RISERS):
        y=g.FIRST_STEP+(step-.5)*g.TREAD
        z=g.TOP_Z-step*g.RISE
        for x in (lo,(lo+hi)/2,hi):
            m=scan(world,(x,y,z+45),(x,y,z-7),[player,ramp])
            require(m,[visible],f'Tread {step} at X{x:g} Y{y:g}')
            if m:assert abs(m[5].z-z)<.35,(step,x,y,m[5].z,z)
            expected=g.ramp_height(y)
            walk=scan(world,(x,y,expected+8),(x,y,expected-4),[player,visible])
            require(walk,[ramp],f'Continuous travel surface at X{x:g} Y{y:g}')
            if walk:assert abs(walk[5].z-expected)<.5
    base=mesh_actor(world,'SM_Mansion_ShowKitchenCeiling')
    parapet=mesh_actor(world,'SM_Mansion_FamilyTerraceParapet')
    for x in range(lo,hi+1,20):
        for y in (2805,2820,g.TOP_JOIN-.6,g.TOP_JOIN+.6,2850,2890):
            m=scan(world,(x,y,387),(x,y,370),[player,parapet])
            require(m,[base,ramp,visible],f'Terrace join X{x:g} Y{y:g}')
            if m:assert abs(m[5].z-g.TOP_Z)<.3
    for y in (2843,3047,3280):
        for x in (g.LEFT+6,g.RIGHT-6):
            natural=scan(world,(x,y,15),(x,y,-70),[player,visible,ramp,rail,support])
            assert natural and (isinstance(natural[9],unreal.Landscape) or part_name(natural[9])=='SM_Mansion_GardenTerrace')
            side=scan(world,(x-8,y,natural[5].z+10),(x+8,y,natural[5].z+10),[player])
            require(side,[support],f'Stair foot sits into ground at X{x} Y{y}')
            for drop in (24,19,15,10,5):
                z=g.stringer_top(y)-drop
                head=scan(world,(x-7,y,z),(x+7,y,z),[player,visible,ramp])
                require(head,[support],f'Stair support reaches the stringer at X{x} Y{y} Z{z:g}')
    for y in (2848,2920,3090,3170,3250,3380,3540,3590):
        for x in (g.LEFT-3,g.RIGHT+3):
            z=g.ramp_height(y)
            hit=scan(world,(x,y,z+112),(x,y,z+94),[player])
            require(hit,[rail],f'Handrail at X{x} Y{y}')
            if hit:assert 103.5<hit[5].z-z<106
    small_gap=scan(world,(2265,g.LOW_JOIN+10,0),(2265,g.LOW_JOIN+10,-35),[player])
    assert small_gap and abs(small_gap[5].z-g.LOW_JOIN_Z)<3.5,small_gap
    if STEP=='walk':
        for z in (410,455,480):
            opening=scan(world,(2265,2730,z),(2265,2846,z),[player])
            assert not opening,('Garden stairs opening blocked',z,part_name(opening[9]) if opening else None)
    assert not RESULT['gaps'],RESULT['gaps']
    RESULT['garden_stair_treads']=g.RISERS-1


def check_nearby_houses(world,player):
    static=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    houses=[actor for actor in static if actor.actor_has_tag(NEARBY_HOUSE_TAG)]
    assert len(houses)==len(NEARBY_HOUSE_SITES)
    invoice=json.loads((ROOT/'SourceArt/Sketchfab/MansionNearbyHouse/native_fit.json').read_text(encoding='utf-8'))
    for number,(x,y,z,_) in enumerate(NEARBY_HOUSE_SITES,1):
        house,=[actor for actor in houses if actor.actor_has_tag(f'MansionNearbyHouse{number}')]
        footing=mesh_actor(world,PARTS['base'+str(number)]['name'])
        component=house.static_mesh_component
        middle,extent=house.get_actor_bounds(False)
        assert house.get_actor_scale3d()==V(1,1,1) and component.static_mesh.get_path_name().startswith(NEARBY_HOUSE_FOLDER)
        assert str(component.get_collision_profile_name())=='BlockAll'
        assert all(component.get_material(i).get_path_name().startswith(NEARBY_HOUSE_FOLDER)
                   for i in range(component.get_num_materials()))
        assert abs(middle.z-extent.z-z)<.2
        assert max(abs(v-w) for v,w in zip((extent.x*2,extent.y*2,extent.z*2),invoice['size_cm']))<.35
        for dx in (-635,-400,-200,0,200,400,635):
            for dy in (-427,-210,0,210,427):
                h=scan(world,(x+dx,y+dy,z+8),(x+dx,y+dy,z-7),[player,*houses])
                require(h,[footing],f'House {number} solid footing at X{x+dx} Y{y+dy}')
                if h:assert abs(h[5].z-z)<.25
                ground=scan(world,(x+dx,y+dy,z+40),(x+dx,y+dy,z-80),[player,*houses,footing])
                assert ground and isinstance(ground[9],unreal.Landscape)
                assert z-65<ground[5].z<z,(number,x+dx,y+dy,z,ground[5].z)
    assert not RESULT['gaps'],RESULT['gaps'][:8]
    RESULT['native_surrounding_houses']=len(houses)


def check_boundary_wall(world,player):
    records=boundary_wall_records()
    walls=[mesh_actor(world,record['mesh']) for record in records]
    assert all(actor.actor_has_tag(BOUNDARY_TAG) for actor in walls)
    for wall,record in zip(walls,records):
        x_axis=record['runs'][0][0]=='x'
        other_runs=[actor for actor in walls if actor!=wall]
        for x,y,bottom,top in record['sections']:
            e=scan(world,(x,y,top+5),(x,y,top-8),[player,*other_runs])
            require(e,[wall],f'Wall coping at X{x:g} Y{y:g}')
            if e:assert abs(e[5].z-top)<.25
            substrate=scan(world,(x,y,top),(x,y,bottom-5),[player,*walls])
            assert substrate and isinstance(substrate[9],unreal.Landscape),(wall,x,y,substrate)
            z=substrate[5].z
            assert 12<z-bottom<115 and 105<top-z<250,(wall,x,y,bottom,z,top)
            a,b=(((x,y-24,z+8),(x,y+24,z+8)) if x_axis
                 else ((x-24,y,z+8),(x+24,y,z+8)))
            require(scan(world,a,b,[player,*other_runs]),[wall],f'Wall base at X{x:g} Y{y:g}')
    for x,y in ((-2400,-3210),(-2400,6000),(6800,-3210),(6800,6000)):
        ground=scan(world,(x,y,270),(x,y,-450),[player,*walls])
        assert ground and isinstance(ground[9],unreal.Landscape)
        for dx,dy in ((-9,-9),(-9,9),(9,-9),(9,9)):
            z=ground[5].z
            require(scan(world,(x+dx,y+dy,z+270),(x+dx,y+dy,z-6),[player]),walls,
                    f'Closed corner at X{x+dx:g} Y{y+dy:g}')
    for x0,y0,x1,y1 in ((592,-3300,592,-3100),(1000,-3300,1000,-3100),
                         (6720,-350,6850,-350),(6720,1580,6850,1580)):
        assert not any(scan(world,(x0,y0,z),(x1,y1,z),[player]) for z in (55,130)),(x0,y0,x1,y1)
    assert not RESULT['gaps'],RESULT['gaps'][:12]
    RESULT['boundary_segments']=len(walls)


def check_service_road(world,player):
    expected=service_road_parts()
    installed=[mesh_actor(world,row['name']) for row in expected]
    actors=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    for row,mesh in zip(expected,installed):
        ignored=[player,*[a for a in actors if a!=mesh]]
        for x,y,z in row['probes']:
            paving=scan(world,(x,y,z+8),(x,y,z-8),ignored)
            require(paving,[mesh],f"Service road support at X{x:g} Y{y:g}")
            if paving:assert abs(paving[5].z-z)<1.2
            land=scan(world,(x,y,z+8),(x,y,z-row['depth']-10),[player,*actors])
            assert land and isinstance(land[9],unreal.Landscape)
            assert z-row['depth']<land[5].z+.2
    garage=mesh_actor(world,'SM_Mansion_GarageFloor')
    for x in range(2910,3090,15):
        surfaces=[]
        for y in (-80,-10,-.7,.7,12):
            h=scan(world,(x,y,12),(x,y,-26),[player])
            require(h,[garage,installed[0]],f'Garage driveway threshold X{x} Y{y:g}')
            if h:surfaces.append(h[5].z)
        assert len(surfaces)==5 and max(surfaces)-min(surfaces)<3
    assert not RESULT['gaps'],RESULT['gaps'][:12]
    RESULT['service_road_pieces']=len(expected)


def check_outdoor_pool(world,player):
    pool=outdoor_pool
    shell=mesh_actor(world,pool.SHELL)
    if STEP=='finishwall':
        tile=shell.static_mesh_component.get_material(0)
        assert tile.get_name()=='MI_OutdoorPoolPoolLining'
        assert unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(tile,'UseWorldXY')==0.
    deck=mesh_actor(world,'SM_Mansion_PoolDeck')
    coping=mesh_actor(world,'SM_Mansion_PoolCoping')
    water,=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
             if part_name(actor)==pool.WATER_MESH]
    assert water.get_actor_scale3d()==V(1,1,1)
    mesh=water.static_mesh_component
    assert str(mesh.get_collision_profile_name())=='NoCollision'
    assert mesh.get_material(0).get_name()=='MI_OutdoorPoolWater'
    mid,extent=water.get_actor_bounds(False)
    assert abs(mid.z+extent.z-pool.WATER)<.2
    x0,y0,x1,y1=pool.CLEAR
    for station in range(x0+14,x1-8,38):
        x=station+.9 if (station-x0)%pool.TREAD==0 else station
        for y in range(y0+14,y1-8,35):
            expected=pool.depth_at(x,y)
            f=scan(world,(x,y,-5),(x,y,-172),[player])
            require(f,[shell],f'Pool lining at X{x} Y{y}')
            if f:assert abs(f[5].z-expected)<.55,(x,y,f[5].z,expected)
            dirt=scan(world,(x,y,-10),(x,y,-194),[player,shell,deck,coping])
            assert dirt and isinstance(dirt[9],unreal.Landscape) and abs(dirt[5].z+179)<.35,(x,y,dirt)
    collars=[(-1591,y) for y in range(3330,3771,45)]+[(-212,y) for y in range(3330,3771,45)]
    collars.extend((x,y) for x in range(-1580,-213,85) for y in (3310,3790))
    for x,y in collars:
        h=scan(world,(x,y,3),(x,y,-20),[player])
        require(h,[coping],f'Pool coping surface at X{x} Y{y}')
        support=scan(world,(x,y,-18),(x,y,-44),[player,coping,deck])
        require(support,[shell],f'Pool coping support below X{x} Y{y}')
    assert not RESULT['gaps'],RESULT['gaps'][:12]
    RESULT['outdoor_pool_risers']=pool.RISERS


def check_poolhouse(world,player):
    kit={key:mesh_actor(world,row['name']) for key,row in poolhouse.parts().items()}
    parts=list(kit.values())
    providers=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
               if actor.actor_has_tag('MansionPoolHouseProviderFrame')]
    static=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    lamps=[actor for actor in static if actor.actor_has_tag('MansionRoomLamp_Y_POOLHOUSE')]
    bench=[actor for actor in static if actor.actor_has_tag('MansionPoolHouseTowelBench')]
    assert len(providers)==3
    frame,=[actor for actor in providers if part_name(actor)=='SM_PH_GalleryFrame_180']
    windows=[actor for actor in providers if part_name(actor)=='SM_PH_UpperWindow']
    assert len(windows)==2
    for actor in providers:
        component=actor.static_mesh_component
        assert actor.get_actor_scale3d()==V(1,1,1) and str(component.get_collision_profile_name())=='BlockAll'
        assert component.static_mesh.get_path_name().startswith('/Game/Assets/PolyHaven/')
    z,t=poolhouse.FLOOR,poolhouse.CEILING
    for x in range(-1840,-849,40):
        for y in (4225,4280,4360,4490,4640,4735):
            floor=scan(world,(x,y,z+4),(x,y,z-18),[player,*bench])
            require(floor,[kit['floor']],f'Pool house floor at X{x} Y{y}')
            if floor:assert abs(floor[5].z-z)<.25
            ceiling=scan(world,(x,y,t-14),(x,y,t+7),[player,*lamps])
            require(ceiling,[kit['roof']],f'Pool house ceiling at X{x} Y{y}')
            if ceiling:assert abs(ceiling[5].z-t)<.25
            land=scan(world,(x,y,z+4),(x,y,z-35),[player,*parts,*providers,*bench])
            assert land and isinstance(land[9],unreal.Landscape) and abs(land[5].z-z)<12
        for y,sign in ((4200,-1),(4765,1)):
            for h in (z+1,t-1):
                if y==4200 and h==z+1 and poolhouse.PORTAL[0]+5<x<poolhouse.PORTAL[1]-5:
                    continue
                wall=scan(world,(x,y-12*sign,h),(x,y+38*sign,h),[player,*providers])
                require(wall,[kit['shell']],f'Pool house wall join at X{x} Y{y} Z{h}')
    for x in (-1870,-830):
        ground=scan(world,(x,4104,18),(x,4104,-52),[player,*parts])
        assert ground and isinstance(ground[9],unreal.Landscape)
        for h in (ground[5].z+7,t-2):
            require(scan(world,(x-13,4104,h),(x+13,4104,h),[player]),[kit['column']],
                    f'Pool house column contact at X{x} Z{h:g}')
    for h in (z+15,z+65,z+135,z+190):
        a,b=[scan(world,(-1350,4184,h),(x,4184,h),[player]) for x in (-1450,-1250)]
        assert a and b and a[9]==frame and b[9]==frame
        assert 169.5<b[5].x-a[5].x<170.5
    if STEP=='lightcheck' or lamps:
        verify_lights(world,[player,*lamps],lamps,[kit['roof']])
    if STEP=='smallthings' or bench:
        legs=[actor for actor in bench if part_name(actor)=='SM_ChangingBenchSupport']
        seat,=[actor for actor in bench if part_name(actor)=='SM_ChangingBenchSeat']
        assert len(legs)==2 and all(actor.get_actor_scale3d()==V(1,1,1) for actor in bench)
        seat_center,seat_half=seat.get_actor_bounds(False)
        assert abs(seat_center.z-seat_half.z-z-45)<.2
        for leg in legs:
            middle,half=leg.get_actor_bounds(False)
            assert abs(middle.z-half.z-z)<.2 and abs(middle.z+half.z-z-45)<.2
            floor=scan(world,(middle.x,middle.y,z+5),(middle.x,middle.y,z-5),[player,*bench])
            require(floor,[kit['floor']],f'Pool bench support at X{middle.x:g}')
            # The native slatted seat has a gap on its centerline. Find its
            # underside and the top of the support at the same XY coordinate.
            contacts=[]
            for side in (-1,1):
                for offset in (10,14,18,22,26):
                    x,y=middle.x,middle.y+offset*side
                    top=scan(world,(x,y,z+48),(x,y,z+42),[player,seat])
                    if not top or top[9]!=leg:
                        continue
                    underside=scan(world,(x,y,z+42),(x,y,z+56),[player,*legs])
                    if underside and underside[9]==seat and abs(underside[5].z-top[5].z)<.25:
                        contacts.append(side)
                        break
            assert contacts==[-1,1],('Both sides of the slatted seat must touch each leg',middle,contacts)
    assert not RESULT['gaps'],RESULT['gaps'][:12]
    RESULT['pool_house_ceiling_cm']=t-z


def check_helipad_scene(world,player):
    deck=mesh_actor(world,'SM_Mansion_HelipadDeck')
    edge=mesh_actor(world,'SM_Mansion_HelipadEdge')
    path=mesh_actor(world,'SM_Mansion_HelipadFootpath')
    assert {deck.static_mesh_component.get_material(i).get_name() for i in range(2)}=={'MI_LandingConcrete','MI_LandingMark'}
    for x in range(4215,6010,80):
        for y in (3815,4075,4525,4695,4875,5335,5585):
            hit=scan(world,(x,y,-16),(x,y,-48),[player])
            require(hit,[deck],f'Landing slab at X{x} Y{y}')
            if hit:assert abs(hit[5].z+26)<.4
    for x,y in ((4185,3900),(4185,4410),(6015,4400),(5100,5615),(5100,3785)):
        hit=scan(world,(x,y,-17),(x,y,-48),[player,path])
        require(hit,[edge],f'Continuous landing border at X{x} Y{y}')
    for x,y in ((4205,4400),(4320,4420),(5000,4690),(5800,5390)):
        assert not scan(world,(x,y,20),(x,y,790),[player]),(x,y,'Landing headroom')
    assert not RESULT['gaps'],RESULT['gaps'][:12]
    RESULT['helipad_width_m']=18


def check_basement_handrails(world,player):
    rows=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
    wood,=[row['path'] for row in rows if row['id']=='MI_PilotOakUV']
    for flight,start,direction,base,sides in ((1,1370,1,-360,(42,184)),(2,1670,-1,-180,(215,357))):
        for side in sides:
            rail=mesh_actor(world,f'SM_Pilot_Lower_Rail_{flight}_{side}',approved_material=wood)
            x=2800-side
            for offset in range(15,291,25):
                y=start+direction*offset
                top=base+122+144*offset/300
                hit=scan(world,(x,y,top+5),(x,y,top-8),[player])
                require(hit,[rail],f'Service stair grip at X{x} Y{y}')
                if hit:assert abs(hit[5].z-top)<.18,(x,y,top,hit[5].z)
    assert not RESULT['gaps'],RESULT['gaps'][:12]
    RESULT['basement_stair_handrails']=4


def check_estate_hardscape_contacts(world,player):
    expected=[]
    for stage in ('drive','walk','helipad'):
        layout=json.loads((ROOT/f'SourceArt/MansionHardscape/{stage}.json').read_text(encoding='utf-8'))
        expected.extend(layout['parts'])
    if (ROOT/'SourceArt/MansionAnterooms/service.json').is_file():
        expected.extend(service_road_parts())
    assets={part['name']:mesh_actor(world,part['name']) for part in expected}
    sampling=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)]
    basin=next((actor for actor in sampling if part_name(actor)==outdoor_pool.SHELL),None)
    count=0
    for part in expected:
        actor=assets[part['name']]
        assert actor.get_actor_scale3d()==V(1,1,1)
        other=[item for item in sampling if item!=actor]
        for x,y,z in part['probes']:
            paving=scan(world,(x,y,z+8),(x,y,z-8),[player,*other])
            require(paving,[actor],f"{part['name']} surface at {x:g}, {y:g}")
            if paving:assert abs(paving[5].z-z)<1.5
            ground=scan(world,(x,y,z+10),(x,y,z-part['depth']-7),[player,*sampling])
            if basin and 'Pool' in part['name'] and (not ground or z-part['depth']>ground[5].z):
                # A retained pool wall is the ground-bearing support for this
                # part of the coping and deck above the covered excavation.
                support=scan(world,(x,y,z+10),(x,y,z-part['depth']-7),
                             [player,*[item for item in sampling if item!=basin]])
                assert support and support[9]==basin,(part['name'],x,y,'Pool deck has no bearing')
                assert z-part['depth']-support[5].z<.3,(part['name'],x,y,'Pool deck gap')
                count+=1
                continue
            assert ground and isinstance(ground[9],unreal.Landscape),(part['name'],x,y)
            gap=z-part['depth']-ground[5].z
            assert gap<0,(part['name'],x,y,gap)
            count+=1
    RESULT['paving_contacts']=count
    RESULT['paving_pieces']=len(expected)
    assert not RESULT['gaps'],RESULT['gaps'][:15]


def verify_tabletop_prop(world,player,table,props,receipt):
    record=json.loads((ROOT/'AI'/receipt).read_text(encoding='utf-8'))
    actor,=props
    verify_native_group(props,record)
    center,half=actor.get_actor_bounds(False)
    base=center.z-half.z
    deck,deck_half=table.get_actor_bounds(False)
    assert abs(base-deck.z-deck_half.z)<.15
    assert abs(center.x-deck.x)+half.x<deck_half.x-4
    assert abs(center.y-deck.y)+half.y<deck_half.y-4
    for dx,dy in ((-4,0),(4,0),(0,-4),(0,4)):
        hit=scan(world,(center.x+dx,center.y+dy,base+3),(center.x+dx,center.y+dy,base-3),[player,actor])
        require(hit,[table],'Tabletop supports the prop')
        if hit:assert abs(hit[5].z-base)<.25
    RESULT['supported_tabletop_props']=len(props)


def verify_dining_furniture(world,player,slab,actors,tabletop):
    x,y,z=DINING_TABLE_SITE
    table,=[actor for actor in actors if part_name(actor)==DINING_TABLE_MESH]
    assert mesh_actor(world,DINING_TABLE_MESH)==table and table.get_actor_location()==V(x,y,z)
    center,half=table.get_actor_bounds(False)
    assert abs(center.z+half.z-z-76)<.15 and abs(center.z-half.z-z)<.15
    assert abs(half.x-52)<.1 and abs(half.y-145)<.1
    for dx in (-37,37):
        for dy in (-88,88):
            foot=scan(world,(x+dx,y+dy,z-1),(x+dx,y+dy,z+4),[player,slab])
            require(foot,[table],'Dining table foot')
            if foot:assert abs(foot[5].z-z)<.25
            support=scan(world,(x+dx,y+dy,z+5),(x+dx,y+dy,z-3),[player,*actors])
            require(support,[slab],'Dining slab under the table foot')
            if support:assert abs(support[5].z-z)<.25
    records=json.loads((ROOT/'AI/dining_chair_layout.json').read_text(encoding='utf-8'))
    assert len(actors)==len(records)+1==7
    for record in records:
        chair,=[actor for actor in actors if actor.actor_has_tag('GalleryGroup_'+record['group'])]
        verify_native_group([chair],record)
        center,extent=chair.get_actor_bounds(False)
        assert abs(center.z-extent.z-z)<.15
        if center.x<x:assert center.x-extent.x-1610>94
        for ax,ay,_,bx,by,_ in dining_piers('east')['pieces']:
            clearance=max(ax-(center.x+extent.x),center.x-extent.x-bx,
                          ay-(center.y+extent.y),center.y-extent.y-by)
            assert clearance>4,(record['group'],'Furniture overlaps a structural support',clearance)
        assert abs(chair.get_actor_rotation().yaw-(-90 if center.x<x else 90))<.1
        for dx in (-1,1):
            for dy in (-1,1):
                footprint=[(center.x+dx*px,center.y+dy*py)
                           for px in range(6,int(extent.x)+1,2) for py in range(6,int(extent.y)+1,2)]
                contacts=[(xx,yy) for xx,yy in footprint
                          if (hit:=scan(world,(xx,yy,z-.9),(xx,yy,z+1.5),[player,slab])) and hit[9]==chair]
                assert contacts,(record['group'],'Missing chair foot',dx,dy)
                xx,yy=contacts[0]
                support=scan(world,(xx,yy,z+5),(xx,yy,z-3),[player,*actors])
                require(support,[slab],'Dining slab under the chair foot')
                if support:assert abs(support[5].z-z)<.25
    if tabletop or STEP=='smallthings':
        verify_tabletop_prop(world,player,table,tabletop,'dining_tabletop_layout.json')
    RESULT['dining_seats']=len(records)


def verify_kitchen_island(world,player,slab,actors):
    x,y,z=KITCHEN_ISLAND_SITE
    trim,=[actor for actor in actors if part_name(actor)==KITCHEN_ISLAND_TRIM]
    assert mesh_actor(world,KITCHEN_ISLAND_TRIM)==trim and trim.get_actor_location()==V(x,y,z)
    center,half=trim.get_actor_bounds(False)
    assert abs(center.z+half.z-z-93)<.15 and abs(center.z-half.z-z)<.15
    assert abs(half.x-126)<.1 and abs(half.y-55.5)<.1
    assert 2800-(center.y+half.y)>160 and center.y-half.y-2310>190
    for dx in (-108,108):
        for dy in (-38,38):
            contact=scan(world,(x+dx,y+dy,z-1),(x+dx,y+dy,z+4),[player,slab])
            require(contact,[trim],'Island plinth reaches the floor')
            if contact:assert abs(contact[5].z-z)<.15
            floor=scan(world,(x+dx,y+dy,z+4),(x+dx,y+dy,z-4),[player,*actors])
            require(floor,[slab],'Slab supports the island plinth')
            if floor:assert abs(floor[5].z-z)<.25
    records=json.loads((ROOT/'AI/show_kitchen_island_layout.json').read_text(encoding='utf-8'))
    assert len(records)==2 and len(actors)==7
    foot_clearances=[]
    for record,sign in zip(records,(1,-1)):
        cabinets=[actor for actor in actors if actor.actor_has_tag('GalleryGroup_'+record['group'])]
        verify_native_group(cabinets,record)
        body,=[actor for actor in cabinets if part_name(actor)==CLOSED_CUPBOARD_IDS[0]]
        doors=[actor for actor in cabinets if actor!=body]
        origin=body.get_actor_location()
        for dx in (-111.5,0,111.5):
            for dy in (-11.5,11.5):
                xx,yy=origin.x+dx,origin.y+dy
                foot_points=[(xx+u,yy+v) for u in (-1,0,1) for v in (-1,0,1)]
                hits=[hit for a,b in foot_points
                      if (hit:=scan(world,(a,b,z+18),(a,b,z+23),[player,trim])) and hit[9]==body]
                assert hits,(record['group'],'Island cupboard foot is missing',xx,yy)
                clearance=min(hit[5].z for hit in hits)-z-19
                assert -.2<clearance<.8,(record['group'],'Island cupboard foot height',xx,yy,clearance)
                foot_clearances.append(clearance)
                support=scan(world,(xx,yy,z+24),(xx,yy,z+16),[player,*cabinets])
                require(support,[trim],'Inset plinth supports the cupboard')
                if support:assert abs(support[5].z-z-19)<.2
        for dx in (-46,46):
            require(scan(world,(x+dx,y+75*sign,z+55),(x+dx,y+2*sign,z+55),[player]),
                    doors,'Island cupboard doors face their aisle')
            support=scan(world,(x+dx,y+26*sign,z+100),(x+dx,y+26*sign,z+84),[player,trim])
            require(support,[body],'Cupboard top supports the stone worktop')
            if support:assert abs(support[5].z-z-87)<.2
    RESULT['kitchen_island_parts']=len(actors)
    RESULT['kitchen_island_largest_foot_clearance_cm']=max(foot_clearances)


def verify_guest_dress_storage(world,player,slabs,storage,linen):
    records=json.loads(dress_storage_receipt().read_text(encoding='utf-8'))
    cupboard,shelf_record=records
    cabinet=[actor for actor in storage if actor.actor_has_tag('GalleryGroup_'+cupboard['group'])]
    shelf,=[actor for actor in storage if actor.actor_has_tag('GalleryGroup_'+shelf_record['group'])]
    verify_native_group(cabinet,cupboard)
    verify_native_group([shelf],shelf_record)
    _,_,_,_,minimum_aisle,west_face,east_face=DRESS_STORAGE_ROOMS[ROOM]
    aisle=cupboard['minimum_cm'][0]-shelf_record['maximum_cm'][0]
    assert aisle>minimum_aisle and cupboard['maximum_cm'][0]<east_face and shelf_record['minimum_cm'][0]>west_face
    z=DESCRIPTION['floor']
    body,=[actor for actor in cabinet if part_name(actor)==CLOSED_CUPBOARD_IDS[0]]
    doors=[actor for actor in cabinet if actor!=body]
    relative_cabinet_feet=[(dx,dy) for dx in (-11.5,11.5) for dy in (-111.5,0,111.5)]
    relative_shelf_feet=[(dx,dy) for dx in (-18.2,18.2) for dy in (-52.5,52.5)]
    for actor,feet in ((body,relative_cabinet_feet),(shelf,relative_shelf_feet)):
        origin=actor.get_actor_location()
        for dx,dy in feet:
            x,y=origin.x+dx,origin.y+dy
            foot=scan(world,(x,y,z-1.5),(x,y,z+4),[player,*slabs])
            require(foot,[actor],'Dressing furniture feet meet the floor')
            if foot:assert abs(foot[5].z-z)<1.
            floor=scan(world,(x,y,z+4),(x,y,z-3),[player,*storage])
            require(floor,slabs,'Dressing floor supports the furniture')
            if floor:assert abs(floor[5].z-z)<.25
    for offset in (-50,50):
        y=cupboard['origin_cm'][1]+offset
        require(scan(world,(cupboard['minimum_cm'][0]-21,y,z+41),(cupboard['maximum_cm'][0],y,z+41),[player]),doors,
                'Dressing cupboard opens toward the aisle')
    if linen or STEP=='smallthings':
        assert len(linen)==len(dress_linen_sites())
        for index,(x,y,z) in enumerate(dress_linen_sites(),1):
            stack,=[actor for actor in linen if actor.actor_has_tag(f'{dress_tag(GUEST_DRESS_LINEN_TAG)}_{index}')]
            assert stack.get_actor_scale3d()==V(1,1,1)
            assert str(stack.static_mesh_component.get_collision_profile_name())=='BlockAll'
            for dx in (-9,9):
                support=scan(world,(x+dx,y,z+2),(x+dx,y,z-2),[player,*linen])
                require(support,[shelf],'Guest dressing linen rests on a shelf')
                if support:assert abs(support[5].z-z)<.3
    RESULT['guest_dressing_fittings']={'storage_parts':len(storage),'folded_linen':len(linen),'aisle_cm':aisle}


def verify_dressing_rail(world,player,walls,actors):
    rail,=actors
    _,_,station,wall,sign=DRESS_RAILS[ROOM]
    z=DESCRIPTION['floor']+174
    assert rail.get_actor_scale3d()==V(1,1,1) and rail.get_actor_location()==V(station,wall,z)
    component=rail.static_mesh_component
    assert str(component.get_collision_profile_name())=='BlockAll'
    assert all(component.get_material(i).get_path_name().startswith('/Game/Assets/PolyHaven/')
               for i in range(component.get_num_materials()))
    center,extent=rail.get_actor_bounds(False)
    depth=(center.y-wall)*sign
    assert 112.5<extent.x*2<112.8 and abs(depth-extent.y+.2)<.1
    assert 32<depth+extent.y<33.1
    for x in (station-50,station+50):
        for height in (z-2,z+2):
            first,second=(x,wall+5*sign,height),(x,wall-3*sign,height)
            require(scan(world,first,second,[player,rail]),walls,'Rail support is backed by the fitted wall')
            require(scan(world,first,second,[player,*walls]),[rail],'Mounting flange fits against the wall')
    for x in range(station-40,station+41,20):
        require(scan(world,(x,wall+40*sign,z),(x,wall+20*sign,z),[player]),[rail],
                'The rail has collision along its hanging span')
    RESULT['dressing_rail']=True


def verify_coat_room(world,player,slab,furniture,baskets):
    cupboard,seat=json.loads((ROOT/'AI/coat_room_furniture_layout.json').read_text(encoding='utf-8'))
    body,=[a for a in furniture if part_name(a)==CLOSED_CUPBOARD_IDS[0]]
    stool,=[a for a in furniture if a.actor_has_tag('GalleryGroup_'+seat['group'])]
    verify_native_group([a for a in furniture if a!=stool],cupboard)
    verify_native_group([stool],seat)
    for actor,feet in ((body,[(x,y) for x in (-111.5,0,111.5) for y in (-11.5,11.5)]),
                       (stool,[(-20,-25),(20,-25),(-15.7,25.5),(16.2,25.5)])):
        origin=actor.get_actor_location()
        p,h=actor.get_actor_bounds(False)
        assert abs(p.z-h.z)<.15
        for dx,dy in feet:
            x,y=origin.x+dx,origin.y+dy
            foot=scan(world,(x,y,-1.5),(x,y,4),[player,slab])
            require(foot,[actor],'Coat room furniture foot contact')
            if foot:assert abs(foot[5].z)<1.
            floor=scan(world,(x,y,4),(x,y,-3),[player,*furniture])
            require(floor,[slab],'Coat room floor below furniture')
            if floor:assert abs(floor[5].z)<.25
    assert cupboard['maximum_cm'][1]<=766.1 and seat['minimum_cm'][1]>796
    if baskets or STEP=='smallthings':
        record=json.loads((ROOT/'AI/coat_room_basket_layout.json').read_text(encoding='utf-8'))
        verify_native_group(baskets,record)
        basket,=baskets
        p,h=basket.get_actor_bounds(False)
        base=p.z-h.z
        for dx in (-9,9):
            for dy in (-5,5):
                x,y=p.x+dx,p.y+dy
                hit=scan(world,(x,y,base+2),(x,y,base-3),[player,basket])
                require(hit,[body],'Coat room basket rests on cupboard')
                if hit:assert abs(hit[5].z-base)<.25
    RESULT['coat_room_furnishings']=len(furniture)+len(baskets)


def verify_south_windows(world,player,south,windows,jambs):
    cuts=PARTS['south']['cuts']
    assert len(cuts)==len(windows)==len(jambs)==SOUTH_GLAZING[ROOM][2]
    for x0,_,z0,x1,_,z1 in cuts:
        x=(x0+x1)*.5
        window,=[actor for actor in windows if abs(actor.get_actor_bounds(False)[0].x-x)<.1]
        p,h=window.get_actor_bounds(False)
        assert abs(p.y+17.5)<.1 and abs(p.z-(z0+z1)*.5)<.1
        assert abs(h.x-106)<.1 and abs(h.z-115)<.1
        assert window.get_actor_scale3d()==V(1,1,1)
        component=window.static_mesh_component
        assert component.static_mesh.get_path_name().split('.')[0]==SKYLIGHT_MESH
        assert str(component.get_collision_profile_name())=='BlockAll'
        assert any(component.get_material(i).get_name()=='M_PilotClearGlass' for i in range(component.get_num_materials()))
        casing,=[actor for actor in jambs if abs(actor.get_actor_location().x-x)<.1]
        assert part_name(casing)==LIBRARY_JAMB_NAME and casing.get_actor_scale3d()==V(1,1,1)
        assert str(casing.static_mesh_component.get_collision_profile_name())=='BlockAll'
        for xx in (x0-2,x1+2):
            for z in (z0+8,(z0+z1)*.5,z1-8):
                require(scan(world,(xx,5,z),(xx,-6,z),[player]),[casing],'Oak casing covers the jamb seam')
        middle=(z0+z1)*.5
        require(scan(world,(x,25,middle),(x,-45,middle),[player,casing]),[window],'South pane blocks the clear center')
        for xx in (x0+2,*range(math.ceil(x0+18),math.floor(x1-17),23),x1-2):
            for z in (z0+2,*range(z0+18,z1-17,22),z1-2):
                require(scan(world,(xx,24,z),(xx,-44,z),[player]),[window,casing],'Library window blocks its fitted opening')
        for xx,direction in ((x0,1),(x1,-1)):
            for z in range(z0+3,z1-2,11):
                near=xx+direction*.25
                require(scan(world,(near,24,z),(near,-44,z),[player]),[window,casing,*south],'Library jamb has no daylight slit')
                require(scan(world,(near+direction*8,24,z),(near-direction*8,-44,z),[player]),
                        [window,casing,*south],'Library jamb is closed at an angle')
    if len(cuts)==2:
        pier=(cuts[0][3]+cuts[1][0])*.5
        bottom,top=cuts[0][2],cuts[0][5]
        for x in (pier-17,pier,pier+17):
            for z in range(bottom+14,top-20,24):
                require(scan(world,(x,20,z),(x,-45,z),[player,*windows]),south,
                        'Center pier connects below and above the windows')
    RESULT['library_windows' if ROOM=='LIB' else f'suite_{ROOM[0].lower()}_windows']=len(windows)


def verify_west_windows(world,player,walls,windows,casings,shade):
    cuts=PARTS['west']['cuts']
    # Check the glazing itself independently of the separately tested blind.
    aim=[player,*shade]
    window_tag,casing_tag,count=WEST_GLAZING[ROOM]
    assert len(cuts)==len(windows)==len(casings)==count
    for index,opening in enumerate(cuts,1):
        _,a,b,_,c,d=opening
        y=(a+c)*.5
        z=(b+d)*.5
        window,=[actor for actor in windows if actor.actor_has_tag(f'{window_tag}_{index}')]
        casing,=[actor for actor in casings if actor.actor_has_tag(f'{casing_tag}_{index}')]
        point,bounds=window.get_actor_bounds(False)
        assert abs(point.x-WEST_WINDOW_CENTER_X)<.1 and abs(point.y-y)<.1 and abs(point.z-z)<.1
        assert abs(bounds.y-106)<.1 and abs(bounds.z-115)<.1
        assert point.x+bounds.x<10
        for item in (window,casing):
            assert item.get_actor_scale3d()==V(1,1,1)
            assert str(item.static_mesh_component.get_collision_profile_name())=='BlockAll'
        mesh=window.static_mesh_component
        assert mesh.static_mesh.get_path_name().split('.')[0]==SKYLIGHT_MESH
        assert any(mesh.get_material(i).get_name()=='M_PilotClearGlass' for i in range(mesh.get_num_materials()))
        assert part_name(casing)==LIBRARY_JAMB_NAME
        for station in (a-2,c+2):
            for height in (b+10,z,d-10):
                require(scan(world,(19,station,height),(7,station,height),aim),[casing],
                        f'West window {index} casing covers the side reveal')
        require(scan(world,(37,y,z),(-45,y,z),[*aim,casing]),[window],'West window center glass blocks')
        for station in (a+.25,*range(a+16,c-12,22),c-.25):
            for height in (b+2,*range(b+19,d-12,22),d-2):
                require(scan(world,(38,station,height),(-45,station,height),aim),
                        [window,casing,*walls],f'West window {index} fitted closure')
        for station,sign in ((a+.25,1),(c-.25,-1)):
            for height in range(b+6,d-6,13):
                require(scan(world,(32,station+sign*8,height),(-40,station-sign*8,height),aim),
                        [window,casing,*walls],f'West window {index} angled jamb')
    if count==2:
        pier=(cuts[0][4]+cuts[1][1])*.5
        floor=DESCRIPTION['floor']
        for y in (pier-10,pier,pier+10):
            for z in range(floor+50,floor+300,25):
                require(scan(world,(27,y,z),(-43,y,z),[*aim,*windows,*casings]),walls,'Guest window pier is solid')
    RESULT[f'{ROOM.lower()}_windows_checked']=len(windows)


def verify_north_windows(world,player,walls,windows,casings):
    openings=[cut for cut in PARTS['north']['cuts'] if cut[2]>0]
    window_tag,casing_tag,planned=NORTH_GLAZING[ROOM]
    count=sum(c-a==190 for a,_,_,c,_,_ in openings)
    assert len(openings)==planned and len(windows)==len(casings)==count
    if STEP=='glazingeast':assert count==planned
    y=DESCRIPTION['room'][3]
    for index,(a,_,b,c,_,d) in enumerate(openings,1):
        if c-a!=190:continue
        window,=[actor for actor in windows if actor.actor_has_tag(f'{window_tag}_{index}')]
        casing,=[actor for actor in casings if actor.actor_has_tag(f'{casing_tag}_{index}')]
        mid,height=(a+c)*.5,(b+d)*.5
        center,extent=window.get_actor_bounds(False)
        assert abs(center.x-mid)<.1 and abs(center.y-y-20.1)<.1 and abs(center.z-height)<.1
        assert abs(extent.x-106)<.1 and abs(extent.z-115)<.1 and center.y-extent.y>y
        for actor in (window,casing):
            assert actor.get_actor_scale3d()==V(1,1,1)
            assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
        assert window.static_mesh_component.static_mesh.get_path_name().split('.')[0]==SKYLIGHT_MESH
        require(scan(world,(mid,y-25,height),(mid,y+48,height),[player,casing]),[window],
                f'North window {index} center glass blocks')
        for station in (a-2,c+2):
            for z in (b+10,height,d-10):
                require(scan(world,(station,y-9,z),(station,y+3,z),[player]),[casing],
                        f'North window {index} casing covers the reveal')
        for x in (a+.25,*range(math.ceil(a+16),math.floor(c-12),22),c-.25):
            for z in (b+2,*range(b+19,d-12,22),d-2):
                require(scan(world,(x,y-28,z),(x,y+55,z),[player]),
                        [window,casing,*walls],f'North window {index} closes at X{x} Z{z}')
        for station,sign in ((a+.25,1),(c-.25,-1)):
            for z in range(b+6,d-6,13):
                require(scan(world,(station+sign*8,y-22,z),(station-sign*8,y+48,z),[player]),
                        [window,casing,*walls],f'North window {index} angled jamb')
    if ROOM=='MASTER':
        pier=(openings[0][3]+openings[1][0])*.5
        floor=DESCRIPTION['floor']
        for x in (pier-12,pier,pier+12):
            for z in range(floor+60,floor+300,25):
                require(scan(world,(x,y-20,z),(x,y+45,z),[player,*windows,*casings]),walls,
                        'Master bedroom window pier is solid')
    RESULT[f'{ROOM.lower()}_windows_checked']=len(windows)


def verify_sleeping_bed(world,player,slabs,bed,pillows,site):
    assert part_name(bed)==GUEST_BED_MESH and bed.get_actor_scale3d()==V(1,1,1)
    component=bed.static_mesh_component
    assert str(component.get_collision_profile_name())=='BlockAll'
    assert all(component.get_material(index).get_path_name().startswith('/Game/Assets/PolyHaven/')
               for index in range(component.get_num_materials()))
    assert bed.get_actor_location()==V(*site) and abs(bed.get_actor_rotation().yaw+90)<.1
    origin_x,origin_y,z=site
    center,half=bed.get_actor_bounds(False)
    assert 100<center.z+half.z-z<116 and abs(center.z-half.z-z)<.25
    assert origin_x-110<center.x-half.x<origin_x-99 and center.x+half.x<=origin_x+110
    assert abs(half.y-91)<.4
    for dx in (-82,82):
        for dy in (-64,64):
            x,y=origin_x+dx,origin_y+dy
            hit=scan(world,(x,y,z-1.5),(x,y,z+4),[player,*slabs])
            require(hit,[bed],'Guest bed feet reach the slab')
            if hit:assert abs(hit[5].z-z)<.25
            hit=scan(world,(x,y,z+4),(x,y,z-6),[player,bed])
            require(hit,slabs,'Guest bed floor support')
    for dx,dy in ((-70,-55),(-10,0),(46,44)):
        x,y=origin_x+dx,origin_y+dy
        hit=scan(world,(x,y,z+70),(x,y,z+43),[player,*pillows])
        require(hit,[bed],'Guest double bed upper textile is solid')
        if hit:assert 55<hit[5].z-z<60
    RESULT[f'{ROOM.lower()}_bed_checked']=True


def verify_guest_bedside(world,player,slabs,actors,receipt):
    records=json.loads((ROOT/'AI'/receipt).read_text(encoding='utf-8'))
    table,=[actor for actor in actors if actor.actor_has_tag('GalleryGroup_BedroomSideTable')]
    notebook,=[actor for actor in actors if actor.actor_has_tag('GalleryGroup_BedroomNotebook')]
    verify_native_group([table],records[0])
    verify_native_group([notebook],records[1])
    x,y,_=records[0]['origin_cm']
    z=DESCRIPTION['floor']
    if ROOM=='GUEST':
        assert 700<records[0]['minimum_cm'][0] and records[0]['maximum_cm'][0]<772
        assert records[0]['minimum_cm'][1]>1885
    else:
        (_,bed_y,_),_,_,(table_x,table_y),_=UPSTAIRS_BEDS[ROOM]
        assert abs(x-table_x)<.2 and abs(y-table_y)<.2
        x0,y0,x1,y1=DESCRIPTION['room']
        left,near,_=records[0]['minimum_cm']
        right,far,_=records[0]['maximum_cm']
        assert x0+10<left<right<x1-10 and y0+10<near<far<y1-10
        assert far+.5<bed_y-91 or near-.5>bed_y+91
    for dx in (-25.33,25.33):
        for dy in (-20.35,20.35):
            foot=scan(world,(x+dx,y+dy,z-1.8),(x+dx,y+dy,z+4),[player,*slabs])
            require(foot,[table],'Guest side table foot contact')
            if foot:assert abs(foot[5].z-z)<.25
            contact=scan(world,(x+dx,y+dy,z+4),(x+dx,y+dy,z-4),[player,*actors])
            require(contact,slabs,'Guest side table rests on the existing slab')
    center,extent=notebook.get_actor_bounds(False)
    base=center.z-extent.z
    for dx,dy in ((-5,-5),(5,-5),(-5,5),(5,5)):
        u,v=center.x+dx,center.y+dy
        hit=scan(world,(u,v,base+2),(u,v,base-4),[player,notebook])
        require(hit,[table],'Guest notebook rests on the side table')
        if hit:assert abs(hit[5].z-base)<.3
    RESULT[f'{ROOM.lower()}_bedside_items']=len(actors)


def verify_guest_pillows(world,player,beds,actors):
    bed,=beds
    pillow,=actors
    (bx,by,_),_,receipt=BED_PILLOWS[ROOM]
    record=json.loads((ROOT/'AI'/receipt).read_text(encoding='utf-8'))
    verify_native_group(actors,record)
    if ROOM in UPSTAIRS_BEDS:
        material=pillow.static_mesh_component.get_material(0)
        assert material.get_name()==f'MI_{ROOMS[ROOM][0]}PillowCloth'
        assert material.get_editor_property('parent').get_name()=='M_Surface_Master'
    assert record['minimum_cm'][0]>bx+28 and record['maximum_cm'][0]<bx+79
    assert record['minimum_cm'][1]>by-49 and record['maximum_cm'][1]<by+51
    z=record['minimum_cm'][2]
    contact=[]
    for lo,hi in ((by-44,by-3),(by+2,by+45)):
        offsets=[]
        for x in range(bx+35,bx+71,3):
            for y in range(lo,hi,4):
                lower=scan(world,(x,y,z-3),(x,y,z+3),[player,bed])
                if lower is None or lower[9]!=pillow or lower[5].z>z+1.15:
                    continue
                surface=scan(world,(x,y,z+3),(x,y,z-4),[player,pillow])
                assert surface and surface[9]==bed
                difference=lower[5].z-surface[5].z
                if -2.<difference<1.:
                    offsets.append(round(difference*10,2))
        assert len(offsets)>=3,('Each pillow must reach the duvet at three sampled places',lo,offsets)
        contact.append(len(offsets))
    RESULT['guest_pillow_contacts']=contact


def verify_library_seating(world,player,slabs,actors):
    _,receipt,_,_,boundary=READING_ROOMS[ROOM]
    records=json.loads((ROOT/'AI'/receipt).read_text(encoding='utf-8'))
    assert len(records)==len(actors)==3
    z=DESCRIPTION['floor']
    for record in records:
        actor,=[item for item in actors if item.actor_has_tag('GalleryGroup_'+record['group'])]
        verify_native_group([actor],record)
        p,h=actor.get_actor_bounds(False)
        assert abs(p.z-h.z-z)<.15 and p.y+h.y<boundary
        origin=actor.get_actor_location()
        radians=math.radians(record['yaw'])
        cosine,sine=math.cos(radians),math.sin(radians)
        feet=((0,-59),(0,59),(-28,-51),(28,51)) if part_name(actor)=='modern_coffee_table_01_1k' else (
            (-37,39),(38,39),(-32.5,-54),(33,-54))
        for dx,dy in feet:
            x=origin.x+dx*cosine-dy*sine
            y=origin.y+dx*sine+dy*cosine
            foot=scan(world,(x,y,z-1.5),(x,y,z+4),[player,*slabs])
            require(foot,[actor],'Reading furniture base reaches the floor')
            if foot:assert abs(foot[5].z-z)<1.
            floor=scan(world,(x,y,z+4),(x,y,z-3),[player,*actors])
            require(floor,slabs,'Room floor under reading furniture')
            if floor:assert abs(floor[5].z-z)<.25
    RESULT['library_reading_furniture' if ROOM=='LIB' else 'suite_b_reading_furniture']=len(actors)


def verify_library(world,player,slab,shelves,books):
    placements=json.loads((ROOT/'AI/library_shelves_layout.json').read_text(encoding='utf-8'))
    assert len(shelves)==len(placements)==3
    stock=json.loads((ROOT/'AI/library_books_layout.json').read_text(encoding='utf-8')) if books or STEP=='smallthings' else []
    assert len(books)==len(stock)
    for index,record in enumerate(placements):
        shelf,=[a for a in shelves if a.actor_has_tag('GalleryGroup_'+record['group'])]
        verify_native_group([shelf],record)
        p,h=shelf.get_actor_bounds(False)
        assert abs(p.z-h.z)<.15 and p.x+h.x<2388
        for dx in (-18.2,18.2):
            for dy in (-52.5,52.5):
                x,y=p.x+dx,p.y+dy
                foot=scan(world,(x,y,-1.2),(x,y,3),[player,slab])
                require(foot,[shelf],'Library shelf leg contact')
                if foot:assert abs(foot[5].z)<1.
                floor=scan(world,(x,y,4),(x,y,-3),[player,*shelves])
                require(floor,[slab],'Library floor beneath a shelf leg')
                if floor:assert abs(floor[5].z)<.25
        if stock:
            item=stock[index]
            book,=[a for a in books if a.actor_has_tag('GalleryGroup_'+item['group'])]
            verify_native_group([book],item)
            center,half=book.get_actor_bounds(False)
            base=center.z-half.z
            assert item['support']==record['group'] and min(abs(base-z) for z in (79.014,116.508))<.3
            for dy in (-9,9):
                x,y=center.x,center.y+dy
                hit=scan(world,(x,y,base+2),(x,y,base-3),[player,*books])
                require(hit,[shelf],'Library book group rests flat inside its cubby')
                if hit:assert abs(hit[5].z-base)<.25
                above=scan(world,(x,y,base+1),(x,y,center.z+half.z+.5),[player,*books])
                assert not above,('Book intersects its shelf above',item['group'])
    RESULT['library_shelves']=len(shelves)
    RESULT['library_book_groups']=len(books)


def verify_staff_cupboard(world,player,slab,parts):
    assert len(parts)==3 and {part_name(actor) for actor in parts}==set(CLOSED_CUPBOARD_IDS)
    layout=json.loads((ROOT/'AI/staff_cupboard_layout.json').read_text(encoding='utf-8'))
    verify_native_group(parts,layout)
    body,=[actor for actor in parts if part_name(actor)==CLOSED_CUPBOARD_IDS[0]]
    p,h=body.get_actor_bounds(False)
    z=DESCRIPTION['floor']
    assert abs(p.z-h.z-z)<.15 and abs(p.y-h.y-414)<.15
    assert p.y+h.y+2*42<551,('Cupboard intrudes into rear aisle',p,h)
    origin=body.get_actor_location()
    measured=[]
    for dx in (-111.5,0,111.5):
        for dy in (-11.5,11.5):
            x,y=origin.x+dx,origin.y+dy
            foot=scan(world,(x,y,z-1.5),(x,y,z+4),[player,slab])
            require(foot,[body],'Staff cupboard leg reaches the floor')
            if foot:
                assert abs(foot[5].z-z)<1.,('Cupboard leg contact differs at',x,y,foot[5].z,z)
                measured.append(round((foot[5].z-z)*10,2))
            hit=scan(world,(x,y,z+4),(x,y,z-4),[player,*parts])
            require(hit,[slab],'Staff cupboard floor contact')
            if hit:assert abs(hit[5].z-z)<.2
    for x in (p.x-70,p.x+70):
        hit=scan(world,(x,p.y+h.y+15,z+45),(x,p.y,z+45),[player])
        require(hit,[a for a in parts if a!=body],'Staff cupboard doors face the aisle')
    RESULT['staff_cupboard_parts']=len(parts)
    RESULT['staff_cupboard_contact_delta_mm']=measured


def verify_staff_lockers(world,player,slab,parts):
    layout=json.loads((ROOT/'AI/staff_lockers_layout.json').read_text(encoding='utf-8'))
    verify_native_group(parts,layout)
    body,=[actor for actor in parts if part_name(actor)==CLOSED_CUPBOARD_IDS[0]]
    p,h=body.get_actor_bounds(False)
    z=DESCRIPTION['floor']
    assert abs(p.x-STAFF_LOCKERS_SITE[0])<.2 and abs(p.y+h.y-STAFF_LOCKERS_SITE[1])<.2
    assert abs(p.z-h.z-z)<.15 and p.x+h.x<3335
    origin=body.get_actor_location()
    for dx in (-111.5,0,111.5):
        for dy in (-11.5,11.5):
            x,y=origin.x+dx,origin.y+dy
            foot=scan(world,(x,y,z-1.5),(x,y,z+4),[player,slab])
            require(foot,[body],'Locker cabinet foot reaches the floor')
            if foot:assert abs(foot[5].z-z)<1.0
            support=scan(world,(x,y,z+4),(x,y,z-4),[player,*parts])
            require(support,[slab],'Locker slab beneath cabinet foot')
            if support:assert abs(support[5].z-z)<.2
    for x in (p.x-65,p.x+65):
        hit=scan(world,(x,p.y-h.y-16,z+45),(x,p.y,z+45),[player])
        require(hit,[part for part in parts if part!=body],'Locker doors face the walking lane')
    RESULT['staff_lockers_supported_feet']=6


def verify_staff_seats(world,player,slab,seating):
    records=json.loads((ROOT/'AI/staff_seating_layout.json').read_text(encoding='utf-8'))
    assert len(seating)==len(records)==3
    z=DESCRIPTION['floor']
    for record in records:
        actor,=[item for item in seating if item.actor_has_tag('GalleryGroup_'+record['group'])]
        component=actor.static_mesh_component
        assert component.static_mesh.get_path_name()==record['paths'][0]
        assert str(component.get_collision_profile_name())=='BlockAll'
        scale=actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        center,extent=actor.get_actor_bounds(False)
        assert abs(center.z-extent.z-z)<.15
        assert center.x-extent.x>2310 and center.x+extent.x<2670
        assert center.y-extent.y>530 and center.y+extent.y<935
        for x in (center.x-extent.x+5,center.x+extent.x-5):
            for y in (center.y-extent.y+5,center.y+extent.y-5):
                hit=scan(world,(x,y,z+5),(x,y,z-10),[player,*seating])
                require(hit,[slab],f'{record["group"]} floor contact')
                if hit:assert abs(hit[5].z-z)<.25
    table,south,north=records
    assert table['minimum_cm'][1]-south['maximum_cm'][1]>=13.9
    assert north['minimum_cm'][1]-table['maximum_cm'][1]>=13.9
    RESULT['approved_furniture']=len(seating)


def verify_staff_tabletop(world,player,seating,details):
    records=json.loads((ROOT/'AI/staff_tabletop_layout.json').read_text(encoding='utf-8'))
    table,=[actor for actor in seating if actor.actor_has_tag('GalleryGroup_StaffBreakTable')]
    center,half=table.get_actor_bounds(False)
    top=center.z+half.z
    assert len(details)==len(records)==2
    for record in records:
        actor,=[item for item in details if item.actor_has_tag('GalleryGroup_'+record['group'])]
        component=actor.static_mesh_component
        assert component.static_mesh.get_path_name()==record['paths'][0] and record['license']=='CC0-1.0'
        assert str(component.get_collision_profile_name())=='BlockAll'
        scale=actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        point,extent=actor.get_actor_bounds(False)
        assert abs(point.z-extent.z-top)<.1
        assert abs(point.x-center.x)+extent.x<half.x-3
        assert abs(point.y-center.y)+extent.y<half.y-3
        for x in (point.x-extent.x*.8,point.x,point.x+extent.x*.8):
            for y in (point.y-extent.y*.8,point.y+extent.y*.8):
                hit=scan(world,(x,y,top+2),(x,y,top-3),[player,*details])
                require(hit,[table],f'{record["group"]} support contact')
                if hit:assert abs(hit[5].z-top)<1
    mugs,notebook=records
    assert notebook['minimum_cm'][0]-mugs['maximum_cm'][0]>3
    RESULT['staff_details']=len(details)


def verify_media_equipment(world,player,slab,equipment):
    shelves,console=json.loads((ROOT/'AI/media_equipment_layout.json').read_text(encoding='utf-8'))
    assert len(equipment)==5
    for actor in equipment:
        component=actor.static_mesh_component
        assert component.static_mesh.get_path_name() in shelves['paths']+console['paths']
        assert str(component.get_collision_profile_name())=='BlockAll'
        scale=actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
    shelf,=[actor for actor in equipment if part_name(actor)==SPA_STORAGE_IDS[0]]
    z=DESCRIPTION['floor']
    center,half=shelf.get_actor_bounds(False)
    assert abs(center.z-half.z-z)<.2
    assert center.y-half.y>=413 and center.y+half.y<=490
    for x in (center.x-half.x+2,center.x+half.x-2):
        hit=scan(world,(x,center.y,z+6),(x,center.y,z-8),[player,*equipment])
        require(hit,[slab],'Media shelf floor contact')
        if hit:assert abs(hit[5].z-z)<.25
    unit,=[actor for actor in equipment if actor.actor_has_tag('GalleryGroup_MediaConsole')]
    center,half=unit.get_actor_bounds(False)
    base=center.z-half.z
    assert half.x*2<34 and half.y*2<34 and half.z*2<11
    assert abs(unit.get_actor_rotation().yaw)<.1
    for x in (center.x-half.x*.65,center.x+half.x*.65):
        for y in (center.y-half.y*.65,center.y+half.y*.65):
            hit=scan(world,(x,y,base+2),(x,y,base-3),[player,unit])
            require(hit,[shelf],'Media console shelf contact')
            if hit:assert abs(hit[5].z-base)<.5
    RESULT['media_equipment']=len(equipment)


def verify_media_accessories(world,player,equipment,accessories):
    records=json.loads((ROOT/'AI/media_accessories_layout.json').read_text(encoding='utf-8'))
    shelf,=[actor for actor in equipment if part_name(actor)==SPA_STORAGE_IDS[0]]
    assert len(accessories)==len(records)==2
    for record in records:
        actor,=[item for item in accessories if item.actor_has_tag('GalleryGroup_'+record['group'])]
        component=actor.static_mesh_component
        assert component.static_mesh.get_path_name()==record['paths'][0]
        assert str(component.get_collision_profile_name())=='BlockAll'
        scale=actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        point,half=actor.get_actor_bounds(False)
        base=point.z-half.z
        for x in (point.x-half.x*.65,point.x+half.x*.65):
            for y in (point.y-half.y*.65,point.y+half.y*.65):
                hit=scan(world,(x,y,base+2),(x,y,base-3),[player,*accessories])
                require(hit,[shelf],f'{record["group"]} shelf support')
                if hit:assert abs(hit[5].z-base)<.5
    pad,notebook=records
    assert notebook['minimum_cm'][0]-pad['maximum_cm'][0]>8
    RESULT['media_accessories']=len(accessories)


def verify_wine_furnishings(world,player,slab,furniture,bottles):
    records=json.loads((ROOT/'AI/wine_furniture_layout.json').read_text(encoding='utf-8'))
    assert len(records)==len(furniture)==3
    supports={'floor':slab}
    if STEP=='smallthings' or bottles:
        stock=json.loads((ROOT/'AI/wine_bottles_layout.json').read_text(encoding='utf-8'))
        assert len(stock)==len(bottles)==3
        records+=stock
    room_z=DESCRIPTION['floor']
    for record in records:
        actor,=[item for item in (*furniture,*bottles) if item.actor_has_tag('GalleryGroup_'+record['group'])]
        component=actor.static_mesh_component
        assert component.static_mesh.get_path_name()==record['paths'][0] and record['license']=='CC0-1.0'
        assert str(component.get_collision_profile_name())=='BlockAll'
        scale=actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        point,half=actor.get_actor_bounds(False)
        support=supports[record['support']]
        base=point.z-half.z
        if support==slab:
            assert abs(base-room_z)<.15
            assert point.y-half.y>475 and point.y+half.y<910
            assert point.x+half.x<1080 or point.x-half.x>1460
            supports[record['group']]=actor
        for x in (point.x-half.x*.8,point.x+half.x*.8):
            for y in (point.y-half.y*.8,point.y+half.y*.8):
                excluded=[player,*furniture,*bottles] if support==slab else [player,*bottles]
                hit=scan(world,(x,y,base+2),(x,y,base-3),excluded)
                require(hit,[support],f'{record["group"]} contact')
                if hit:assert abs(hit[5].z-base)<.5
                if support!=slab:
                    clearance=scan(world,(x,y,base+.7),(x,y,point.z+half.z+.6),excluded)
                    assert not clearance,('Bottle group intersects shelving',record['group'],x,y)
    RESULT['wine_furniture']=len(furniture)
    RESULT['wine_bottle_groups']=len(bottles)


def verify_linen_furnishings(world,player,slab,storage,baskets):
    layouts=json.loads((ROOT/'AI/linen_storage_layout.json').read_text(encoding='utf-8'))
    assert len(layouts)==2 and len(storage)==4
    if STEP=='smallthings' or baskets:
        containers=json.loads((ROOT/'AI/linen_baskets_layout.json').read_text(encoding='utf-8'))
        assert len(containers)==len(baskets)==2
        layouts+=containers
    for record in layouts:
        props=[actor for actor in (*storage,*baskets) if actor.actor_has_tag('GalleryGroup_'+record['group'])]
        assert {actor.static_mesh_component.static_mesh.get_path_name() for actor in props}==set(record['paths'])
        assert record['license']=='CC0-1.0'
        for actor in props:
            component=actor.static_mesh_component
            assert str(component.get_collision_profile_name())=='BlockAll'
            scale=actor.get_actor_scale3d()
            assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        x0,y0,z0=record['minimum_cm']
        x1,y1,_=record['maximum_cm']
        assert x1<3172 or x0>3535
        supports=[slab] if record['support']=='floor' else [
            actor for actor in storage if actor.actor_has_tag('GalleryGroup_'+record['support'])]
        excluded=[player,*storage,*baskets] if supports==[slab] else [player,*baskets]
        for x in (x0+3,x1-3):
            for y in (y0+3,y1-3):
                hit=scan(world,(x,y,z0+3),(x,y,z0-4),excluded)
                require(hit,supports,f'{record["group"]} support')
                if hit:assert abs(hit[5].z-z0)<.5
    cupboard=[actor for actor in storage if actor.actor_has_tag('MansionLinenDoorsFaceAisle')]
    if cupboard or STEP=='cabinetface':
        room_floor=DESCRIPTION['floor']
        assert len(cupboard)==3
        body,=[actor for actor in cupboard if part_name(actor)=='modern_wooden_cabinet_body']
        center,half=body.get_actor_bounds(False)
        for actor in cupboard:
            if actor==body:continue
            door,_=actor.get_actor_bounds(False)
            require(scan(world,(center.x+half.x+22,door.y,room_floor+40),(center.x,door.y,room_floor+40),[player]),
                    [actor],'Linen cupboard door faces the aisle')
        RESULT['linen_doors_face_aisle']=True
    RESULT['linen_storage']=len(storage)
    RESULT['linen_baskets']=len(baskets)


def verify_spa_shelves(world,player,slab,storage):
    assert len(storage)==len(SPA_STORAGE_IDS)
    room_floor=DESCRIPTION['floor']
    assert {part_name(actor) for actor in storage}==set(SPA_STORAGE_IDS)
    for actor in storage:
        component=actor.static_mesh_component
        assert component.static_mesh.get_path_name().startswith('/Game/Assets/PolyHaven/Props/')
        assert str(component.get_collision_profile_name())=='BlockAll'
        scale=actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
    frame,=[actor for actor in storage if part_name(actor)==SPA_STORAGE_IDS[0]]
    center,extent=frame.get_actor_bounds(False)
    assert abs(center.z-extent.z-room_floor)<.15
    bounds=[actor.get_actor_bounds(False) for actor in storage]
    near=min(position.y-size.y for position,size in bounds)
    far=max(position.y+size.y for position,size in bounds)
    left=min(position.x-size.x for position,size in bounds)
    right=max(position.x+size.x for position,size in bounds)
    assert 2113.8<near<2114.2 and far<2187 and left>2100 and right<2390,(left,near,right,far)
    for x in (center.x-extent.x+2,center.x+extent.x-2):
        for y in (center.y-extent.y+2,center.y+extent.y-2):
            hit=scan(world,(x,y,room_floor+5),(x,y,room_floor-10),[player,*storage])
            require(hit,[slab],f'Spa storage supports at X{x:g} Y{y:g}')
            if hit:assert abs(hit[5].z-room_floor)<.25
    RESULT['approved_furniture']=len(storage)


def verify_spa_store_linen(world,player,shelves,actors):
    assert len(actors)==len(SPA_STORE_LINEN_SITES)
    frame,=[actor for actor in shelves if part_name(actor)==SPA_STORAGE_IDS[0]]
    for index,(x,y,z) in enumerate(SPA_STORE_LINEN_SITES,1):
        actor,=[a for a in actors if a.actor_has_tag(f'{SPA_STORE_LINEN}_{index}')]
        center,extent=actor.get_actor_bounds(False)
        base=center.z-extent.z
        assert abs(center.x-x)<.6 and abs(center.y-y)<.6 and abs(base-z)<.15
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
        for offset in (-9,9):
            hit=scan(world,(x+offset,y,base+2),(x+offset,y,base-3),[player,*actors])
            require(hit,[frame],'Linen shelf support')
            if hit:assert abs(hit[5].z-base)<.26
        for other in actors:
            if actor==other:continue
            q,h=other.get_actor_bounds(False)
            assert abs(center.x-q.x)>extent.x+h.x or abs(center.z-q.z)>extent.z+h.z
    RESULT['spa_store_towel_stacks']=len(actors)


def verify_finish(world,player,slabs,targets,trim):
    stem=ROOMS[ROOM][0]
    slab=slabs[0]
    objects=[(slab,'Floor')]
    if trim:objects.append((trim[0],'Skirting'))
    if STEP=='finishceiling':objects.append((targets['ceiling'][0],'Ceiling'))
    for actor,name in objects:
        component=actor.static_mesh_component
        if name=='Floor' and ROOM in SUITE_FLOOR_ROOMS:
            source=suite_floor_receipt()
            receipt=json.loads(source.read_text(encoding='utf-8')) if source.is_file() else {}
            if ROOM in receipt.get('rooms',()):
                name_expected=f'MI_{stem}Floor'
                for mesh_name,deck in receipt['decks'].items():
                    if ROOM not in deck['areas_m2']:continue
                    part=mesh_actor(world,mesh_name).static_mesh_component
                    index,=[i for i,slot in enumerate(part.static_mesh.get_editor_property('static_materials'))
                            if str(slot.material_slot_name)=='PlanFloor_'+ROOM]
                    installed=part.get_material(index)
                    assert installed.get_name()==name_expected
                    assert installed.get_editor_property('parent').get_name()=='M_Surface_Master'
                    assert installed.get_path_name().startswith('/Game/Assets/PolyHaven/')
                x0,y0,x1,y1=suite_floor_extents(DESCRIPTION)
                assert abs(receipt['areas_m2'][ROOM]-(x1-x0)*(y1-y0)/10000)<.01
                RESULT['suite_finished_area_m2']=receipt['areas_m2'][ROOM]
                continue
            assert STEP!='finishfloor','The upstairs floor material zones must be exported'
        floor_zone=name=='Floor' and ROOM in BASEMENT_SCAN_FLOORS
        if floor_zone:
            label='PlanFloor_'+ROOM
            for index,slot in enumerate(component.static_mesh.get_editor_property('static_materials')):
                if str(slot.material_slot_name)!=label:continue
                installed=component.get_material(index)
                if installed.get_name()==f'MI_{stem}Floor':
                    provider='AmbientCG' if ROOM=='CIN' else 'PolyHaven'
                    assert installed.get_path_name().startswith(f'/Game/Assets/{provider}/')
                    RESULT['scanned_floor']=installed.get_name()
                    break
            if STEP=='finishfloor':
                assert RESULT.get('scanned_floor')==f'MI_{stem}Floor'
                receipt=json.loads((ROOT/'SourceArt/MansionAnterooms/basement_floor_zones.json').read_text(encoding='utf-8'))
                x0,y0,x1,y1=DESCRIPTION['room']
                expected=(x1-x0)*(y1-y0)
                if ROOM=='SPA' and receipt.get('pool_basin'):
                    left,near,right,far=POOL_CLEAR
                    expected-=(right-left)*(far-near)
                assert abs(receipt['areas_m2'][ROOM]-expected/10000)<.01
            if 'scanned_floor' in RESULT:continue
        if name=='Floor' and STEP!='finishfloor' and ROOM not in TUNED_FLOORS:
            part=PARTS['floor']
            expected=part.get('material_name',FINISHES[part['finish']].rsplit('/',1)[1])
        elif name=='Floor' and ROOM in ('F_BACK','LAUNDRY','PANIC') and STEP!='finishfloor':
            expected='MI_UpperServiceGalleryFloor'
        else:
            expected=f'MI_{stem}{name}'
        assert any(component.get_material(i).get_name()==expected for i in range(component.get_num_materials())),expected
        if name=='Skirting':
            center,extent=actor.get_actor_bounds(False)
            assert abs((center.z-extent.z)-DESCRIPTION['floor']+.2)<.1
            assert abs(2*extent.z-8.2)<.1
            audit_skirting(world,player,slabs,actor,targets)
    RESULT['finished_surfaces']=len(objects)
    if trim:
        for side in ('north','east','south','west'):
            for wall in targets[side]:
                component=wall.static_mesh_component
                assert all(component.get_material(i).get_name()!='MI_PilotPlaster' for i in range(component.get_num_materials())),(
                    side,wall.get_actor_label(),component.static_mesh.get_name())


def audit_skirting(world,player,slabs,trim,targets):
    profile=skirting(DESCRIPTION)
    z=DESCRIPTION['floor']
    for side,axis,sign,bounds in profile['checks']:
        across=1-axis
        face=bounds[axis]+.25 if sign==-1 else bounds[axis+3]-.25
        for t in range(math.ceil(bounds[across]+20),math.floor(bounds[across+3]-19),25):
            if any(cut[axis]<face<cut[axis+3] and cut[across]<t<cut[across+3] for cut in profile['cuts']):continue
            def point(distance,height):
                along=face+distance*sign
                return (along,t,height) if axis==0 else (t,along,height)
            require(scan(world,point(-5,z+4),point(5,z+4),[player]),[trim],f'{side} skirting at {t}')
            require(scan(world,point(-5,z+4),point(5,z+4),[player,trim]),targets[side],f'{side} wall contact at {t}')
            hit=scan(world,point(-1,z+3),point(-1,z-3),[player,trim])
            require(hit,slabs,f'{side} skirting floor contact at {t}')
            if hit:assert abs(hit[5].z-z)<.25,(side,t,hit[5])
    if ROOM=='CHANGE':
        for x in (1692,1695,1698):
            a,b=(x,2410,z+4),(x,2399,z+4)
            require(scan(world,a,b,[player]),[trim],f'Lightwell baseboard return at X{x}')
            require(scan(world,a,b,[player,trim]),targets['east'],f'Lightwell backing at X{x}')


def verify_lights(world,ignored,lamps,ceilings):
    tag='MansionRoomLamp_'+ROOM
    lights=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.RectLight)
            if actor.actor_has_tag(tag)]
    marker=TASK_LIGHT_TAG.get(ROOM)
    tuned=bool(marker and all(light.actor_has_tag(marker) for light in lights))
    if marker and STEP=='lightcheck':assert tuned
    lumens,kelvin,sites,path,span,depth=lighting_spec(tuned)
    assert len(lamps)==len(lights)==len(sites)
    lowest=math.inf
    for index,(x,y) in enumerate(sites,1):
        lamp,=[actor for actor in lamps if actor.actor_has_tag(f'{tag}_{index}')]
        light,=[actor for actor in lights if actor.actor_has_tag(f'{tag}_{index}')]
        scale=lamp.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        shape=lamp.static_mesh_component
        assert str(shape.get_collision_profile_name())=='BlockAll'
        assert shape.static_mesh.get_path_name().split('.')[0]==path
        center,extent=lamp.get_actor_bounds(False)
        aimed=tuned or (ROOM in TASK_LIGHT_AIM and STEP=='lightcheck')
        z,intensity,radius=light_mount_parameters(x,lumens,aimed)
        clearance=center.z-extent.z-DESCRIPTION['floor']
        # A native 95 cm pendant in the 300 cm upstairs rooms leaves about 205 cm under it.
        minimum=200 if z-DESCRIPTION['floor']<=300 and path==PENDANT else 215
        assert abs(center.z+extent.z-z)<.2 and clearance>minimum,(index,clearance,z)
        lowest=min(lowest,clearance)
        require(scan(world,(x,y,z-5),(x,y,z+10),ignored),ceilings,f'Lamp {index} ceiling support')
        point=light.get_actor_location()
        assert abs(point.x-x)<.1 and abs(point.y-y)<.1 and abs(point.z-(center.z-extent.z-1))<.1
        component=light.get_component_by_class(unreal.RectLightComponent)
        assert component.get_editor_property('cast_shadows') and component.get_editor_property('use_temperature')
        assert component.get_editor_property('intensity')==intensity and component.get_editor_property('temperature')==kelvin
        assert component.get_editor_property('source_width')==span and component.get_editor_property('source_height')==depth
        if aimed or ROOM=='FOY':assert component.get_editor_property('attenuation_radius')==radius
        if aimed:
            if ROOM in TUNED_STRIP_ROOMS:
                finish,=[shape.get_material(i) for i in range(shape.get_num_materials())
                         if shape.get_material(i).get_name()=='M_MonitoringFluorescentDiffuser']
                assert '/PolyHaven/Props/mounted_fluorescent_lights/' in finish.get_path_name(),finish
            if ROOM in HALL_SWITCH_SITES:
                assert abs(lamp.get_actor_rotation().yaw-90)<.1
            pitch,yaw=TASK_LIGHT_AIM[ROOM][index-1]
            angle=light.get_actor_rotation()
            assert abs(angle.pitch-pitch)<.1
            if pitch>-89.9:assert abs((angle.yaw-yaw+180)%360-180)<.1
    RESULT['lights_checked']=len(lights)
    RESULT['lowest_light_cm']=lowest


def verify_service_stair_lights(world,player):
    lamps=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
           if actor.actor_has_tag(SERVICE_STAIR_LIGHT_TAG)]
    lights=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.RectLight)
            if actor.actor_has_tag(SERVICE_STAIR_LIGHT_TAG)]
    sites=service_stair_light_sites()
    assert len(lamps)==len(lights)==len(sites)
    for title,mount,_,normal,aim,lumens,support in sites:
        tag=title.replace(' ','')
        fixture,=[actor for actor in lamps if actor.actor_has_tag('MansionStairFixture_'+tag)]
        source,=[actor for actor in lights if actor.actor_has_tag('MansionStairSource_'+tag)]
        wall=mesh_actor(world,support)
        shape=fixture.static_mesh_component
        assert shape.static_mesh.get_path_name().split('.')[0]==STRIP
        assert fixture.get_actor_scale3d()==V(1,1,1) and str(shape.get_collision_profile_name())=='BlockAll'
        center,extent=fixture.get_actor_bounds(False)
        axis=2 if normal.z else 1 if normal.y else 0
        fixed=(mount.x,mount.y,mount.z)[axis]
        signed=(normal.x,normal.y,normal.z)[axis]
        edge=(center.x,center.y,center.z)[axis]+signed*(extent.x,extent.y,extent.z)[axis]
        assert abs(edge-fixed)<.26,(title,edge,fixed)
        for dist in (-24,0,24):
            at=mount+(V(dist,0,0) if normal.z else V(0,0,dist))
            near,far=at-normal*5,at+normal*5
            hit=scan(world,(near.x,near.y,near.z),(far.x,far.y,far.z),[player,*lamps])
            require(hit,[wall],f'{title} lamp fixed to structure')
            if hit:assert abs((hit[5].x,hit[5].y,hit[5].z)[axis]-fixed)<.26
        light=source.get_component_by_class(unreal.RectLightComponent)
        assert light.get_editor_property('intensity')==lumens and light.get_editor_property('temperature')==4250
        assert light.get_editor_property('cast_shadows') and light.get_editor_property('use_temperature')
        angle=source.get_actor_rotation()
        assert abs(angle.pitch-aim[0])<.1 and abs((angle.yaw-aim[1]+180)%360-180)<.1
    RESULT['stair_lights_checked']=len(lights)


def finish(error=None):
    global RESTART
    RESULT.update(passed=error is None,error=error)
    label=STEP+'_regression' if REGRESSION else STEP
    report=ROOT/f'AI/test_runs/mansion_room_{ROOM.lower()}_{label}_{RUN:02d}.json'
    report.write_text(json.dumps(RESULT,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[Anteroom] {ROOM} {STEP} {RUN:02d} '+('PASS' if error is None else 'FAIL'))
    if error is None and not REGRESSION:
        checklist=ROOT/'AI/scripts/mansion_live_checklist.py'
        previous=sys.argv
        sys.argv=[str(checklist),'--checks-passed',str(RUN)]
        try:
            with redirect_stdout(io.StringIO()):
                runpy.run_path(str(checklist),run_name='__main__')
        finally:
            sys.argv=previous
    LEVEL.editor_request_end_play()
    if error is None and RUN<LAST_RUN:
        RESTART=True
    else:
        unreal.unregister_slate_post_tick_callback(callback)
        unreal.SystemLibrary.quit_editor()


def tick(_delta):
    global RUN,RESTART
    try:
        world=EDITOR.get_game_world()
        if RESTART:
            if world is None:
                RUN+=1
                RESTART=False
                STATE.clear()
                RESULT.clear()
                RESULT.update(room=ROOM,step=STEP,run=RUN,probes=0,gaps=[],path=[])
                LEVEL.editor_request_begin_play()
            return
        if world is None:return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1:return
        player=unreal.GameplayStatics.get_player_character(world,0)
        assert player and player.get_class().get_name()=='EchoTraversalCharacter'
        movement=player.get_component_by_class(unreal.CharacterMovementComponent)
        lower_stair=ROOM=='SVC' and STEP!='study'
        upper_stair=ROOM=='G_SVC' and STEP in ('door','walk')
        roof_stair=ROOM=='F1_SVC' and STEP in ('door','walk')
        roof_house=ROOM=='R_SVC' and STEP!='study'
        long_roof_walk=ROOM=='R_WALK' and STEP=='walk'
        stair=lower_stair or upper_stair or roof_stair or roof_house or long_roof_walk or ROOM in ('Y_STEPS','Y_POOL') or bool(RESULT.get('pool_basin'))
        center=sum(DESCRIPTION['door'])/2
        if not STATE:
            check_room(world,player)
            capsule=player.get_component_by_class(unreal.CapsuleComponent)
            assert capsule.get_scaled_capsule_radius()==42 and capsule.get_scaled_capsule_half_height()==90
            extent=DESCRIPTION['room']
            cross_min,cross_max=extent[CROSS_AXIS],extent[CROSS_AXIS+2]
            depth_min,depth_max=extent[DOOR_AXIS],extent[DOOR_AXIS+2]
            outward,edge=OUTWARD,EDGE
            route=[(center,edge+120*outward),(center,edge+65*outward),(center,edge+120*outward)]
            if STEP!='study':
                back=depth_min+78 if outward==1 else depth_max-78
                middle=(depth_min+depth_max)/2
                route=[(center,edge+offset*outward) for offset in (120,65,15,-30)]
                lane=center
                if ROOM=='DINING':
                    lane=center+90
                    route.append((lane,edge+75))
                return_depth=middle if ROOM=='WELL_STORE' and RESULT.get('approved_furniture') else middle+38*outward
                route.extend(((lane,middle),(lane,back),(cross_min+70,back),(cross_max-70,back),
                              (cross_max-70,return_depth),(lane,return_depth)))
                if ROOM=='DINING':route.append((lane,edge+75))
                route.extend((center,edge+offset*outward) for offset in (-30,15,65,120))
                if ROOM=='PANIC' and RESULT.get('safe_room_fittings'):
                    route=[(3350,1730),(3350,1785),(3350,1835),(3350,1880),(3350,2025),
                           (3235,2025),(3250,2122),(3530,2122),(3530,1987),(3350,1987),
                           (3350,1880),(3350,1835),(3350,1785),(3350,1730)]
                if ROOM=='SERVICE':
                    # Swing leaves run along the entrance sides. Use the center across the sill.
                    route=[(center,depth) for depth in (2280,2335,2385,2430,3000,3320,3522,3740,3522,3320)]
                    route.extend(((cross_min+70,3320),(cross_max-70,3320),(center,3050)))
                    route.extend((center,edge+offset*outward) for offset in (-30,15,65,120))
                if ENTRY_STAGED:
                    near=edge-120*outward
                    route=[(center,near),(center,middle),(center,back),(cross_min+70,back),(center,near)]
            route=[(*door_point(width,depth),DESCRIPTION['floor']) for width,depth in route]
            if ROOM=='FOY':
                points=((940,-740),(940,-425),(940,-155),(940,65),(940,300),
                        (940,620),(1000,910),(1000,1070))
                if STEP in ('westjoint','match'):
                    points=(*points[:5],(940,400),(700,400),(550,400),(700,400),(940,400),*points[5:])
                route=[]
                for x,y in (*points,*points[-2::-1]):
                    hit=scan(world,(x,y,18),(x,y,-65),[player])
                    assert hit,('Front hall point lacks a walking surface',x,y)
                    route.append((x,y,hit[5].z))
            if ROOM=='PUBLIC':
                points=((1000,850),(1000,950),(1000,1045),(1000,1150),
                        (1400,1150),(1900,1150),(2295,1150),(1900,1150),
                        (1400,1150),(1000,1150),(500,1150),(105,1150),
                        (500,1150),(1000,1150),(1000,1045),(1000,950),(1000,850))
                route=[(x,y,0) for x,y in points]
            if ROOM=='LOCKERS' and RESULT.get('staff_lockers_supported_feet'):
                # Enter from the mudroom, visit the cabinet aisle and both service doors.
                points=((3350,1730),(3350,1840),(3350,1980),(3350,2050),
                        (3190,2050),(3060,2050),(2940,2050),(3060,2050),
                        (3184,2135),(3184,2170),(3270,2145),(3400,2150),
                        (3400,2270),(3400,2390),(3400,2270),(3400,2150),
                        (3350,2000),(3350,1860),(3350,1730))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='SCULL' and RESULT.get('electric_stove_verified'):
                points=((3120,2050),(2990,2050),(2875,2050),(2740,2050),(2740,2140),
                        (2634,2120),(2530,2050),(2425,2050),(2310,2050),(2425,2050),
                        (2550,2050),(2740,2050),(2900,2080),(2990,2050),(3120,2050))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='CLEAN' and RESULT.get('service_shelves'):
                points=((2940,2600),(2815,2600),(2740,2600),(2620,2600),
                        (2590,2490),(2590,2670),(2735,2690),(2740,2600),
                        (2815,2600),(2940,2600))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='GUEST' and RESULT.get('guest_bed_checked'):
                points=((450,1180),(450,1250),(450,1325),(450,1540),(490,1790),
                        (460,1950),(200,2070),(200,2240),(200,2070),(600,2070),(600,2240),
                        (600,2070),(510,1940),(500,1790),(450,1550),(450,1325),(450,1250),(450,1180))
                route=[(x,y,0) for x,y in points]
            if ROOM=='A_BED' and RESULT.get('a_bed_bed_checked'):
                points=((450,1120),(450,1065),(450,985),(450,900),(305,871),(300,740),
                        (283,535),(150,430),(150,267),(150,434),(450,434),(450,267),
                        (450,434),(303,460),(298,710),(310,868),(450,900),(450,985),(450,1065),(450,1120))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='B_BED' and RESULT.get('b_bed_bed_checked'):
                points=((1840,1110),(1840,1060),(1840,984),(1840,900),(1805,812),(1815,695),
                        (1880,650),(2076,650),(2150,650),(2076,650),(1910,650),(1795,577),
                        (1790,460),(1785,305),(1840,230),(2050,230),(2150,230),(2050,230),
                        (1840,230),(1775,330),(1775,572),(1815,735),(1840,940),(1840,1060),(1840,1110))
                if RESULT.get('suite_b_reading_furniture'):
                    points=(*points[:15],(1730,230),(1970,230),*points[15:])
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='C_BED' and RESULT.get('c_bed_bed_checked'):
                points=((2700,1110),(2700,1061),(2700,981),(2700,900),(2820,800),(2830,700),
                        (3070,700),(3255,700),(3070,700),(2830,700),(2810,504),(2810,321),
                        (2810,280),(3060,280),(3255,280),(3060,280),(2810,280),(2665,145),
                        (2665,400),(2670,775),(2700,945),(2700,1060),(2700,1110))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='D_BED' and RESULT.get('d_bed_bed_checked'):
                points=((460,1180),(460,1250),(460,1328),(460,1460),(510,1670),(490,1895),
                        (250,1955),(250,2164),(250,1955),(468,1935),(750,1940),
                        (750,2165),(750,1940),(561,1910),(493,1720),(460,1460),
                        (460,1330),(460,1250),(460,1180))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='MASTER' and RESULT.get('master_bed_checked'):
                points=((1380,1180),(1380,1250),(1380,1330),(1350,1455),(1240,1540),(1270,1650),
                        (1555,1650),(1655,1650),(1555,1650),(1250,1650),(1220,1815),(1230,2040),
                        (1230,2275),(1280,2450),(1555,2450),(1660,2450),(1555,2450),(1280,2450),
                        (1210,2275),(1210,1950),(1270,1640),(1350,1455),(1380,1330),
                        (1380,1250),(1380,1180))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='G_BATH' and RESULT.get('room_shower_parts'):
                points=((200,2080),(200,2155),(200,2220),(200,2420),(210,2580),(301,2627),
                        (301,2650),(213,2675),(200,2480),(200,2325),(200,2220),(200,2155),(200,2080))
                route=[(x,y,0) for x,y in points]
            if ROOM=='A_BATH' and RESULT.get('washroom_fixtures'):
                points=((150,420),(150,350),(150,280),(179,215),(150,215),(126,175),(126,135),
                        (132,87),(190,81),(220,75),(190,81),(132,87),(126,135),(126,175),
                        (150,215),(150,280),(150,350),(150,420))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='B_BATH' and RESULT.get('washroom_fixtures'):
                points=((1980,230),(2070,230),(2145,230),(2216,230),(2216,282),(2216,335),
                        (2270,337),(2315,337),(2260,337),(2216,335),(2216,274),(2230,230),
                        (2240,170),(2250,109),(2240,170),(2230,230),(2145,230),(2070,230),(1980,230))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='C_BATH' and RESULT.get('washroom_fixtures'):
                points=((3080,280),(3165,280),(3223,280),(3330,280),(3410,299),(3410,395),
                        (3460,421),(3525,415),(3460,421),(3410,395),(3410,297),(3425,167),
                        (3480,128),(3425,167),(3365,177),(3330,280),(3223,280),(3165,280),(3080,280))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='D_BATH' and RESULT.get('washroom_fixtures'):
                points=((250,1980),(250,2045),(250,2160),(250,2280),(297,2330),(374,2330),
                        (342,2420),(320,2565),(320,2670),(380,2715),(423,2715),(380,2715),
                        (320,2670),(320,2565),(295,2380),(250,2280),(250,2160),(250,2045),(250,1980))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='M_BATH' and RESULT.get('washroom_fixtures'):
                points=((1480,1650),(1550,1650),(1656,1650),(1721,1610),(1758,1520),(1728,1585),
                        (1704,1707),(1704,1815),(1704,1910),(1765,1932),(1816,1928),(1765,1932),
                        (1704,1910),(1704,1815),(1704,1710),(1656,1650),(1550,1650),(1480,1650))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='G_DRESS' and RESULT.get('guest_dressing_fittings'):
                # Use the accessible face of each unit instead of the now occupied wall edge.
                north=2708 if RESULT.get('dressing_rail') else 2735
                points=((600,2080),(600,2155),(600,2220),(600,2350),(680,2470),(680,2695),
                        (680,north),(600,north),(520,north),(520,2600),(520,2470),(520,2350),(600,2310),
                        (600,2220),(600,2155),(600,2080))
                route=[(x,y,0) for x,y in points]
            if ROOM=='A_DRESS' and RESULT.get('guest_dressing_fittings'):
                end=90 if RESULT.get('dressing_rail') else 69
                points=((450,420),(450,345),(450,273),(450,226),(440,150),(453,end),
                        (458,91),(462,153),(460,228),(450,273),(450,345),(450,420))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='B_DRESS' and RESULT.get('guest_dressing_fittings'):
                points=((1980,650),(2070,650),(2150,650),(2230,650),(2267,795),(2267,887),
                        (2267,930),(2238,875),(2267,800),(2267,579),(2230,514),(2220,642),
                        (2150,650),(2070,650),(1980,650))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='C_DRESS' and RESULT.get('guest_dressing_fittings'):
                points=((3080,700),(3165,700),(3250,700),(3380,700),(3430,770),(3465,846),
                        (3465,932),(3345,917),(3375,860),(3380,722),(3250,700),(3165,700),(3080,700))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='D_DRESS' and RESULT.get('guest_dressing_fittings'):
                points=((750,1980),(750,2055),(750,2165),(755,2295),(835,2438),(835,2580),
                        (825,2700),(657,2707),(660,2555),(661,2450),(748,2350),(750,2165),(750,2055),(750,1980))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='M_DRESS' and RESULT.get('guest_dressing_fittings'):
                points=((1480,2450),(1555,2450),(1640,2450),(1742,2460),(1754,2290),(1754,2110),
                        (1740,2070),(1738,2225),(1742,2460),(1752,2665),(1752,2725),(1742,2550),
                        (1725,2452),(1640,2450),(1555,2450),(1480,2450))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='LAUNDRY' and RESULT.get('laundry_washer_cm'):
                points=((2880,2000),(2815,2000),(2760,2000),(2660,2000),(2575,2120),
                        (2535,2250),(2635,2250),(2690,2170),(2760,2000),(2815,2000),(2880,2000))
                route=[(x,y,DESCRIPTION['floor']) for x,y in points]
            if ROOM=='GARAGE' and RESULT.get('covered_car_verified'):
                points=((3020,1120),(3020,1055),(3020,924),(3020,720),(2990,490),(2990,240),
                        (2790,198),(2610,202),(2468,204),(2468,493),(2468,781),(2610,806),
                        (2940,814),(3190,810),(3285,741),(3190,853),(3020,906),(3020,1055),(3020,1120))
                route=[(x,y,0) for x,y in points]
            if ROOM=='MUD' and RESULT.get('mudroom_bench_parts'):
                points=((3350,1180),(3350,1240),(3350,1338),(3350,1460),(3440,1530),(3440,1630),
                        (3440,1730),(3350,1798),(3350,1908),(3350,1798),(3350,1570),(3350,1338),(3350,1240),(3350,1180))
                route=[(x,y,0) for x,y in points]
            if ROOM=='PANTRY' and RESULT.get('service_shelves'):
                points=((2900,2170),(2900,2250),(2900,2340),(2940,2400),(3020,2480),(3020,2635),
                        (3045,2695),(3010,2730),(2935,2730),(2890,2500),(2770,2500),(2720,2500),
                        (2825,2500),(2890,2500),(2900,2390),(2900,2280),(2900,2170))
                route=[(x,y,0) for x,y in points]
            if ROOM=='UTILITY' and RESULT.get('service_shelves'):
                points=((3400,2180),(3400,2255),(3400,2338),(3400,2438),(3379,2555),(3379,2700),
                        (3450,2725),(3505,2530),(3440,2410),(3400,2338),(3400,2255),(3400,2180))
                route=[(x,y,0) for x,y in points]
            if ROOM=='DINING' and RESULT.get('dining_seats'):
                points=((1950,1180),(1950,1250),(1950,1330),(2040,1380),(2040,1670),
                        (2040,1900),(1658,1900),(1530,1900),(1658,1900),(1658,1780),
                        (1658,1610),(1658,1470),(1658,1380),(2040,1380),(2040,1670),
                        (2040,2140),(1950,2220),(1950,2370),(1950,2220),(2040,2140),
                        (2040,1770),(2040,1380),(1950,1330),(1950,1250),(1950,1180))
                route=[(x,y,0) for x,y in points]
            if ROOM=='KITCHEN' and RESULT.get('kitchen_island_parts'):
                points=((1950,2160),(1950,2240),(1950,2330),(1950,2425),(2210,2425),
                        (2650,2425),(2720,2500),(2850,2500),(2720,2500),(2650,2655),
                        (2650,2710),(2180,2710),(2120,2480),(1950,2425),(1950,2330),
                        (1950,2240),(1950,2160))
                route=[(x,y,0) for x,y in points]
            if lower_stair:
                route=STAIR_ROUTE+STAIR_ROUTE[-2::-1]
            if ROOM=='R_WALK' and STEP=='study':
                route=[(2514,y,740) for y in (1155,1085,1210,1155)]
            if ROOM=='R_TERR' and STEP=='study':
                route=[(x,1150,740) for x in (2120,2000,1810,2000,2120)]
            if ROOM=='R_SOUTH' and STEP=='study':
                route=[(x,1150,740) for x in (1540,1700,1870,1700,1540)]
            if ROOM=='R_DECK' and STEP=='study':
                route=[(2180,y,740) for y in (2140,2330,2490,2330,2140)]
            if ROOM=='R_EAST' and STEP=='study':
                route=[(2980,y,740) for y in (1990,2210,2540,2210,1990)]
            if ROOM=='PLANT_R' and STEP=='study':
                route=[(x,1150,740) for x in (3370,3200,3050,3200,3370)]
            if ROOM=='R_LIFT' and STEP=='study':
                route=[(x,1150,740) for x in (2910,3020,3130,3020,2910)]
            if ROOM=='R_LIFT' and STEP!='study':
                route=[(x,y,740) for x,y in ((2910,1400),(3018,1400),(3025,1550),(3025,1780),
                                            (3025,1550),(3018,1400),(2910,1400))]
                if STEP in ('door','walk','light'):route=[(2910,1150,740),*route,(2910,1150,740)]
            if ROOM=='PLANT_R' and STEP in ('door','walk','light',*FINISH_STEPS):
                route=[(x,y,740) for x,y in ((3350,1150),(3350,1306),(3350,1430),(3350,1750),(3350,1892),
                                            (3350,2010),(3465,2040),(3350,2010),(3350,1892),(3350,1750),
                                            (3350,1430),(3350,1306),(3350,1150))]
            if ROOM=='R_EAST' and STEP=='bearing':
                route=[(x,y,380) for x,y in ((3210,2360),(3440,2290),(3480,2480),(3470,2710),
                                            (3230,2720),(3230,2400),(3210,2360))]
            if ROOM=='R_EAST' and STEP in ('pave','edge','walk'):
                route=[(x,y,740) for x,y in ((3235,2210),(3240,1990),(3500,1990),(3500,2670),
                                            (3240,2700),(3240,2440),(3235,2210))]
                if STEP=='walk':route=[(2980,2210,740),*route,(2980,2210,740)]
            if ROOM=='R_DECK' and STEP in ('pave','edge','walk'):
                route=[(x,y,740) for x,y in ((2480,2350),(2700,1970),(3000,1980),(3000,2680),
                                            (2480,2680),(2480,2350))]
                if STEP=='walk':route=[(2200,2350,740),*route,(2200,2350,740)]
            if ROOM=='R_SOUTH' and STEP in ('pave','edge','walk','glazing'):
                route=[(x,y,740) for x,y in ((1700,850),(1310,460),(1410,120),(2200,110),(3100,115),(3510,120),
                                            (3500,850),(2700,850),(1750,850))]
                if STEP in ('walk','glazing'):
                    route=[(1700,1135,740),*route,*((x,y,740) for x,y in ((1700,1135),(340,1135),(340,850),
                           (340,120),(145,120),(145,780),(340,850),(340,1135),(1700,1135)))]
            if ROOM=='R_TERR' and STEP=='bearing':
                route=[(x,y,380) for x,y in ((2130,2380),(2130,2680),(2300,2680),(2300,2410),(2130,2380))]
            if ROOM=='R_TERR' and STEP in ('pave','edge','walk'):
                route=[(x,y,740) for x,y in ((2000,1440),(2200,1900),(2140,2710),(1450,2710),(620,2590),
                                            (140,2520),(140,1750),(1240,1460),(2000,1440))]
                if STEP=='walk':route=[(2000,1135,740),*route,(2000,1135,740)]
            if ROOM=='R_WALK' and STEP in ('pave','edge'):
                route=[(x,1150,740) for x in (2230,1800,1300,800,300,120,300,800,1300,1800,2230)]
            if long_roof_walk:
                across=[(x,1135,740) for x in (2200,1650,1000,445,110,445,1000,1650,2200,2560,3000,3500,3000,2650,2514)]
                route=[*UPPER_TO_ROOF,*across,*UPPER_TO_ROOF[-2::-1]]
            if ROOM=='G_SVC' and STEP!='study':
                route=GROUND_TO_UPPER+GROUND_TO_UPPER[-2::-1] if upper_stair else GROUND_LANDING_ROUTE
            if ROOM=='F1_SVC' and STEP!='study':
                route=UPPER_TO_ROOF+UPPER_TO_ROOF[-2::-1] if roof_stair else UPPER_LANDING_ROUTE
            if roof_house:
                route=UPPER_TO_ROOF[::-1]+UPPER_TO_ROOF[1:]
            if ROOM=='LIFT' and STEP!='study':
                east=sum(DESCRIPTION['rear_opening'])/2
                back=DESCRIPTION['room'][3]
                height=DESCRIPTION['floor']
                route=[(center,edge+depth,height) for depth in (-120,-55,25,105)]
                route.extend((east,y,height) for y in (edge+105,back-150,back-55,back+20,back+115))
                route+=route[-2::-1]
            if ROOM=='G_LIFT' and STEP!='study':
                route=[(2910,1180,0),(2910,1292,0),(2910,1410,0),
                       (3020,1410,0),(3020,1750,0)]
                route+=route[-2::-1]
            if ROOM=='F1_LIFT' and STEP!='study':
                z=DESCRIPTION['floor']
                route=[(x,y,z) for x,y in ((2910,1180),(2910,1304),(2910,1410),
                        (3010,1410),(3010,1745),(3010,1848),(3010,1955))]
                route+=route[-2::-1]
            if ROOM=='TER_E' and STEP!='study':
                z=DESCRIPTION['floor']
                route=[(x,y,z) for x,y in ((3190,2480),(3250,2340),(3520,2340),(3520,2700),(3215,2700),(3190,2480))]
                if STEP in ('walk','light'):route=[(2960,2480,z),(3040,2480,z),*route,(3040,2480,z),(2960,2480,z)]
            if ROOM=='TER_F':
                z=DESCRIPTION['floor']
                if STEP=='study':
                    route=[(x,y,z) for x,y in ((2070,2110),(2135,2170),(2170,2185),(2070,2110))]
                else:
                    route=[(x,y,z) for x,y in ((2150,2430),(2010,2510),(2010,2700),
                                                (2280,2700),(2280,2480),(2150,2430))]
                    if STEP in ('walk','lightcheck'):route=[(2150,2160,z),(2150,2280,z),(2150,2360,z),*route,
                                           (2150,2360,z),(2150,2280,z),(2150,2160,z)]
            if ROOM in ARRIVAL_SURVEYS:
                points=ARRIVAL_SURVEYS[ROOM][0]
                route=[]
                for x,y in points:
                    bottom=-285 if ROOM in ('Y_ACCENTS','Y_LAWN','Y_NEARBY','Y_ROAD') else -65
                    hit=scan(world,(x,y,25),(x,y,bottom),[player])
                    assert hit,('Missing approach ground',x,y)
                    route.append((x,y,hit[5].z))
            if ROOM=='Y_STEPS':
                g=garden_stair
                flight=[(2265,y,g.ramp_height(y)) for y in (2880,2925,2995,3070,3160,3240,3350,3440,3520,3595,3660)]
                route=[*flight,(2265,3725,-14),(2280,3755,-15),(2265,3725,-14),*flight[::-1]]
                if STEP=='walk':
                    approach=[(2150,2225,380),(2150,2345,380),(2180,2490,380),(2265,2700,380),(2265,2790,380)]
                    route=[*approach,*route,*approach[::-1]]
            if ROOM=='Y_POOL' and STEP!='study':
                pool=outdoor_pool
                xx=pool.CLEAR[0]
                approach=[(-1655,3250,-10),(-1655,3400,-10),(-1655,3535,-10),(-1590,3535,-7)]
                steps=[(xx+pool.TREAD*(i+.5),3535,pool.RIM-(i+1)*pool.RISE)
                       for i in range(pool.RISERS-1)]
                route=[*approach,*steps,(-1245,3535,pool.BOTTOM),(-1165,3535,pool.BOTTOM),
                       *steps[::-1],*approach[::-1]]
            if ROOM=='Y_POOLHOUSE' and STEP!='study':
                approach=[(-1350,4025),(-1350,4125),(-1350,4190),(-1350,4280),(-1350,4460)]
                points=[*approach,(-1780,4450),(-1765,4590),(-930,4580),(-920,4430),
                        *approach[-1::-1]]
                route=[]
                for x,y in points:
                    floor=scan(world,(x,y,8),(x,y,-45),[player])
                    assert floor,('Missing pool house approach',x,y)
                    route.append((x,y,floor[5].z))
            if ROOM=='LIVING' and STEP=='terraceframe':
                points=((1200,1330),(1200,2040),(1235,2560),(1250,2750),(1250,2800),(1250,2835),(1250,2920),
                        (1250,2835),(1250,2800),(1250,2750),(1235,2560),(1200,2040),(1200,1330))
                route=[]
                for x,y in points:
                    floor=scan(world,(x,y,20),(x,y,-45),[player])
                    assert floor,('Living room terrace approach has no floor',x,y)
                    route.append((x,y,floor[5].z))
            if ROOM=='STAFF' and STEP!='study' and RESULT.get('approved_furniture'):
                z=DESCRIPTION['floor']
                route=[(x,y,z) for x,y in ((2250,1120),(2250,1000),(2250,915),(2650,915),(2720,700),
                                            (2800,700),(2920,700),(2800,700),(2720,700),(2700,550),
                                            (2250,550),(2250,915),(2250,1000),(2250,1120))]
            if ROOM=='MEDIA' and STEP!='study' and RESULT.get('media_equipment'):
                z=DESCRIPTION['floor']
                route=[(x,y,z) for x,y in ((1850,1120),(1850,1000),(1850,925),(1850,600),(1670,575),
                                            (2030,575),(2030,795),(1850,925),(1850,1000),(1850,1120))]
            if ROOM=='WINE' and STEP!='study' and RESULT.get('wine_furniture'):
                z=DESCRIPTION['floor']
                route=[(x,y,z) for x,y in ((1300,1120),(1300,1000),(1300,915),(1200,845),(1200,625),
                                            (1300,515),(1410,525),(1395,850),(1300,920),(1300,1000),(1300,1120))]
            if ROOM=='TOWEL' and STEP!='study' and RESULT.get('linen_storage'):
                z=DESCRIPTION['floor']
                route=[(x,y,z) for x,y in ((3350,1120),(3350,1000),(3350,900),(3350,535),(3260,545),
                                            (3450,544),(3470,760),(3350,900),(3350,1000),(3350,1120))]
            if ROOM=='WC_B' and STEP!='study' and RESULT.get('washroom_fixtures'):
                z=DESCRIPTION['floor']
                route=[(x,y,z) for x,y in ((2680,700),(2800,700),(2900,700),(2970,700),(2970,610),
                                            (2925,535),(2870,545),(2870,820),(3000,825),(2965,700),
                                            (2900,700),(2800,700),(2745,700),(2680,700))]
            if ROOM=='WC_G' and STEP!='study' and RESULT.get('washroom_fixtures'):
                route=[(x,y,0) for x,y in ((150,1110),(150,1000),(150,934),(160,884),(160,827),
                                           (172,774),(210,776),(173,831),(105,875),(150,934),
                                           (150,1000),(150,1110))]
            if ROOM=='COAT' and STEP!='study' and RESULT.get('coat_room_furnishings'):
                route=[(x,y,0) for x,y in ((450,1120),(450,1000),(450,942),(450,852),(420,824),
                                           (375,824),(375,904),(435,937),(450,1000),(450,1120))]
            if ROOM=='LIB' and STEP!='study' and RESULT.get('library_shelves'):
                route=[(x,y,0) for x,y in ((2000,1120),(2000,1000),(2000,925),(2000,660),(2000,330),
                                           (2220,330),(2250,485),(2250,713),(2000,832),(1750,746),
                                           (1750,505),(1850,832),(2000,925),(2000,1000),(2000,1120))]
            if ROOM=='CIN' and STEP!='study' and RESULT.get('cinema_seating'):
                z=DESCRIPTION['floor']
                route=[(x,y,z) for x,y in ((500,1120),(500,1000),(500,908),(610,908),(610,482),
                                            (610,908),(855,908),(855,462),(855,908),(350,908),
                                            (300,686),(300,520),(350,908),(500,908),(500,1000),(500,1120))]
            if ROOM=='SPA' and RESULT.get('pool_basin'):
                z=DESCRIPTION['floor']
                stairs=[(400,1782+i*POOL_STEP_RUN,z-(i+1)*POOL_STEP_RISE) for i in range(6)]
                route=[(x,y,z) for x,y in ((800,1180),(800,1300),(800,1640),(800,2395),(800,2725),(70,2725),
                                            (70,1660),(400,1660),(400,1730))]
                route.extend((*stairs,(400,2085,z-POOL_DEPTH),(400,2220,z-POOL_DEPTH),(400,2085,z-POOL_DEPTH),
                              *reversed(stairs),(400,1730,z)))
                route.extend((x,y,z) for x,y in ((400,1660),(800,1660),(800,2395),(1180,2395),(800,2395),
                                                (800,1640),(800,1300),(800,1180)))
            if ROOM=='CHANGE' and RESULT.get('changing_room_furniture'):
                z=DESCRIPTION['floor']
                approach=((980,2400),(1100,2400),(1210,2400),(1410,2400),(1495,2510),(1485,2635))
                shower=((1550,2670),(1600,2715),(1550,2670),(1485,2635)) if RESULT.get('changing_room_shower') else ()
                exit_route=((1350,2635),(1220,2635),(1157,2575),(1157,2400),(1100,2400),(980,2400))
                route=[(x,y,z) for x,y in (*approach,*shower,*exit_route)]
            if ROOM=='GYM' and RESULT.get('gym_weights'):
                z=DESCRIPTION['floor']
                cardio=((1515,2000),(1490,1810),(1485,1655)) if RESULT.get('gym_treadmill') else ((1630,1720),)
                route=[(x,y,z) for x,y in ((1400,1180),(1400,1240),(1400,1300),(1400,1420),(1400,1665),
                    (1350,1740),(1360,1880),(1250,1950),(1200,1960),(1250,2010),(1410,2010),(1630,2010),
                    *cardio,(1400,1580),(1400,1350),(1400,1300),(1400,1240),(1400,1180))]
            if ROOM=='MASS' and STEP in FINISH_STEPS:
                z=DESCRIPTION['floor']
                around=((1930,1470),(1785,1485),(1785,1650),(1785,1865),(1920,1890),(2050,1840)) if RESULT.get('treatment_table') else ()
                route=[(x,y,z) for x,y in ((2050,1180),(2050,1240),(2050,1300),(2050,1470),*around,
                    (2050,1650),(2050,1840),(2000,1960),(2000,2100),(2000,2240),(2000,2100),(2000,1960),
                    (2050,1840),(2050,1650),(2050,1470),(2050,1300),(2050,1240),(2050,1180))]
            x,y,height=route[0]
            assert player.set_actor_location(V(x,y,height+93),False,True)
            STATE.update(route=route,index=0,at=now)
            return
        if STATE['index']==len(STATE['route']):
            finish()
            return
        index=STATE['index']
        x,y,height=STATE['route'][index]
        loc=player.get_actor_location()
        distance=math.hypot(x-loc.x,y-loc.y)
        foot=loc.z-90
        previous=STATE['route'][max(0,index-1)][2]
        below,above=(43,48) if stair else (12,20)
        assert now-STATE['at']<7 and min(height,previous)-below<foot<max(height,previous)+above,('stuck or fell',loc,x,y)
        if distance<(4 if stair else 1.5) and abs(foot-height)<(27 if stair else 20) and movement.is_moving_on_ground():
            movement.stop_movement_immediately()
            RESULT['path'].append([x,y,round(loc.z-90,2)])
            STATE.update(index=STATE['index']+1,at=now)
        elif distance>.1:
            player.add_movement_input(V((x-loc.x)/distance,(y-loc.y)/distance,0),min(1,max(.08,distance/68)),True)
    except Exception:
        finish(traceback.format_exc())


ARRIVAL_SURVEYS={
    'Y_DRIVE':(((1000,-3200),(1000,-2700),(1000,-2200),(1000,-1510),(1000,-850)),
               (1000,-3200,165),(1000,-650,113)),
    'Y_COURT':(((1000,-690),(950,-430),(940,-155),(1290,-180),(1390,-480)),
               (1350,-615,165),(945,0,124)),
    'Y_PARK':(((1490,-685),(1740,-685),(1920,-565),(1920,-250),(1540,-240)),
              (1430,-650,165),(1900,-360,108)),
    'Y_GUARD':(((1180,-2690),(1535,-2690),(1680,-2700),(1680,-2870),(1680,-2918),
                (1680,-2990),(1640,-3070),(1680,-2990),(1680,-2918),(1680,-2870),(1680,-2700)),
               (1100,-2665,165),(1580,-3050,124)),
    # Go past the foot of the garden stairs before crossing to the east garden.
    'Y_ACCENTS':(((-1480,3130),(-1000,3130),(-450,3130),(405,3110),(1090,3170),(1810,3260),
                   (1960,3695),(1960,3790),(2460,3790),(2670,3690),(2670,3570)),
                 (2120,2515,545),(2215,4950,145)),
    'Y_GATE':(((1000,-3400),(1000,-3200),(1000,-2940),(1000,-2800),(750,-2800),(600,-2800),
                (600,-3010),(600,-3200),(600,-3380)),(950,-3550,165),(1030,-3060,120)),
    'Y_LAWN':(((300,3920),(300,4360),(330,4720),(600,4950),(1160,4950),
                (1540,5000),(2140,5000),(2400,4650),(2400,4240)),
                (780,4250,155),(1220,5390,112)),
    'Y_WALL':(((1000,-3200),(1000,-2950),(750,-2800),(600,-2900),(600,-3210),(600,-3370)),
               (280,-3540,165),(620,-3195,105)),
    'Y_ROAD':(((3660,-340),(4070,-340),(4500,-340),(4900,-340),(5520,-340),(6100,-340),(6570,-340)),
               (6330,-435,155),(3910,-340,92)),
    'Y_TERRACE':(((405,3110),(725,3130),(1090,3170),(1810,3170),(2050,3140),(2440,3140),(2670,3450)),
                  (2480,3350,158),(1170,3130,110)),
    'Y_POOL':(((-1400,3130),(-1120,3130),(-800,3130),(-430,3130),(-240,3150),(-140,3215)),
               (-1420,3220,162),(-565,3550,-2)),
    'Y_POOLHOUSE':(((-1820,3970),(-1700,4110),(-1400,4130),(-1120,4110),(-935,4020)),
                    (-1300,4020,156),(-1300,4450,110)),
    'Y_NEARBY':(((1900,4850),(1900,5130),(2150,5190),(2400,5160),(2700,5120)),
                 (2290,2620,545),(-2580,7250,170)),
    'Y_PAD':(((4050,4400),(4170,4400),(4410,4400),(4800,4538),(5100,4700),(5500,4970),
                (5150,5270),(4750,5150)),(4130,4345,137),(5165,4700,-18)),
}


def capture():
    directory=ROOT/'AI/references'/DESCRIPTION['reference']
    center=sum(DESCRIPTION['door'])/2
    x0,y0,x1,y1=DESCRIPTION['room']
    z=DESCRIPTION['floor']
    direction,edge=OUTWARD,EDGE
    extent=DESCRIPTION['room']
    mid=(extent[DOOR_AXIS]+extent[DOOR_AXIS+2])/2
    views=[('from_gallery',(*door_point(center,edge+155*direction),z+165),(*door_point(center,mid),z+122))]
    if ROOM in ARRIVAL_SURVEYS:
        _,eye,target=ARRIVAL_SURVEYS[ROOM]
        views=[('from_path',eye,target)]
        if ROOM=='Y_ACCENTS':
            views.append(('lawn_at_eye_level',(2050,3410,165),(2350,4800,110)))
    if ROOM=='Y_STEPS':
        views=[('from_lawn',(1815,3870,154),(2265,3120,155)),
               ('from_upper',(2170,2560,545),(2265,3310,130))]
    if ROOM=='Y_NEARBY':
        views.append(('east_ridge',(2670,3470,150),(4300,7800,155)))
    if ROOM=='Y_POOLHOUSE' and STEP!='study':
        views.append(('from_pool_deck',(-885,3905,154),(-1370,4315,134)))
        views.append(('from_inside',(-1440,4315,156),(-1690,4660,100)))
    if ROOM=='Y_PAD' and STEP!='study':
        views.append(('from_lawn',(6035,5660,132),(5100,4700,-15)))
    if ROOM=='R_WALK':
        views=[('from_gallery',(2514,1155,z+165),(1060,1140,z+112))]
    if ROOM=='R_TERR':
        views=[('from_gallery',(2100,1135,z+165),(1190,2100,z+100))]
    if ROOM=='R_SOUTH':
        views=[('from_gallery',(1700,1135,z+165),(1040,350,z+105))]
    if ROOM=='R_DECK':
        views=[('from_gallery',(2225,2344,z+165),(2790,2170,z+104))]
    if ROOM=='R_EAST':
        views=[('from_gallery',(2930,2210,z+165),(3520,2460,z+80))]
    if ROOM=='FOY':
        views=[('from_gallery',(940,-205,165),(1070,730,135)),
               ('interior',(1190,810,165),(960,10,84)),
               ('floor',(970,237,165),(956,621,45)),
               ('stair',(1135,632,165),(1390,432,290))]
        if STEP in ('finishwall','finishceiling','westjoint','match'):
            views.append(('upper_wall',(844,790,165),(945,8,514)))
        if STEP in ('primarything','smallthings','cabinetface','light','lightcheck','match'):
            views.append(('cabinet',(860,532,165),(641,735,65)))
        if STEP in ('smallthings','light','lightcheck','match'):
            views.append(('plant',(951,319,165),(1105,91,67)))
    if ROOM=='PUBLIC':
        views=[('from_gallery',(1000,895,165),(1000,1260,84)),
               ('east',(950,1150,165),(2150,1160,88)),
               ('west',(1915,1150,165),(385,1150,88))]
    if STEP!='study' and ROOM not in ('FOY','PUBLIC','Y_STEPS',*ARRIVAL_SURVEYS):
        if ROOM=='COAT':
            views.append(('interior',(435,958,z+165),(451,742,z+85)))
            views.append(('doorway',(center+90,y0+65,z+165),(center,edge+40,z+136)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('fittings',(378,895,z+165),(503,745,z+62)))
        elif ROOM=='WELL_STORE' and STEP=='primarything':
            views.append(('interior',(1830,2335,z+165),(2240,2170,z+120)))
        elif ROOM=='CIN':
            views.append(('interior',(440,867,z+165),(195,495,z+110)))
            if STEP=='finishceiling':views.append(('ceiling',(810,870,z+165),(260,570,z+282)))
            if STEP in ('primarything','screen','projector','speakers','ceilingfill','smallthings','lightcheck','match'):
                views.append(('seating',(918,901,z+165),(585,568,z+91)))
                views.append(('screen',(855,700,z+165),(0,700,z+140)))
            if STEP=='smallthings':views.append(('controller',(370,843,z+165),(205,748,z+42)))
            if STEP in ('projector','ceilingfill'):views.append(('projector',(455,829,z+165),(620,704,z+278)))
            if STEP=='ceilingfill':views.append(('fixture',(660,665,z+165),(615,400,z+253)))
            if STEP=='speakers':
                views.append(('side_speaker',(635,614,z+165),(680,404,z+194)))
                views.append(('rear_speakers',(704,662,z+165),(990,665,z+180)))
        elif ROOM=='SPA':
            views.append(('interior',(850,2180,z+165),(330,1620,z+95)))
            if STEP=='finishceiling':views.append(('ceiling',(900,2540,z+165),(340,1590,z+295)))
            if STEP in ('basin','water','primarything','smallthings','lightcheck','basinlights','match'):
                views.append(('basin',(970,1645,z+165),(465,2235,z-40)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('loungers',(763,1820,z+165),(951,2034,z+44)))
            if STEP in ('smallthings','match'):views.append(('linen',(831,2490,z+165),(971,2593,z+50)))
            if STEP in ('lightcheck','basinlights','match'):views.append(('approach',(803,1430,z+165),(566,2310,z+57)))
            if STEP in ('basinlights','match'):views.append(('submerged_lights',(63,1810,z+165),(661,2110,z-55)))
        elif ROOM=='CHANGE':
            views.append(('interior',(1190,2460,z+165),(1610,2610,z+105)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('dry_furniture',(1165,2400,z+165),(1310,2645,z+53)))
            if STEP in ('smallthings','shower','lightcheck','match'):
                views.append(('linen',(1420,2517,z+165),(1340,2748,z+72)))
            if STEP in ('shower','lightcheck','match'):
                views.append(('shower',(1460,2440,z+165),(1620,2670,z+112)))
        elif ROOM=='GYM':
            views.append(('interior',(1200,1450,z+165),(1520,1985,z+105)))
            if STEP=='finishwall':views.append(('door_trim',(1550,1510,z+165),(1400,1310,z+52)))
            if STEP=='finishceiling':views.append(('ceiling',(1220,1420,z+165),(1400,1850,z+267)))
            if STEP in ('primarything','smallthings','lightcheck','mirror','cardio','match'):
                views.append(('weights',(1490,1515,z+165),(1205,1760,z+61)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('bottle',(1490,1640,z+165),(1635,1452,z+53)))
            if STEP in ('mirror','cardio','match'):
                views.append(('mirror',(1500,1655,z+165),(1111,1750,z+162)))
            if STEP in ('cardio','match'):
                views.append(('treadmill',(1335,1530,z+165),(1620,1840,z+92)))
        elif ROOM=='MASS':
            views.append(('interior',(2050,1415,z+165),(1940,1850,z+108)))
            if STEP in ('finishfloor','finishwall'):
                views.append(('rear_entry',(1825,1770,z+165),(2000,2090,z+55)))
            if STEP=='finishceiling':views.append(('ceiling',(2065,1430,z+165),(2090,1840,z+261)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('table',(2185,1425,z+165),(1888,1658,z+72)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('towels',(2120,1700,z+165),(1888,1658,z+35)))
        elif ROOM=='WELL_STORE':
            views.append(('interior',(1920,2270,z+165),(2240,2185,z+105)))
            if STEP=='finishceiling':views.append(('ceiling',(1960,2200,z+165),(2180,2270,z+274)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('linen',(2155,2335,z+165),(2255,2148,z+150)))
        elif ROOM=='PLANT':
            views.append(('interior',(3335,1415,z+165),(3360,1715,z+104)))
            if STEP in ('finishfloor','finishwall','match'):
                views.append(('drain',(3420,1555,z+165),(3635,1560,z+75)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('equipment',(3510,1420,z+165),(3180,1590,z+150)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('extinguisher',(3400,1450,z+165),(3490,1340,z+24)))
        elif ROOM=='B_BACK':
            views.append(('interior',(2955,2060,z+165),(2680,2250,z+101)))
            if STEP in ('finishfloor','finishwall','match'):
                views.append(('workshop_entry',(2800,2160,z+165),(2730,2370,z+80)))
            if STEP=='finishceiling':
                views.append(('ceiling',(2930,1920,z+165),(2615,2240,z+275)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('alarm',(2810,2213,z+165),(2828,2340,z+124)))
        elif ROOM=='SEC':
            views.append(('interior',(3280,1935,z+165),(3500,2210,z+104)))
            if STEP in ('finishfloor','finishwall','match'):
                views.append(('back_hall_entry',(3330,2085,z+165),(3070,2090,z+75)))
            if STEP=='finishceiling':
                views.append(('ceiling',(3270,1930,z+165),(3500,2235,z+275)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('equipment',(3295,2160,z+165),(3550,1975,z+85)))
            if STEP in ('smallthings','monitor','lightcheck','match'):
                views.append(('workstation',(3400,2090,z+165),(3215,1935,z+80)))
            if STEP in ('monitor','lightcheck','match'):
                views.append(('monitor',(3310,2000,z+165),(3178,1935,z+105)))
            if STEP in ('lightcheck','match'):
                views.append(('ceiling_light',(3235,2120,z+165),(3310,2010,z+286)))
        elif ROOM=='WORK':
            views.append(('interior',(2730,2445,z+165),(2790,2710,z+107)))
            if STEP in ('finishfloor','finishwall','match'):
                views.append(('storage_entry',(2930,2510,z+165),(3140,2550,z+85)))
            if STEP=='finishceiling':
                views.append(('ceiling',(2670,2440,z+165),(2890,2690,z+275)))
            if STEP in ('primarything','smallthings','benchwall','lightcheck','match'):
                views.append(('workbench',(2785,2435,z+165),(2485,2560,z+78)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('tool_chest',(2595,2450,z+165),(2456,2530,z+108)))
        elif ROOM=='STORE':
            views.append(('interior',(3220,2500,z+165),(3450,2660,z+107)))
            if STEP in ('finishfloor','finishwall','match'):
                views.append(('workshop_entry',(3240,2580,z+165),(3060,2550,z+78)))
            if STEP=='finishceiling':
                views.append(('ceiling',(3230,2440,z+165),(3480,2640,z+268)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('storage_shelves',(3350,2685,z+165),(3320,2394,z+126)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('lower_shelves',(3350,2560,z+165),(3320,2394,z+39)))
        elif ROOM=='B_HALL':
            views.append(('interior',(2180,1150,z+165),(620,1160,z+138)))
            views.append(('pool_entry',(790,1080,z+165),(800,1390,z+111)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('switch',(878,1145,z+165),(915,1290,z+122)))
        elif ROOM=='B_SPINE':
            views.append(('interior',(3215,1150,z+165),(2440,1150,z+126)))
            views.append(('stairs_entry',(2690,1155,z+165),(2687,1435,z+118)))
            views.append(('end_wall',(3115,1150,z+165),(3570,1150,z+135)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('switch',(2830,1145,z+165),(2780,1290,z+122)))
        elif ROOM=='STAFF' and STEP in ('primarything','lightcheck','smallthings','finishfloor','wall_face','cabinetface','match'):
            views.append(('interior',(2210,874,z+165),(2490,735,z+120)))
            if STEP=='smallthings':views.append(('tabletop',(2350,845,z+165),(2500,743,z+80)))
            if STEP in ('cabinetface','match'):
                views.append(('storage',(2700,621,z+165),(2470,425,z+85)))
                views.append(('room_use',(2260,860,z+165),(2500,485,z+111)))
        elif ROOM=='MEDIA' and STEP in ('finishwall','finishceiling','primarything','smallthings','lightcheck','finishfloor','wall_face','match','monitor'):
            views.append(('interior',(1905,858,z+165),(1815,478,z+125)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('equipment',(1800,600,z+165),(1850,452,z+145)))
            if STEP in ('monitor','lightcheck','match'):
                views.append(('rack',(1945,660,z+165),(2035,455,z+101)))
        elif ROOM=='WINE':
            views.append(('interior',(1290,855,z+165),(1170,540,z+118)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('wine_stock',(1300,704,z+165),(1043,610,z+108)))
                views.append(('tasting_table',(1330,697,z+165),(1520,550,z+105)))
        elif ROOM=='TOWEL':
            views.append(('interior',(3365,910,z+165),(3390,550,z+115)))
            if STEP in ('primarything','smallthings','lightcheck','cabinetface','match'):
                views.append(('cabinet',(3410,845,z+165),(3140,687,z+100)))
                views.append(('shelves',(3315,887,z+165),(3569,813,z+118)))
        elif ROOM=='WC_G':
            views.append(('interior',(140,940,z+165),(180,775,z+100)))
            if STEP in ('finishwall','finishceiling','glazing','match'):
                views.append(('west_wall',(230,855,z+165),(10,850,z+100)))
            if STEP in ('glazing','match'):
                views.append(('window',(235,847,z+165),(0,850,z+211)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('vanity',(95,890,z+165),(288,855,z+117)))
        elif ROOM=='LIB':
            views.append(('interior',(1960,923,z+165),(2180,410,z+112)))
            if STEP in ('finishceiling','glazing','match'):
                views.append(('windows',(2000,650,z+165),(2000,0,z+165)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('shelves',(2090,707,z+165),(2360,465,z+107)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('books',(2245,478,z+165),(2364,468,z+122)))
            if STEP in ('glazing','readingseats','smallthings','lightcheck','match'):
                views.append(('reading',(1850,510,z+165),(2030,150,z+111)))
        elif ROOM=='GUEST':
            views.append(('interior',(688,1880,z+165),(25,1730,z+141)))
            if STEP in ('glazing','finishwall','finishceiling','lightcheck','match'):
                views.append(('windows',(430,1575,z+165),(10,1680,z+174)))
            if STEP in ('primarything','smallthings','pillows','lightcheck','match'):
                views.append(('bed',(340,1540,z+165),(663,1805,z+82)))
            if STEP in ('smallthings','pillows','lightcheck','match'):
                views.append(('bedside',(623,2074,z+165),(738,1910,z+58)))
        elif ROOM=='A_BED':
            views.append(('interior',(515,855,z+165),(230,410,z+118)))
            if STEP in ('glazing','lightcheck','blind','match'):
                views.append(('window',(320,628,z+165),(10,620,z+164)))
            if STEP in ('blind','match'):
                views.append(('readinglight',(312,475,z+165),(537,510,z+71)))
            if STEP in ('primarything','smallthings','pillows','lightcheck','match'):
                views.append(('bed',(185,485,z+165),(464,670,z+73)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('bedside',(365,832,z+165),(538,787,z+70)))
        elif ROOM=='A_BATH':
            views.append(('interior',(205,247,z+165),(48,115,z+102)))
            if STEP in ('glazing','lightcheck','match'):
                views.append(('window',(215,166,z+165),(10,165,z+216)))
            if STEP in ('primarything','smallthings','vanity','vanitytop','lightcheck','match'):
                views.append(('fittings',(117,160,z+165),(289,215,z+113)))
            if STEP in ('shower','wetwall','lightcheck','match'):
                views.append(('shower',(91,205,z+165),(228,77,z+121)))
            if STEP in ('lightcheck','match') or '-MansionMirrorTrial' in COMMAND:
                views.append(('mirror',(108,255,z+165),(289,214,z+172)))
        elif ROOM=='G_BATH':
            views.append(('interior',(105,2280,z+165),(235,2720,z+100)))
            if '-MansionMirrorTrial' in COMMAND:
                views.append(('mirror',(151,2450,z+165),(386,2375,z+168)))
            if STEP in ('glazing','finishceiling','lightcheck','match'):
                views.append(('windows',(196,2420,z+165),(207,2800,z+217)))
            if STEP in ('primarything','smallthings','shower','vanity','vanitytop','lightcheck','match'):
                views.append(('fittings',(175,2520,z+165),(387,2375,z+94)))
            if STEP in ('shower','wetwall','match'):
                views.append(('shower',(130,2530,z+165),(365,2680,z+115)))
        elif ROOM=='LAUNDRY':
            views.append(('interior',(2700,2015,z+165),(2535,2372,z+80)))
            if STEP in ('primarything','smallthings','match'):
                views.append(('equipment',(2520,2165,z+165),(2535,2350,z+50)))
        elif ROOM=='G_DRESS':
            views.append(('interior',(569,2265,z+165),(609,2645,z+105)))
            if STEP=='rail':views.append(('rail',(600,2570,z+165),(600,2800,z+175)))
            if STEP in ('finishceiling','lightcheck','match'):
                views.append(('ceiling',(581,2305,z+165),(590,2740,z+292)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('shelves',(690,2320,z+165),(449,2530,z+96)))
                views.append(('cupboard',(509,2465,z+165),(747,2580,z+73)))
        elif ROOM=='A_DRESS':
            views.append(('interior',(446,280,z+165),(453,115,z+109)))
            if STEP=='rail':views.append(('rail',(441,173,z+165),(451,23,z+175)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('shelves',(486,246,z+165),(343,152,z+92)))
                views.append(('cupboard',(409,250,z+165),(553,156,z+60)))
        elif ROOM=='B_BED':
            views.append(('interior',(1815,865,z+165),(1895,255,z+105)))
            if STEP in ('glazing','lightcheck','match'):
                views.append(('window',(1810,344,z+165),(1835,0,z+166)))
            if STEP in ('primarything','smallthings','pillows','lightcheck','match'):
                views.append(('bed',(1700,265,z+165),(1976,443,z+77)))
                views.append(('bedside',(1905,618,z+165),(2037,560,z+68)))
            if STEP in ('readingseats','match'):
                views.append(('reading',(1840,332,z+165),(1840,110,z+88)))
        elif ROOM=='B_BATH':
            views.append(('interior',(2171,246,z+165),(2320,92,z+109)))
            if STEP in ('glazing','lightcheck','match'):
                views.append(('window',(2238,245,z+165),(2250,0,z+210)))
            if STEP in ('shower','wetwall','lightcheck','match'):
                views.append(('shower',(2198,203,z+165),(2316,327,z+107)))
        elif ROOM=='B_DRESS':
            views.append(('interior',(2160,648,z+165),(2260,892,z+97)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('shelves',(2268,728,z+165),(2143,853,z+90)))
                views.append(('cupboard',(2195,879,z+165),(2350,726,z+73)))
        elif ROOM in ('C_BED','D_BED','MASTER'):
            bed,_,_,(table_x,table_y),_=UPSTAIRS_BEDS[ROOM]
            interior,eye,window,look={
                'C_BED':((2700,848),(2720,315),(2670,285),(2760,1)),
                'D_BED':((470,1535),(570,1420),(310,1730),(10,1720)),
                'MASTER':((1280,1600),(1180,1770),(1270,2480),(1310,2800)),
            }[ROOM]
            views.append(('interior',(*interior,z+165),(*bed[:2],z+106)))
            if STEP in ('glazing','glazingeast','lightcheck','match'):
                views.append(('window',(*window,z+165),(*look,z+162)))
            if STEP in ('primarything','smallthings','pillows','lightcheck','match'):
                views.append(('bed',(*eye,z+165),(*bed[:2],z+78)))
                views.append(('bedside',(table_x-145,table_y-55,z+165),(table_x,table_y,z+68)))
        elif ROOM in ('C_BATH','D_BATH','M_BATH'):
            eye,interior,window,wet={
                'C_BATH':((3290,278),(3505,208),(3600,230),(3515,411)),
                'D_BATH':((190,2270),(375,2360),(260,2800),(424,2690)),
                'M_BATH':((1675,1647),(1845,1508),(1870,1340),(1820,1910)),
            }[ROOM]
            views.append(('interior',(*eye,z+165),(*interior,z+105)))
            if ROOM in UPPER_PRIVACY_GLAZING and STEP in ('glazing','lightcheck','match'):
                views.append(('window',(*eye,z+165),(*window,z+207)))
            if STEP in ('shower','wetwall','lightcheck','match'):
                views.append(('shower',(*eye,z+165),(*wet,z+105)))
        elif ROOM in ('C_DRESS','D_DRESS','M_DRESS'):
            eye,look={
                'C_DRESS':((3291,731),(3420,872)),
                'D_DRESS':((750,2200),(738,2675)),
                'M_DRESS':((1655,2460),(1755,2180)),
            }[ROOM]
            views.append(('interior',(*eye,z+165),(*look,z+107)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                shelf_eye,cupboard_eye={
                    'C_DRESS':((3450,755),(3345,789)),
                    'D_DRESS':((783,2335),(741,2415)),
                    'M_DRESS':((1778,2470),(1680,2375)),
                }[ROOM]
                _,cupboard,shelves,*_=DRESS_STORAGE_ROOMS[ROOM]
                views.append(('shelves',(*shelf_eye,z+165),(*shelves,z+96)))
                views.append(('cupboard',(*cupboard_eye,z+165),(*cupboard,z+76)))
        elif ROOM in ('GARAGE','MUD','LOCKERS','PANTRY','UTILITY','SCULL','CLEAN'):
            eye,look={
                'GARAGE':((3010,887),(2610,513,69)),
                'MUD':((3360,1460),(3568,1630,64)),
                'LOCKERS':((3160,1940),(3500,2100,120)),
                'PANTRY':((2910,2430),(3160,2580,110)),
                'UTILITY':((3436,2440),(3242,2605,100)),
                'SCULL':((2870,1970),(2740,2257,105)),
                'CLEAN':((2710,2580),(2460,2550,115)),
            }[ROOM]
            views.append(('interior',(*eye,z+165),(*look[:2],z+look[2])))
            if ROOM in SERVICE_EAST_GLAZING and STEP in ('glazing','finishwall','match'):
                _,window_start,_,_,window_end,_=PARTS['east']['cuts'][0]
                mid=(window_start+window_end)*.5
                face=DESCRIPTION['room'][2]
                views.append(('window',(face-248,mid,z+165),(face,mid,z+193)))
            if ROOM=='GARAGE' and STEP in ('smallthings','lightcheck','match'):
                views.append(('tools',(3190,889,z+165),(3440,758,z+79)))
            if ROOM=='MUD' and STEP in ('smallthings','lightcheck','match'):
                views.append(('boots',(3460,1525,z+165),(3568,1630,z+34)))
            if ROOM=='LOCKERS' and STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('storage',(3350,1950,z+165),(3205,2275,z+70)))
            if ROOM=='PANTRY' and STEP in ('smallthings','lightcheck','match'):
                views.append(('supplies',(3040,2650,z+165),(3160,2660,z+125)))
            if ROOM=='CLEAN' and STEP in ('smallthings','lightcheck','match'):
                views.append(('supplies',(2690,2610,z+165),(2446,2670,z+40)))
            if ROOM=='UTILITY' and STEP in ('smallthings','lightcheck','match'):
                views.append(('supplies',(3420,2605,z+165),(3242,2535,z+34)))
        elif ROOM=='DINING':
            views.append(('interior',(2124,1435,z+165),(1800,1725,z+97)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('table',(2070,1645,z+165),(1820,1665,z+76)))
            if STEP=='match':
                views.append(('clear_walk',(1658,1490,z+165),(1683,1850,z+125)))
        elif ROOM=='KITCHEN':
            views.append(('interior',(2650,2695,z+165),(2110,2470,z+100)))
            if STEP=='match':views.append(('west_fittings',(2030,2470,z+165),(1635,2487,z+83)))
            if STEP in ('primarything','smallthings','lightcheck','match'):
                views.append(('island',(2200,2400,z+165),(2410,2580,z+75)))
            if STEP in ('glazing','glazingeast','lightcheck','match'):
                views.append(('windows',(2100,2355,z+165),(2100,2800,z+181)))
            if STEP in ('glazingeast','lightcheck','match'):
                views.append(('service_window',(2540,2455,z+165),(2600,2800,z+173)))
        elif ROOM=='WC_B':
            views.append(('interior',(2890,785,z+165),(3055,557,z+110)))
            if STEP in ('primarything','smallthings','lightcheck','wall_face','match'):
                views.append(('fittings',(2870,670,z+165),(3005,475,z+76)))
        elif ROOM=='SVC':
            views.append(('interior',(2514,1280,165),(2630,1700,-70)))
            if STEP=='lightcheck':
                views.append(('turn',(2678,1725,-15),(2466,1818,-98)))
        elif ROOM=='G_SVC':
            views.append(('interior',(2514,1250,545),(2570,1710,280)))
        elif ROOM=='F1_SVC':
            views.append(('interior',(2514,1330,905),(2590,1720,650)))
            views.append(('roof',(2685,1120,905),(2514,1365,875)))
        elif ROOM=='R_SVC':
            views.append(('interior',(2514,1395,905),(2595,1720,670)))
            views.append(('roof',(2685,1120,905),(2514,1365,875)))
        elif ROOM=='LIFT':
            views.append(('interior',(3010,1770,z+165),(2910,1295,z+145)))
        elif ROOM=='G_LIFT':
            views.append(('interior',(3020,1750,165),(2885,1510,75)))
        elif ROOM=='F1_LIFT':
            views.append(('interior',(3010,1750,545),(2910,1285,520)))
        elif ROOM=='F_BACK':
            views.append(('interior',(2935,2035,z+165),(2940,2725,z+134)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('north_join',(2880,2560,z+165),(2940,2800,z+124)))
        elif ROOM=='F_SPINE':
            views.append(('interior',(2530,1145,z+165),(3460,1230,z+134)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('vestibule_door',(3360,1080,z+165),(3415,1290,z+134)))
        elif ROOM=='TER_F':
            views.append(('interior',(2150,2470,z+165),(2120,2800,z+100)))
            views.append(('from_lounge',(2150,2140,z+165),(2150,2630,z+112)))
        elif ROOM=='TER_E':
            views.append(('interior',(3190,2700,545),(3550,2310,625)) if STEP=='light' else
                         ('interior',(3210,2740,z+165),(3560,2355,z+75)))
        elif ROOM=='R_WALK':
            views.append(('interior',(1450,1130,z+165),(2415,1140,z+100)))
        elif ROOM=='R_TERR' and STEP=='bearing':
            views.append(('interior',(2160,2730,545),(2130,2360,645)))
        elif ROOM=='R_TERR':
            views.append(('interior',(1480,2510,z+165),(2160,2700,z+95)))
        elif ROOM=='R_DECK':
            views.append(('interior',(2995,2650,z+165),(2450,2250,z+100)))
        elif ROOM=='R_EAST':
            views.append(('interior',(3190,2700,545),(3550,2310,625)) if STEP=='bearing' else
                         ('interior',(3480,2700,z+165),(3180,2070,z+106)))
        elif ROOM=='R_LIFT':
            views.append(('interior',(2910,1395,z+165),(3010,1700,z+115)))
        elif ROOM=='PLANT_R':
            views.append(('interior',(3290,1425,z+165),(3515,1620,z+132)))
        elif ROOM=='PANIC':
            views.append(('interior',(3515,2135,z+165),(3140,2025,z+89)))
        elif ROOM=='R_SOUTH':
            views.append(('interior',(1710,830,z+165),(850,350,z+120)))
            if STEP=='glazing':
                views.append(('atrium_from_below',(897,430,163),(900,505,729)))
                views.append(('glazing_from_roof',(1255,500,z+165),(930,480,z-20)))
        else:
            approach=door_point(extent[CROSS_AXIS+2]-75,edge-145*direction)
            look=door_point(extent[CROSS_AXIS]+40,mid)
            views.append(('interior',(*approach,z+165),(*look,z+134)))
        if ROOM=='CLEAN':
            eye=(2585,2480,z+165) if STEP in ('primarything','smallthings','lightcheck','match') else (2470,2480,z+165)
            views.append(('room_overview',eye,(2805,2615,z+125)))
        if ROOM in ('M_DRESS','SAFE_HALL') and STEP=='glazing':
            part=PARTS['east']
            _,near,bottom,_,far,top=part['cuts'][0]
            face,station=part['pieces'][0][0],(near+far)*.5
            views.append(('window',(face-210,station,z+165),(face,station,(bottom+top)*.5)))
        if ROOM in FLOOR_ALARM_SITES and STEP=='alarm':
            _,x,wall_y,wall=FLOOR_ALARM_SITES[ROOM]
            toward=1 if wall=='north' else -1
            views.append(('alarm',(x,wall_y-175*toward,z+165),(x,wall_y,z+124)))
        if ROOM=='LIVING':
            if STEP=='terraceframe':
                views.extend((('door_from_inside',(1250,2505,z+165),(1250,2820,z+118)),
                              ('door_from_terrace',(1245,3115,z+158),(1250,2812,z+121))))
            if STEP in ('glazing','glazingeast','lightcheck','match'):
                views.append(('windows',(1220,2160,z+165),(1220,2800,z+169)))
            if STEP in ('smallthings','lightcheck','match'):
                views.append(('seating',(1255,1660,z+165),(975,1890,z+84)))
            if STEP in ('terraceframe','match'):
                views.append(('sofa',(1285,2330,z+165),(875,2200,z+86)))
    capture_step=STEP+'_rttrial' if '-MansionMirrorTrial' in COMMAND else STEP
    files=[directory/f'{capture_step}_{name}.png' for name,_,_ in views]
    for filename in files:filename.unlink(missing_ok=True)
    camera=ACTORS.spawn_actor_from_class(unreal.CameraActor,V())
    camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(72)
    elapsed=0.
    index=0
    requested=False

    def screenshot(delta):
        nonlocal elapsed,index,requested
        elapsed+=delta
        if requested and files[index].is_file():
            requested=False
            index+=1
        if index==len(views) or elapsed>65:
            unreal.log(f'[Anteroom] {ROOM} {STEP} captured '+str(index==len(views)))
            unreal.unregister_slate_post_tick_callback(token)
            unreal.SystemLibrary.quit_editor()
            return
        if elapsed>5 and not requested:
            _,location,look_at=views[index]
            camera.set_actor_location(V(*location),False,True)
            rotation=unreal.MathLibrary.find_look_at_rotation(camera.get_actor_location(),V(*look_at))
            camera.set_actor_rotation(rotation,False)
            unreal.AutomationLibrary.take_high_res_screenshot(1440,900,str(files[index]),camera,delay=1.5)
            requested=True

    token=unreal.register_slate_post_tick_callback(screenshot)


if '-RoomCapture' in COMMAND:
    capture()
elif RUN:
    try:
        if '-RoomInstall' in COMMAND:install()
    except Exception:
        unreal.log_error(traceback.format_exc())
        unreal.SystemLibrary.quit_editor()
    else:
        callback=unreal.register_slate_post_tick_callback(tick)
        LEVEL.editor_request_begin_play()
else:
    try:
        install()
    except Exception:
        unreal.log_error(traceback.format_exc())
    finally:
        unreal.SystemLibrary.quit_editor()
