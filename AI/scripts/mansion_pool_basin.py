"""Measured basin and entry steps for the indoor pool on the mansion plan."""

POOL_CLEAR = (130,1760,670,2640)
POOL_STEP_X = (266,534)
POOL_DEPTH = 119
POOL_STEP_RISE = 17
POOL_STEP_RUN = 40
POOL_SHELL_NAME = 'SM_Mansion_IndoorPoolBasin'
POOL_WATER_NAME = 'SM_Mansion_IndoorPoolWater'
POOL_WATER_DROP = 14


def pool_shell(floor):
    left,near,right,far = POOL_CLEAR
    stair_left,stair_right = POOL_STEP_X
    thickness = 25
    x0,y0,x1,y1=left-thickness,near-thickness,right+thickness,far+thickness
    base=floor-POOL_DEPTH
    top=floor-23
    # The lining laps 2 cm into the slab. A small inward return keeps the two
    # finished faces apart through that joint, without opening the basin.
    inset=.25
    base_and_walls=[(x0,y0,base-thickness,x1,y1,base),
                    (x0,y0,base,left+inset,y1,top),(right-inset,y0,base,x1,y1,top),
                    (left,y0,base,right,near+inset,top),(left,far-inset,base,right,y1,top)]
    stairs=[(stair_left,near-2,base,stair_right,near+(index+1)*POOL_STEP_RUN,
             floor-(index+1)*POOL_STEP_RISE) for index in range(6)]
    return dict(name=POOL_SHELL_NAME,finish='Tile',pieces=base_and_walls+stairs)


def pool_surface(x,y,floor):
    left,near,right,far = POOL_CLEAR
    if not (left < x < right and near < y < far):
        return floor
    if POOL_STEP_X[0] < x < POOL_STEP_X[1]:
        step = min(POOL_DEPTH//POOL_STEP_RISE, int((y-near)//POOL_STEP_RUN)+1)
        return floor-step*POOL_STEP_RISE
    return floor-POOL_DEPTH


def pool_water(floor):
    left,near,right,far = POOL_CLEAR
    waterline = floor-POOL_WATER_DROP
    return dict(name=POOL_WATER_NAME,finish='Water',pieces=[
        (left-.45,near-.45,waterline-1.,right+.45,far+.45,waterline),
    ])
