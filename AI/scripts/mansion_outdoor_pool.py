"""Pool wall, basin and dry route dimensions in the estate's shared datum."""

import math


CLEAR = (-1570, 3330, -230, 3770)
RIM = -7.03
BOTTOM = -150
WATER = -21.0
SHELL = 'SM_Mansion_OutdoorPoolShell'
WATER_MESH = 'SM_Mansion_OutdoorPoolWater'
STEP_Y = (3450, 3620)
TREAD = 34
RISERS = 8
RISE = (RIM - BOTTOM) / RISERS


def pool_shell():
    x0,y0,x1,y1 = CLEAR
    # Bound the straight wall inner faces tightly against the existing coping
    # and let the retaining foot project inward below the finished pool floor.
    ranges=[
        (-1646,3254,BOTTOM,x0+.25,3846,-28),
        (x1-.25,3254,BOTTOM,-154,3846,-28),
        (x0+.25,3254,BOTTOM,x1-.25,y0+.25,-28),
        (x0+.25,y1-.25,BOTTOM,x1-.25,3846,-28),
        (-1646,3254,BOTTOM-26,-154,3846,BOTTOM),
    ]
    for index in range(RISERS-1):
        ranges.append((x0-5,STEP_Y[0],BOTTOM,x0+(index+1)*TREAD,STEP_Y[1],RIM-(index+1)*RISE))
    return dict(name=SHELL,finish='Tile',pieces=ranges,origin=(-1600,3300,0))


def water_part():
    x0,y0,x1,y1=CLEAR
    return dict(name=WATER_MESH,finish='Water',pieces=[(x0-.4,y0-.4,WATER-1,x1+.4,y1+.4,WATER)],
                origin=(-1600,3300,0))


def depth_at(x,y):
    start,south,end,north=CLEAR
    if not (start<x<end and south<y<north):
        return RIM
    if STEP_Y[0]<y<STEP_Y[1]:
        return max(BOTTOM,RIM-(math.floor((x-start)/TREAD)+1)*RISE)
    return BOTTOM
