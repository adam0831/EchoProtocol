"""Fitted geometry for the ground-floor staff wing and its existing service entry."""


SERVICE_ROOMS={
    'SERVICE':('StaffCorridor','mansion-staff-corridor'),
    'GARAGE':('Garage','mansion-garage'),
    'MUD':('Mudroom','mansion-staff-mudroom'),
    'LOCKERS':('StaffLockers','mansion-staff-lockers'),
    'SCULL':('StaffKitchen','mansion-staff-kitchen'),
    'PANTRY':('MainPantry','mansion-main-pantry'),
    'UTILITY':('ServiceUtility','mansion-service-utility'),
}
SERVICE_ENTRIES={'SERVICE':'PUBLIC','GARAGE':'SERVICE','MUD':'SERVICE','LOCKERS':'MUD',
                 'SCULL':'LOCKERS','PANTRY':'KITCHEN','UTILITY':'LOCKERS'}

GALLERY='SM_Mansion_GuestGalleryWalls'
E2='SM_Mansion_E2_FacadeBay'
SERVICE_NORTH='SM_Mansion_StaffCorridorNorth'
SERVICE_SOUTH='SM_Mansion_StaffCorridorSouth'
MUD_NORTH='SM_Mansion_MudroomNorth'
LOCKERS_NORTH='SM_Mansion_StaffLockersNorth'
LOCKERS_WEST='SM_Mansion_StaffLockersWest'
SCULL_NORTH='SM_Mansion_StaffKitchenNorth'
PANTRY_EAST='SM_Mansion_MainPantryEast'


def service_room(plan,key):
    ground=plan['rooms']['G']
    stem,reference=SERVICE_ROOMS[key]
    record=next(row for row in ground['rooms'] if row[0]==key)
    x,y,width,depth=(round(value*100) for value in record[2:6])
    east,north=x+width,y+depth
    entry=SERVICE_ENTRIES[key]
    _,_,side,center,opening,_=next(row for row in ground['doors'] if row[:2]==[entry,key])
    lo,hi=round(center*100-opening*50,2),round(center*100+opening*50,2)
    entrance={'S':'north','N':'south','E':'west','W':'east'}[side]
    height=300 if key=='SERVICE' else 355
    top=380
    px='SM_Mansion_'+stem
    approach={'PUBLIC':'SM_Mansion_GuestGallerySlab','KITCHEN':'SM_Mansion_ShowKitchenFloor'}.get(entry)
    if approach is None:approach='SM_Mansion_'+SERVICE_ROOMS[entry][0]+'Floor'

    def wall(name,pieces,cuts=(),exterior=None,others=()):
        part=dict(name=name,pieces=pieces,cuts=list(cuts),finish='Plaster')
        if exterior:part['exterior']=exterior
        if others:part['others']=list(others)
        return part

    def north_south_opening(a,b,edge,top_height=220):
        return (a,edge-11,-6,b,edge+11,top_height)

    def east_west_opening(a,b,edge):
        return (edge-11,a,-6,edge+11,b,220)

    def east_facade(start,end):
        windows=[]
        for _,_,at,span,_ in (row for row in ground['windows'] if row[:2]==[key,'E']):
            half=round(span*50,2)
            station=round(at*100,2)
            # Native 230 cm window assemblies overlap the 220 cm wall reveal.
            head=310 if span==1.9 else 260
            windows.append((3599,station-half,90,3636,station+half,head))
        return wall(px+'East',[(3600,start,-5,3635,end,top),
                              (3605,start-2,-4,3630,start+2,top-1),
                              (3605,end-2,-4,3630,end+2,top-1)],windows,'east')

    exterior_east=east==3600 and key!='SERVICE'
    exterior_north=north==2800
    finish='Concrete' if key=='GARAGE' else 'Tile'
    floor_west=2415 if key=='SCULL' else x
    floor_east=east+25 if exterior_east else east
    floor_south=-35 if key=='GARAGE' else y
    floor_north=north+35 if exterior_north else north
    parts={
        'floor':dict(name=px+'Floor',pieces=[(floor_west,floor_south,-25,floor_east,floor_north,0)],finish=finish),
        'ceiling':dict(name=px+'Ceiling',pieces=[(x,floor_south,height,floor_east,floor_north,height+25)],finish='Plaster'),
    }
    if key=='SERVICE':
        from mansion_ground_stair import FITTED_PLAN_KEY, GROUND_STARTS
        fitted_stair=plan.get(FITTED_PLAN_KEY)
        stair_entries=GROUND_STARTS if fitted_stair else ((2460,2560),)
        north_top=top-1 if fitted_stair else top
        parts['floor'].update(pieces=[(2410,1000,-25,3400,1300,0)],
                              cuts=[(2415,1210,-26,2785,1301,1)],
                              others=['SM_Mansion_G_ServiceLanding','SM_Mansion_E2_Landing'])
        parts['ceiling'].update(pieces=[(2400,991,300,3385,1309,325)],others=[E2])
        parts['west']=dict(name=GALLERY)
        parts['east']=wall(px+'East',[(3580,1010,300,3620,1290,top),
                                     (3585,1008,301,3615,1012,top-1),
                                     (3585,1288,301,3615,1292,top-1)],
                          [(3580,1060,-6,3620,1240,250)],'east',(E2,))
        parts['north']=wall(SERVICE_NORTH,[(2400,1290,-5,3400,1310,north_top),(3400,1290,300,3600,1310,north_top)],
                            [north_south_opening(a,b,1300) for a,b in (*stair_entries,(2860,2960),(3300,3400))],others=(E2,))
        parts['south']=wall(SERVICE_SOUTH,[(2400,990,-5,3400,1010,top),(3400,990,300,3600,1010,top)],
                            [north_south_opening(2970,3070,1000)],others=(E2,))
    elif key=='GARAGE':
        parts['west']=dict(name='SM_Mansion_LibraryEast',others=[GALLERY])
        parts['north']=dict(name=SERVICE_SOUTH,others=[E2])
        parts['east']=east_facade(0,1000)
        bays=[north_south_opening(at-140,at+140,0,252) for at in (2610,3000,3390)]
        bays=[(a,-36,bottom,c,1,d) for a,_,bottom,c,_,d in bays]
        parts['south']=wall(px+'South',[(2400,-35,-5,3635,0,top),
                                        (2398,-29,-4,2402,-7,top-1)],bays,'south')
    elif key=='MUD':
        parts['south']=dict(name=SERVICE_NORTH,others=[E2])
        parts['north']=wall(MUD_NORTH,[(3100,1840,-5,3635,1860,top),
                                      (3098,1844,-4,3102,1856,top-1)],
                            [north_south_opening(3300,3400,1850)])
        parts['west']=wall(px+'West',[(3090,1310,-5,3110,1840,top),
                                      (3094,1308,-4,3106,1312,top-1),(3094,1838,-4,3106,1842,top-1)])
        parts['east']=east_facade(1310,1840)
    elif key=='LOCKERS':
        parts['south']=wall(px+'South',[(3000,1840,-5,3100,1860,top-1),
                                       (3098,1844,-4,3102,1856,top-1)],others=(MUD_NORTH,))
        parts['north']=wall(LOCKERS_NORTH,[(3000,2290,-5,3635,2310,top)],
                            [north_south_opening(3350,3450,2300)])
        parts['west']=wall(LOCKERS_WEST,[(2990,1860,-5,3010,2290,top-1),
                                        (2994,1858,-4,3006,1862,top-1),(2994,2288,-4,3006,2292,top-1)],
                           [east_west_opening(2000,2100,3000)])
        parts['east']=east_facade(1860,2290)
    elif key=='SCULL':
        parts['floor']['others']=['SM_Mansion_DiningRoomFloor']
        parts['ceiling'].update(pieces=[(2415,1850,355,3000,2300,380)],others=['SM_Mansion_DiningRoomCeiling'])
        parts['east']=dict(name=LOCKERS_WEST)
        parts['west']=dict(name='SM_Mansion_DiningRoomEast',cuts=[east_west_opening(2000,2100,2400)])
        parts['north']=wall(SCULL_NORTH,[(2800,2290,-5,3000,2310,top),
                                       (2798,2293,-4,2802,2307,top-1)],
                            [north_south_opening(2542.5,2657.5,2300),north_south_opening(2850,2950,2300)],
                            others=('SM_Mansion_ShowKitchenSouth',))
        parts['north']['flush_joint_planes']=((0,2800),)
        parts['south']=wall(px+'South',[(2400,1840,105,2809,1860,top),
                                       (2809,1840,105,3000,1860,top-1),(2810,1840,-5,3000,1860,105),
                                       (2400,1842,102,2812,1858,112),(2808,1842,-4,2814,1858,109)],
                            others=('SM_Mansion_B1_StairCore',))
        parts['south']['shared_guard']=(2810,105)
    else:
        parts['north']=wall(px+'North',[(x,2800,-5,floor_east,2835,top),
                                       (east-2,2806,-4,east+2,2830,top-1)],exterior='north')
        if key=='PANTRY':
            parts['west']=dict(name='SM_Mansion_ShowKitchenEast')
            parts['east']=wall(PANTRY_EAST,[(3190,2310,-5,3210,2800,top),
                                           (3194,2308,-4,3206,2312,top-1)])
            parts['south']=dict(name=SCULL_NORTH,others=[LOCKERS_NORTH],
                                cuts=[north_south_opening(2850,2950,2300)])
        else:
            parts['west']=dict(name=PANTRY_EAST)
            parts['south']=dict(name=LOCKERS_NORTH)
            parts['east']=east_facade(2310,2800)
    return dict(key=key,name=record[1],reference=reference,room=[x,y,east,north],approach=approach,entry_room=entry,
                floor=0,ceiling=height,door=[lo,hi],entrance=entrance,
                east_inset=24 if key=='SERVICE' else 12,parts=parts)
