"""Dimensions shared by the ground-floor stair, landings and corridor walls."""

GROUND_STARTS = ((2454, 2574), (2627.5, 2747.5))
UPPER_EXIT = GROUND_STARTS[0]
FITTED_PLAN_KEY = 'ground_service_stair_fitted'
ROOF_PLAN_KEY = 'roof_service_stair_fitted'
ROOF_EXIT = GROUND_STARTS[0]
UPPER_DECK = dict(
    name='SM_Mansion_GroundServiceStairUpperDeck',
    pieces=[(2415, 1300, 355, 2785, 1370, 380)],
    finish='Plaster', upper_finish='Oak', flush_joint_planes=((1,1300),(1,1370),(2,380)),
)
UPPER_GUARD = dict(
    name='SM_Mansion_GroundServiceStairUpperGuard',finish='Plaster',
    pieces=[(2595, 1355, 375, 2785, 1370, 485),
            (2770, 1310, 375, 2785, 1355, 485),
            (2415, 1310, 375, 2430, 1370, 485)],
)
LOWER_GUARD = dict(
    name='SM_Mansion_G_ServiceLandingGuard',finish='Concrete',folder='Basement',
    origin=(2410,1210,0),
    pieces=[(2415,1210,-5,2430,1225,105),
            (2595,1210,-5,2627.5,1225,105),(2747.5,1210,-5,2785,1225,105),
            (2415,1225,-5,2430,1370,105),(2770,1225,-5,2785,1370,105),
            (2595,1355,-5,2612,1370,105),(2764,1355,-5,2770,1370,105)],
)

ROOF_STAIR_DECK = dict(
    name='SM_Mansion_UpstairsServiceStairRoofDeck',finish='Concrete',
    pieces=[
        (2415,1000,715,2785,1370,740),
        (2415,1000,703,2785,1012,716),
        (2415,1289,703,2785,1310,716),
    ],
    flush_joint_planes=((0,2415),(0,2785),(1,1370),(2,740)),
)
ROOF_STAIR_GUARD = dict(
    name='SM_Mansion_UpstairsServiceStairRoofGuard',finish='Plaster',
    pieces=[
        (2415,1000,735,2785,1014,845),
        (2415,1014,735,2429,1370,845),
        (2771,1014,735,2785,1370,845),
        (2429,1355,735,2771,1370,845),
    ],
)
ROOF_EXIT_GUARD = {
    **ROOF_STAIR_GUARD, 'pieces':ROOF_STAIR_GUARD['pieces'][:-1],
    'folder':'Anterooms','origin':(2400,1300,380),
}
ROOF_STAIR_DOOR_SURROUND = dict(
    name='SM_Mansion_RoofStairDoorSurround',finish='Plaster',
    pieces=[(2429,1355,735,2771,1370,989)],
    cuts=[(ROOF_EXIT[0],1354,739,ROOF_EXIT[1],1371,960)],
    flush_joint_planes=((0,2429),(0,2771)),
)
UPPER_STAIRS_REVISED_GUARD = dict(
    **{key: value for key,value in UPPER_GUARD.items() if key!='pieces'},
    folder='Anterooms',origin=(2400,1300,0),
    pieces=[
        (2595,1355,375,2612,1370,485),
        (2764,1355,375,2785,1370,485),
        *UPPER_GUARD['pieces'][1:],
    ],
)


def upstairs_stair_walls(hall_north):
    north=dict(
        name='SM_Mansion_UpstairsServiceStairNorth',finish='Concrete',
        pieces=[(2419,1831,385,2781,1840,742),(2419,1840,380,2781,1859,742),
                (2420,1833,380,2780,1840,388)],
        flush_joint_planes=((0,2419),(0,2781),(2,385)),
    )
    east=dict(
        name='SM_Mansion_UpstairsServiceStairEast',finish='Concrete',
        pieces=[(2781,1300,385,2809,1859,742),(2785,1301,380,2805,1858,388)],
        flush_joint_planes=((0,2781),(2,385)),
    )
    west=dict(
        name='SM_Mansion_UpstairsServiceStairWest',finish='Concrete',
        pieces=[(2391,1300,385,2419,1859,742),(2395,1301,380,2415,1858,388)],
        flush_joint_planes=((0,2419),(2,385)),
    )
    south=dict(
        name='SM_Mansion_UpstairsServiceStairSouthCap',finish='Plaster',
        pieces=[(2419,1291,700,2781,1309,715)],
        others=[hall_north['name']],
        openings=hall_north['cuts'],
    )
    return dict(north=north,east=east,south=south,west=west)
