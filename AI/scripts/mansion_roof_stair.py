"""The weather enclosure and joints above the existing roof flight."""

from mansion_ground_stair import ROOF_EXIT, ROOF_EXIT_GUARD, ROOF_STAIR_DOOR_SURROUND


ROOF_STAIR_HOUSE_SOUTH = dict(
    **{key:value for key,value in ROOF_STAIR_DOOR_SURROUND.items()
       if key not in ('pieces','cuts','flush_joint_planes')},
    pieces=[(2420,1335,735,2780,1370,1032)],
    cuts=[(ROOF_EXIT[0],1334,739,ROOF_EXIT[1],1371,952)],
    flush_joint_planes=((0,2420),(0,2780)),
    folder='Anterooms',origin=(2400,1300,380),
)
ROOF_STAIR_HOUSE_GUARD = {
    **ROOF_EXIT_GUARD,
    'pieces':[
        ROOF_EXIT_GUARD['pieces'][0],
        (2415,1014,735,2429,1335,845),
        (2771,1014,735,2785,1335,845),
        (2415,1335,735,2420,1370,845),
        (2780,1335,735,2785,1370,845),
    ],
}


def roof_landing_guard(open_walk):
    guard=ROOF_STAIR_HOUSE_GUARD
    support=guard['pieces']
    if open_walk:
        support=[support[0],*( (x0,1282,z0,x1,y1,z1) for x0,_,z0,x1,y1,z1 in support[1:3]),*support[3:]]
    return {**guard,'pieces':support,'flush_joint_planes':((0,2415),(0,2785))}


def roof_stair_house():
    return {
        'north':dict(name='SM_Mansion_RoofStairNorth',finish='Concrete',
                     pieces=[(2420,1827,737,2780,1862,1032)],
                     flush_joint_planes=((0,2420),(0,2780))),
        'east':dict(name='SM_Mansion_RoofStairEast',finish='Concrete',
                    pieces=[(2780,1370,737,2815,1862,1032)],
                    flush_joint_planes=((0,2780),(1,1370))),
        'south':ROOF_STAIR_HOUSE_SOUTH,
        'west':dict(name='SM_Mansion_RoofStairWest',finish='Concrete',
                    pieces=[(2385,1370,737,2420,1862,1032)],
                    flush_joint_planes=((0,2420),(1,1370))),
        'ceiling':dict(name='SM_Mansion_RoofStairCap',finish='Concrete',
                       pieces=[(2377,1327,1015,2823,1870,1040),
                               (2377,1327,1012,2384,1870,1016),(2816,1327,1012,2823,1870,1016)]),
    }
