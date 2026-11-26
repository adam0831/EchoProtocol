"""The upstairs service hall and Suite C above the garage."""

from mansion_service_wing_plan import service_room
from mansion_ground_stair import FITTED_PLAN_KEY, GROUND_STARTS, ROOF_PLAN_KEY, UPPER_EXIT


SERVICE_UPSTAIRS={
    'F_SPINE':('UpperServiceHall','mansion-upper-service-hall'),
    'C_BED':('SuiteCBedroom','mansion-suite-c-bedroom'),
    'C_BATH':('SuiteCBath','mansion-suite-c-bath'),
    'C_DRESS':('SuiteCDressing','mansion-suite-c-dressing'),
}
EAST_ENTRIES={'F_SPINE':'GALLERY','C_BED':'F_SPINE','C_BATH':'C_BED','C_DRESS':'C_BED'}
HALL_SOUTH='SM_Mansion_UpperServiceHallSouth'
C_BED_EAST='SM_Mansion_SuiteCBedroomEast'
C_BATH_NORTH='SM_Mansion_SuiteCBathNorth'
GARAGE_DECK='SM_Mansion_GarageCeiling'
HALL_DECK='SM_Mansion_UpperServiceHallFloor'


def east_upstairs_room(plan,key):
    level=plan['rooms']['F1']
    stem,reference=SERVICE_UPSTAIRS[key]
    room=next(row for row in level['rooms'] if row[0]==key)
    x,y,width,depth=(round(value*100) for value in room[2:6])
    east,north=x+width,y+depth
    z=round(level['z']*100)
    top=z+325
    entry=EAST_ENTRIES[key]
    _,_,side,center,opening,_=next(row for row in level['doors'] if row[:2]==[entry,key])
    lo,hi=round(center*100-opening*50,2),round(center*100+opening*50,2)
    entrance={'E':'west','S':'north'}[side]
    px='SM_Mansion_'+stem

    def wall(name,pieces,cuts=(),exterior=None,others=()):
        value=dict(name=name,pieces=pieces,cuts=list(cuts),finish='Plaster')
        if exterior:value['exterior']=exterior
        if others:value['others']=list(others)
        return value

    def window_cuts(side):
        cuts=[]
        for _,_,center,span,_ in (row for row in level['windows'] if row[:2]==[key,side]):
            at,half=center*100,span*50
            sill=z+((60 if span==1.90 else 70) if side=='S' else (170 if span==.80 else 160))
            if side=='S':cuts.append((at-half,-36,sill,at+half,1,z+280))
            else:cuts.append((3599,at-half,sill,3636,at+half,z+(250 if span==.80 else 275)))
        return cuts

    if key=='F_SPINE':
        stair_entry=UPPER_EXIT if plan.get(FITTED_PLAN_KEY) else (2530,2630)
        stair_entries=(stair_entry,GROUND_STARTS[1]) if plan.get(ROOF_PLAN_KEY) else (stair_entry,)
        parts={
            'floor':dict(name=HALL_DECK,pieces=[(2410,1000,z-25,3635,1300,z)],finish='Oak'),
            'west':dict(name='SM_Mansion_UpperWalls',cuts=[(2380,lo,z-6,2420,hi,z+220)]),
            'east':wall(px+'East',[(3600,1010,z-5,3635,1290,top),(3605,1008,z-4,3630,1012,top-1),
                                   (3605,1288,z-4,3630,1292,top-1)],exterior='east'),
            'south':wall(HALL_SOUTH,[(2415,990,z-5,3635,1010,top),(2413,994,z-4,2417,1006,top-1)],
                         [(2650,989,z-6,2750,1011,z+220)],others=('SM_Mansion_UpperWalls',)),
            'north':wall(px+'North',[(2415,1290,z-5,3635,1310,top),(2413,1294,z-4,2417,1306,top-1)],
                         [(a,1289,z-6,b,1311,z+220) for a,b in (*stair_entries,(2860,2960),(3300,3400))],
                         others=('SM_Mansion_UpperWalls',)),
            'ceiling':dict(name=px+'Ceiling',pieces=[(2415,1000,top-25,3635,1308,top)],finish='Plaster'),
        }
        approach='SM_Mansion_GuestGalleryCeiling'
        west_inset=18
    else:
        ceiling_west=2410 if key=='C_BED' else x
        parts={
            'floor':dict(name=GARAGE_DECK,finish='Oak'),
            'ceiling':dict(name=px+'Ceiling',pieces=[(ceiling_west,-35 if y==0 else y,top-25,3635 if east==3600 else east,north,top)],
                           finish='Plaster'),
        }
        west_inset=12
        approach=HALL_DECK if key=='C_BED' else GARAGE_DECK
        if y==0:
            parts['south']=wall(px+'South',[(x,-35,z,east+35 if east==3600 else east,0,top),
                                           (x,-28,z-5,east,-5,z+2)],window_cuts('S'),'south')
        if key=='C_BED':
            parts['north']=dict(name=HALL_SOUTH,others=['SM_Mansion_UpperWalls'])
            parts['west']=dict(name='SM_Mansion_SuiteBBathEast',others=['SM_Mansion_SuiteBBathNorth',
                                                                      'SM_Mansion_SuiteBDressingEast','SM_Mansion_UpperWalls'])
            cuts=[(3189,at*100-width*50,z-6,3211,at*100+width*50,z+220)
                  for parent,_,_,at,width,_ in level['doors'] if parent==key]
            parts['east']=wall(C_BED_EAST,[(3190,0,z-5,3210,990,top),(3194,-2,z-4,3206,2,top-1),
                                          (3194,988,z-4,3206,992,top-1)],cuts)
        else:
            parts['west']=dict(name=C_BED_EAST)
            parts['east']=wall(px+'East',[(3600,y if y==0 else y+10,z-5,3635,north-10,top),
                                          (3605,north-12,z-4,3630,north-8,top-1)],window_cuts('E'),'east')
            if key=='C_BATH':
                parts['north']=wall(C_BATH_NORTH,[(3210,490,z-5,3635,510,top),(3208,494,z-4,3212,506,top-1)])
            else:
                parts['north']=dict(name=HALL_SOUTH)
                parts['south']=dict(name=C_BATH_NORTH)
    return dict(key=key,name=room[1],reference=reference,room=[x,y,east,north],approach=approach,entry_room=entry,
                entrance=entrance,floor=z,ceiling=top-25,door=[lo,hi],west_inset=west_inset,level='F1',parts=parts)


def garage_deck(plan):
    room=service_room(plan,'GARAGE')
    part=room['parts']['ceiling']
    return {**part,'folder':'Anterooms','origin':(*room['room'][:2],0),'slots':('Plaster','Oak'),'upper_finish':'Oak'}


def staff_hall_bearings(plan):
    room=service_room(plan,'SERVICE')
    entries=[]
    for side in ('south','east','north'):
        part=room['parts'][side]
        entries.append({**part,'folder':'Anterooms','origin':(*room['room'][:2],0),
                        'pieces':[(*bounds[:5],min(bounds[5],379)) for bounds in part['pieces']]})
    return entries
