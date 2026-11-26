"""Resolve fitted ground-floor rooms reached from the guest gallery."""

from mansion_basement_rooms_plan import BASEMENT_ENTRIES,BASEMENT_ROOMS,basement_room
from mansion_ground_stair import FITTED_PLAN_KEY, GROUND_STARTS, ROOF_EXIT, ROOF_STAIR_DECK, UPPER_DECK, upstairs_stair_walls
from mansion_lift_landings import GROUND_DECK, ROOF_LIFT_DECK, UPPER_LIFT_DECK
from mansion_roof_stair import roof_stair_house
from mansion_garden_stair import OPEN_FLAG as GARDEN_STAIR_OPEN, open_parapet
import mansion_poolhouse
from mansion_service_wing_plan import SERVICE_ENTRIES,SERVICE_ROOMS,service_room
from mansion_service_upstairs_plan import EAST_ENTRIES,SERVICE_UPSTAIRS,east_upstairs_room,garage_deck

ROOMS={
    'FOY':('FrontHall','mansion-front-hall'),
    'PUBLIC':('GuestGallery','mansion-guest-gallery'),
    'WC_G':('PowderRoom','mansion-powder-room'),
    'COAT':('CoatRoom','mansion-coat-room'),
    'LIB':('Library','mansion-library'),
    'GUEST':('GuestSuite','mansion-guest-suite'),
    'LIVING':('LivingRoom','mansion-living-room'),
    'DINING':('DiningRoom','mansion-dining-room'),
    'G_BATH':('GuestBath','mansion-guest-bath'),
    'G_DRESS':('GuestDressing','mansion-guest-dressing'),
    'KITCHEN':('ShowKitchen','mansion-show-kitchen'),
    'A_BED':('SuiteABedroom','mansion-suite-a-bedroom'),
    'A_BATH':('SuiteABath','mansion-suite-a-bath'),
    'A_DRESS':('SuiteADressing','mansion-suite-a-dressing'),
    'B_BED':('SuiteBBedroom','mansion-suite-b-bedroom'),
    'B_BATH':('SuiteBBath','mansion-suite-b-bath'),
    'B_DRESS':('SuiteBDressing','mansion-suite-b-dressing'),
    'D_BED':('SuiteDBedroom','mansion-suite-d-bedroom'),
    'D_BATH':('SuiteDBath','mansion-suite-d-bath'),
    'D_DRESS':('SuiteDDressing','mansion-suite-d-dressing'),
    'MASTER':('MasterBedroom','mansion-master-bedroom'),
    'M_BATH':('MasterBath','mansion-master-bath'),
    'M_DRESS':('MasterDressing','mansion-master-dressing'),
}
ROOMS.update(SERVICE_ROOMS)
ROOMS.update(SERVICE_UPSTAIRS)
ROOMS['G_SVC']=('GroundServiceStair','mansion-ground-service-stairs')
ROOMS['G_LIFT']=('GroundLiftLanding','mansion-ground-lift-lobby')
ROOMS['F1_SVC']=('UpstairsServiceStair','mansion-upstairs-service-stairs')
ROOMS['R_SVC']=('RoofServiceStair','mansion-roof-service-stairs')
ROOMS['F1_LIFT']=('UpperLiftLanding','mansion-upper-lift-lobby')
ROOMS['F_BACK']=('UpperServiceGallery','mansion-upper-service-gallery')
ROOMS['LAUNDRY']=('UpperLaundry','mansion-family-laundry')
ROOMS['CLEAN']=('Housekeeping','mansion-housekeeping')
ROOMS['SAFE_HALL']=('ControlledVestibule','mansion-controlled-vestibule')
ROOMS['PANIC']=('UpperSafeRoom','mansion-safe-room')
ROOMS['TER_E']=('UpperServiceTerrace','mansion-upper-service-terrace')
ROOMS['TER_F']=('FamilyTerrace','mansion-family-terrace-support')
ROOMS['R_WALK']=('RoofMaintenanceWalk','mansion-roof-walk')
ROOMS['R_TERR']=('FamilyRoofTerrace','mansion-family-roof-terrace')
ROOMS['R_SOUTH']=('SouthRoof','mansion-south-roof')
ROOMS['R_DECK']=('ServiceRoofTerrace','mansion-roof-service-terrace')
ROOMS['R_EAST']=('EastRoofTerrace','mansion-east-roof-terrace')
ROOMS['PLANT_R']=('RoofPlant','mansion-roof-plant')
ROOMS['R_LIFT']=('RoofLift','mansion-roof-lift')
YARD_STUDIES={
    'Y_DRIVE':('Driveway','mansion-driveway',(700,-3400,1300,-800)),
    'Y_COURT':('VisitorCourt','mansion-visitor-court',(100,-795,2200,0)),
    'Y_PARK':('VisitorParking','mansion-visitor-parking',(1500,-780,2150,-100)),
    'Y_GUARD':('GuardBooth','mansion-guard',(1325,-3250,1850,-2750)),
    'Y_ACCENTS':('GardenPlanting','mansion-landscape',(-2200,3150,3000,5300)),
    'Y_GATE':('DrivewayGate','mansion-gate',(530,-3400,1330,-2750)),
    'Y_LAWN':('NorthLawn','mansion-north-lawn',(-500,3720,3000,5600)),
    'Y_WALL':('EstateBoundary','mansion-boundary-wall',(-2400,-3230,6800,-1000)),
    'Y_ROAD':('ServiceRoad','mansion-staff-road',(3750,-700,6800,-100)),
    'Y_TERRACE':('GardenTerrace','mansion-garden-terrace',(400,2800,2900,3500)),
    'Y_POOL':('OutdoorPool','mansion-outdoor-pool',(-1710,3210,-90,3920)),
    'Y_POOLHOUSE':('PoolHouse','mansion-pool-house',(-1900,4200,-800,4800)),
    'Y_NEARBY':('NearbyHomes','mansion-nearby-homes',(-500,5450,6500,9000)),
    'Y_STEPS':('GardenStair','mansion-garden-stair',(2180,2800,2350,3690)),
    'Y_PAD':('Helipad','mansion-helipad',(4170,3770,6030,5630)),
}
NEARBY_HOUSE_SITES=((-2600,7150,-8,0),(4300,7800,-15,180))
ROOMS.update({key:values[:2] for key,values in YARD_STUDIES.items()})

GALLERY_WALL='SM_Mansion_GuestGalleryWalls'
STUDY_WALL='SM_Mansion_StudyNorth'
FOYER_WALL='SM_Mansion_FrontHallWest'
DIVIDER='SM_Mansion_PowderRoomEast'
GUEST_EAST='SM_Mansion_GuestSuiteEast'
LIVING_EAST='SM_Mansion_LivingRoomEast'
GUEST_NORTH='SM_Mansion_GuestSuiteNorth'
BATH_EAST='SM_Mansion_GuestBathEast'
DINING_NORTH='SM_Mansion_DiningRoomNorth'
ENTRY_ROOMS={'G_BATH':'GUEST','G_DRESS':'GUEST','KITCHEN':'DINING','A_BATH':'A_BED','A_DRESS':'A_BED',
             'B_BATH':'B_BED','B_DRESS':'B_BED','D_BATH':'D_BED','D_DRESS':'D_BED',
             'M_BATH':'MASTER','M_DRESS':'MASTER'}
ENTRY_ROOMS.update(SERVICE_ENTRIES)
ENTRY_ROOMS.update(EAST_ENTRIES)
ENTRY_ROOMS.update(BASEMENT_ENTRIES)
ENTRY_ROOMS['G_SVC']='SERVICE'
ENTRY_ROOMS['G_LIFT']='SERVICE'
ENTRY_ROOMS['F1_SVC']='F_SPINE'
ENTRY_ROOMS['R_SVC']='R_WALK'
ENTRY_ROOMS['F1_LIFT']='F_SPINE'
ENTRY_ROOMS['F_BACK']='F1_LIFT'
ENTRY_ROOMS['LAUNDRY']='F_BACK'
ENTRY_ROOMS['CLEAN']='F_BACK'
ENTRY_ROOMS['SAFE_HALL']='F_SPINE'
ENTRY_ROOMS['PANIC']='SAFE_HALL'
ENTRY_ROOMS['TER_E']='F_BACK'
ENTRY_ROOMS['TER_F']='FAM'
ENTRY_ROOMS['R_WALK']='R_SVC'
ENTRY_ROOMS['R_TERR']='R_WALK'
ENTRY_ROOMS['R_SOUTH']='R_WALK'
ENTRY_ROOMS['R_DECK']='R_TERR'
ENTRY_ROOMS['R_EAST']='R_DECK'
ENTRY_ROOMS['PLANT_R']='R_WALK'
ENTRY_ROOMS['R_LIFT']='R_WALK'


ROOMS.update(BASEMENT_ROOMS)


def gallery_floor_structure(plan):
    decks,bearings=[],[]
    for key in ('SCULL','LOCKERS','PANTRY'):
        room=service_room(plan,key)
        origin=(*room['room'][:2],0)
        base=room['parts']['ceiling']
        decks.append({**base,'folder':'Anterooms','origin':origin,'slots':('Plaster','Tile')})
        if key!='PANTRY':
            north=room['parts']['north']
            bearings.append({**north,'folder':'Anterooms','origin':origin,
                             'pieces':[(*box[:5],min(box[5],379)) for box in north['pieces']]})
    return decks,bearings


def driveway_gate_parts():
    masonry=[]
    metal=[]
    for x in (680,1320):
        # The end posts sit outside the clear 600 cm drive.
        left,right=(x-17,x+13) if x==680 else (x-10,x+18)
        masonry.extend(((left,-3230,-16,right,-3180,204),(left-2,-3232,204,right+2,-3178,210)))
    for left,right in ((691,700),(1300,1309)):
        near,far=-3198,-2903
        metal.extend(((left,near,29,right,far,36),(left,near,175,right,far,182),
                      (left,near,29,right,near+8,182),(left,far-8,29,right,far,182)))
        for y in range(near+15,far-9,11):
            metal.append((left+1,y,35,right-1,y+5,176))
        mount_right=right+2 if left==1300 else right
        mount_left=left-2 if left==691 else left
        for z in (52,150):
            if left==691:metal.append((689,near-4,z,mount_right,near+7,z+6))
            else:metal.append((mount_left,near-4,z,1314,near+7,z+6))
    return {'gateposts':dict(name='SM_Mansion_DrivewayGatePiers',finish='Concrete',pieces=masonry),
            'gates':dict(name='SM_Mansion_DrivewayGateLeaves',finish='Metal',pieces=metal)}


def upper_utility_bearing(plan,key):
    kitchen=describe_room(plan,'KITCHEN')
    wall=kitchen['parts']['south' if key=='LAUNDRY' else 'east']
    return {**wall,'folder':'Anterooms','origin':(*kitchen['room'][:2],0),
            'pieces':[(*box[:5],min(box[5],379)) for box in wall['pieces']]}


def controlled_vestibule_floor(plan):
    mudroom=service_room(plan,'MUD')
    origin=(*mudroom['room'][:2],0)
    deck={**mudroom['parts']['ceiling'],'folder':'Anterooms','origin':origin,'slots':('Plaster','Tile')}
    north=mudroom['parts']['north']
    bearing={**north,'folder':'Anterooms','origin':origin,
             'pieces':[(*box[:5],min(box[5],379)) for box in north['pieces']]}
    return deck,bearing


def service_terrace_decks(plan):
    decks,_=gallery_floor_structure(plan)
    utility=service_room(plan,'UTILITY')
    utility_deck={**utility['parts']['ceiling'],'folder':'Anterooms','origin':(*utility['room'][:2],0)}
    patched=[{**deck,'slots':('Plaster','Tile','Pavers'),'deck_patch':(3100,2235)} for deck in decks[1:]]
    return [*patched,{**utility_deck,'slots':('Plaster','Pavers'),'deck_patch':(3100,2235)}]


def service_terrace_bearing(plan,key):
    room=service_room(plan,key)
    wall=room['parts']['east']
    return {**wall,'folder':'Anterooms','origin':(*room['room'][:2],0),
            'pieces':[(*box[:5],min(box[5],379)) for box in wall['pieces']]}


def roof_walk_decks():
    def deck(name,left,right):
        return dict(name=name,pieces=[(left,1000,705,right,1300,740)],
                    slots=('Concrete','Plaster','Pavers'),finish='Concrete')
    return (deck('SM_Mansion_RoofWalkWestDeck',-25,2415),
            deck('SM_Mansion_RoofWalkEastDeck',2785,3635))


SOUTH_ROOF_MAINTENANCE_OPENING=(260,420)


def roof_walk_openings(plan,target):
    _,_,_,at,span,_=next(item for item in plan['rooms']['R']['doors'] if item[:2]==['R_WALK',target])
    opening=(round(at*100-span*50),round(at*100+span*50))
    return (opening,) if target=='R_TERR' else (opening,SOUTH_ROOF_MAINTENANCE_OPENING)


def plant_roof_openings(plan):
    doors=plan['rooms']['R']['doors']
    openings=[]
    for pair in (['R_WALK','PLANT_R'],['PLANT_R','R_EAST']):
        _,_,_,at,span,_=next(item for item in doors if item[:2]==pair)
        openings.append((round(at*100-span*50)-5,round(at*100+span*50)+5))
    return tuple(openings)


def roof_lift_opening(plan):
    _,_,_,at,span,_=next(row for row in plan['rooms']['R']['doors'] if row[:2]==['R_WALK','LIFT'])
    return round(at*100-span*50)-5,round(at*100+span*50)+5


def roof_walk_perimeter(opening=None,south_openings=(),plant_opening=None,lift_opening=None):
    cuts=[(lo,1281,734,hi,1301,846) for lo,hi in (part for part in (opening,plant_opening,lift_opening) if part)]
    cuts.extend((left,999,734,right,1019,846) for left,right in south_openings)
    return dict(name='SM_Mansion_RoofWalkPerimeter',finish='Concrete',pieces=[
        (-25,1000,735,2415,1018,845),(2785,1000,735,3635,1018,845),
        (-25,1282,735,2415,1300,845),(2785,1282,735,3635,1300,845),
        (-25,1011,735,-7,1289,845),(3617,1011,735,3635,1289,845),
    ],cuts=cuts,
        flush_joint_planes=((0,2415),(0,2785)))


def family_patio_roof_parts():
    roof=dict(name='SM_Mansion_FamilyPatioRoof',finish='Plaster',upper_finish='Concrete',
              pieces=[(1915,2315,680,2400,2800,705)],flush_joint_planes=((0,1915),(1,2315)))
    beams=dict(name='SM_Mansion_FamilyPatioRoofBeams',finish='Concrete',
               pieces=[(1908,y-10,655,2404,y+10,685) for y in (2340,2560,2780)])
    return roof,beams


EAST_CANOPY_BEAMS=(2270,2530,2760)


def east_patio_roof_parts():
    roof=dict(name='SM_Mansion_EastPatioCanopy',finish='Plaster',upper_finish='Concrete',
              pieces=[(3110,2235,680,3620,2800,705)],flush_joint_planes=((0,3110),(1,2235)))
    frame=dict(name='SM_Mansion_EastPatioFrame',finish='Concrete',
               pieces=[(3103,y-15,650,3600,y+15,685) for y in EAST_CANOPY_BEAMS]+
                      [(3570,y-15,375,3600,y+15,685) for y in EAST_CANOPY_BEAMS])
    return roof,frame


def east_canopy_neighbors(plan):
    gallery=next(deck for deck in service_roof_decks(plan) if deck['name']=='SM_Mansion_UpperServiceGalleryCeiling')
    room=describe_room(plan,'PANIC')
    safe=room['parts']['ceiling']
    return ({**gallery,'flush_joint_planes':(*gallery['flush_joint_planes'],(0,3110))},
            {**safe,'folder':'Anterooms','origin':(*room['room'][:2],room['floor']),
             'flush_joint_planes':(*safe['flush_joint_planes'],(1,2235))})


def roof_route_guards(plan,rooms):
    route=[]
    for key in rooms:
        room=describe_room(plan,key)
        route.append({**room['parts']['edge'],'folder':'Anterooms','origin':(*room['room'][:2],room['floor'])})
    return route


def south_roof_decks():
    return tuple(dict(name=f'SM_Mansion_SouthRoof{side}Deck',finish='Concrete',slots=('Concrete','Plaster','Pavers'),
                      pieces=[(left,0,705,right,1000,740)])
                 for side,left,right in (('West',0,610),('East',1190,3635)))


def service_roof_opening(plan):
    _,_,_,at,span,_=next(item for item in plan['rooms']['R']['doors'] if item[:2]==['R_TERR','R_DECK'])
    return round(at*100-span*50),round(at*100+span*50)


def service_roof_decks(plan):
    decks=[]
    for key in ('LAUNDRY','CLEAN','F_BACK'):
        room=describe_room(plan,key)
        part=room['parts']['ceiling']
        boxes=part['pieces']
        if key=='F_BACK':boxes=[(2800,*box[1:]) for box in boxes]
        decks.append({**part,'pieces':boxes,'folder':'Anterooms','upper_finish':'Pavers',
                      'origin':(*room['room'][:2],room['floor']),
                      'flush_joint_planes':((0,2380),(0,2395),(0,2800),(1,2400),(2,740))})
    return decks


ENTRY_SKYLIGHTS=tuple((x,y) for x in (755,1045) for y in (140,380,620,860))


def entry_skylight_structure():
    return dict(name='SM_Mansion_EntrySkylightCurbs',finish='Concrete',pieces=[
        (610,0,715,1190,1000,740),
        (600,0,693,620,1000,716),(1180,0,693,1200,1000,716),
    ],cuts=[(x-96,y-105,714,x+96,y+105,741) for x,y in ENTRY_SKYLIGHTS],
        flush_joint_planes=((0,610),(0,1190),(1,1000),(2,740)))


def gallery_west_opening(plan,target):
    _,_,_,mid,width,_=next(row for row in plan['rooms']['F1']['doors'] if row[:2]==['F_BACK',target])
    return round(mid*100-width*50),round(mid*100+width*50)


def describe_room(plan,key):
    room=_describe_room(plan,key)
    if steps:=plan.get('mansion_active_crawlspaces'):
        from mansion_service_crawlspaces import CRAWLSPACES,wall_with_opening
        by_mesh={CRAWLSPACES[step].wall_mesh:CRAWLSPACES[step] for step in steps}
        room['parts']={side:wall_with_opening(part,by_mesh[part.get('name')]) if part.get('name') in by_mesh else part
                       for side,part in room['parts'].items()}
    return room


def _describe_room(plan,key):
    if key in YARD_STUDIES:
        name,reference,bounds=YARD_STUDIES[key]
        left,_,right,_=bounds
        parts={}
        if key=='Y_GUARD':
            parts['floor']=dict(name='SM_Mansion_GuardBoothFloor',finish='Concrete',
                pieces=[(1374,-3188,-28,1786,-2910,0)],flush_joint_planes=((1,-2910),(2,0)))
        if key=='Y_GATE':
            parts.update(driveway_gate_parts())
        if key=='Y_NEARBY':
            for index,(x,y,z,_) in enumerate(NEARBY_HOUSE_SITES,1):
                parts['base'+str(index)]=dict(name=f'SM_MansionNearbyHouse{index}Footing',finish='Concrete',
                    pieces=[(x-640,y-434,z-70,x+640,y+434,z)],flush_joint_planes=((2,z),))
        floor,ceiling=(mansion_poolhouse.FLOOR,mansion_poolhouse.CEILING) if key=='Y_POOLHOUSE' else (0,None)
        return dict(key=key,name=name,reference=reference,room=bounds,floor=floor,ceiling=ceiling,
                    door=(left,right),entrance='south',level='Outside',parts=parts)
    if key=='PUBLIC':
        room,=[row for row in plan['rooms']['G']['rooms'] if row[0]=='PUBLIC']
        assert room[2:6]==[0,10,24,3]
        return dict(key=key,name='Guest gallery',reference=ROOMS[key][1],room=[0,1000,2400,1300],
                    approach='Front hall',entry_room='FOY',floor=0,ceiling=355,door=[907.5,1092.5],
                    entrance='south',parts={'floor':dict(name='SM_Mansion_GuestGallerySlab',finish='Marble')},level='G')
    if key=='FOY':
        room,=[row for row in plan['rooms']['G']['rooms'] if row[0]=='FOY']
        assert room[2:6]==[6,0,10,10]
        entrance,=[row for row in plan['rooms']['G']['doors'] if row[:3]==['FOY','OUT','S']]
        window,=[row for row in plan['rooms']['G']['windows'] if row[:2]==['FOY','S']]
        door_center,window_center=round(entrance[3]*100),round(window[2]*100)
        upper_band=dict(name='SM_Mansion_FrontHallSouth',folder='FrontHall',origin=(600,0,0),
                        finish='Plaster',exterior='south',slots=('Concrete','Plaster'),
                        pieces=[(600,-35,-5,1600,0,385),(610,-35,385,1190,0,720),
                                (610,-20,715,1190,8,720),(1190,-18,385,1200,-2,715),
                                (600,-29,385,610,-6,705)],
                        cuts=[(door_center-90,-36,-6,door_center+90,1,250),
                              (window_center-100,-36,60,window_center+100,1,280)],
                        flush_joint_planes=((0,610),(0,1190),(2,720)))
        parts={'floor':dict(name='SM_Mansion_FrontHallSlab',finish='Marble'),
               'north':dict(name='SM_Mansion_FrontHallNorth'),
               'south':dict(name='SM_Mansion_FrontHallSouth'),
               'west':dict(name='SM_Mansion_FrontHallWest'),
               'east':dict(name='SM_Mansion_FrontHallEast'),
               'upperband':upper_band,
               'ceiling':dict(name='SM_Mansion_UpperBridge',finish='Plaster')}
        return dict(key=key,name='Front hall',reference=ROOMS[key][1],room=[600,0,1600,1000],
                    approach='E1 arrival paving',entry_room='E1',floor=0,ceiling=355,
                    door=[855,1025],entrance='south',parts=parts,level='G')
    if key=='F1_LIFT':
        record=plan['rooms']['F1']
        row,=[row for row in record['rooms'] if row[0]=='LIFT']
        x,y,width,depth=(round(n*100) for n in row[2:6])
        east,north=x+width,y+depth
        floor=round(record['z']*100)
        roof=round(plan['rooms']['R']['z']*100)
        hall=east_upstairs_room(plan,'F_SPINE')
        doors=[]
        for a,b in (('F_SPINE','LIFT'),('LIFT','F_BACK')):
            opening,=[row for row in record['doors'] if row[:2]==[a,b]]
            midpoint,half=opening[3]*100,opening[4]*50
            doors.append((midpoint-half,midpoint+half))
        front,rear=doors
        parts={
            'floor':UPPER_LIFT_DECK,
            'north':dict(name='SM_Mansion_UpperLiftNorth',finish='Plaster',
                         pieces=[(2809,north-10,floor-5,east+4,north+10,roof-20)],
                         cuts=[(rear[0],north-11,floor-6,rear[1],north+11,floor+216)]),
            'east':dict(name='SM_Mansion_UpperLiftEast',finish='Plaster',
                        pieces=[(east-10,y+8,floor-5,east+10,north-8,roof-20)]),
            'south':hall['parts']['north'],
            'west':dict(name='SM_Mansion_UpstairsServiceStairEast',others=['SM_Mansion_GroundServiceStairEast']),
            'ceiling':ROOF_LIFT_DECK,
        }
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,east,north],
                    entry_room='F_SPINE',approach=hall['parts']['floor']['name'],floor=floor,ceiling=roof-25,
                    door=front,entrance='south',level='F1',parts=parts,rear_opening=rear)
    if key=='F_BACK':
        level=plan['rooms']['F1']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        east,north=x+width,y+depth
        lift=describe_room(plan,'F1_LIFT')
        floor=lift['floor']
        ceiling=lift['ceiling']
        base,top=floor-5,ceiling+5
        decks,_=gallery_floor_structure(plan)
        west=dict(name='SM_Mansion_UpperServiceGalleryWest',finish='Plaster',
                  pieces=[(x-10,y+8,base,x+10,north+10,top)])
        west['cuts']=[(x-11,lo,floor-6,x+11,hi,floor+220)
                      for room in ('LAUNDRY','CLEAN') if plan.get(f'mansion_{room.lower()}_portal_fitted')
                      for lo,hi in (gallery_west_opening(plan,room),)]
        east_wall=dict(name='SM_Mansion_UpperServiceGalleryEast',finish='Plaster',
                       pieces=[(east-10,y+8,base,east+10,north+10,top)])
        if plan.get('mansion_ter_e_portal_fitted'):
            _,_,_,at,span,_=next(item for item in level['doors'] if item[:2]==['F_BACK','TER_E'])
            east_wall['cuts']=[(east-11,round(at*100-span*50),floor-6,
                                east+11,round(at*100+span*50),floor+212)]
        parts={
            'floor':{'name':decks[0]['name'],'others':[deck['name'] for deck in decks[1:]],'finish':'Tile'},
            'north':dict(name='SM_Mansion_UpperServiceGalleryNorth',finish='Plaster',exterior='north',
                         pieces=[(x-10,north,base,east+10,north+35,top)]),
            'east':east_wall,
            'south':lift['parts']['north'],
            'west':west,
            'ceiling':dict(name='SM_Mansion_UpperServiceGalleryCeiling',finish='Plaster',
                           upper_finish='Concrete',pieces=[(x-10,y,ceiling,east+10,north+35,ceiling+25)],
                           flush_joint_planes=((1,y),)),
        }
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,east,north],
                    entry_room='F1_LIFT',approach=UPPER_LIFT_DECK['name'],shared_frame='MansionRoomFrame_F1_LIFT_Rear',
                    floor=floor,ceiling=ceiling,door=lift['rear_opening'],entrance='south',level='F1',parts=parts)
    if key=='LAUNDRY':
        level=plan['rooms']['F1']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        east,north=x+width,y+depth
        gallery=describe_room(plan,'F_BACK')
        floor,ceiling=gallery['floor'],gallery['ceiling']
        base,top=floor-5,ceiling+5
        kitchen='SM_Mansion_ShowKitchenCeiling'
        parts={
            'floor':dict(name='SM_Mansion_StaffKitchenCeiling',finish='Tile',
                         others=['SM_Mansion_DiningRoomCeiling',kitchen]),
            'north':dict(name='SM_Mansion_UpperLaundryNorth',finish='Plaster',
                         pieces=[(2410,north-10,base,east-8,north+10,top)]),
            'east':{**gallery['parts']['west'],'folder':'Anterooms','origin':(*gallery['room'][:2],floor)},
            'south':dict(name='SM_Mansion_UpstairsServiceStairNorth',others=['SM_Mansion_UpstairsServiceStairEast',
                        'SM_Mansion_UpstairsServiceStairWest','SM_Mansion_GroundServiceStairEast']),
            'west':dict(name='SM_Mansion_UpperLaundryWest',finish='Plaster',others=['SM_Mansion_UpperWalls'],
                        pieces=[(2390,y,705,2415,2315,top),(2390,2315,base,2415,north+10,top),
                                (2385,1950,440,2415,2150,660)],
                        flush_joint_planes=((0,2415),(1,1950),(1,2150),(1,2315),(2,440),(2,660),(2,705))),
            'ceiling':dict(name='SM_Mansion_UpperLaundryCeiling',finish='Plaster',upper_finish='Concrete',
                           pieces=[(2395,y,ceiling,east,north,ceiling+25)],
                           flush_joint_planes=((0,east),(1,north))),
        }
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,east,north],
                    entry_room='F_BACK',approach='SM_Mansion_StaffKitchenCeiling',floor=floor,ceiling=ceiling,
                    door=gallery_west_opening(plan,key),entrance='east',west_inset=20,level='F1',parts=parts)
    if key=='CLEAN':
        level=plan['rooms']['F1']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        east,north=x+width,y+depth
        gallery=describe_room(plan,'F_BACK')
        floor,ceiling=gallery['floor'],gallery['ceiling']
        base,top=floor-5,ceiling+5
        parts={
            'floor':dict(name='SM_Mansion_ShowKitchenCeiling',finish='Oak'),
            'north':dict(name='SM_Mansion_HousekeepingNorth',finish='Plaster',exterior='north',
                         pieces=[(x-10,north,base,east,north+35,top)]),
            'east':{**gallery['parts']['west'],'folder':'Anterooms','origin':(*gallery['room'][:2],floor)},
            'south':describe_room(plan,'LAUNDRY')['parts']['north'],
            'west':dict(name='SM_Mansion_HousekeepingWest',finish='Plaster',exterior='west',
                        pieces=[(x-20,y-9,base,x+15,north+8,top)]),
            'ceiling':dict(name='SM_Mansion_HousekeepingCeiling',finish='Plaster',upper_finish='Concrete',
                           pieces=[(x-20,y,ceiling,east,north+35,ceiling+25)],
                           flush_joint_planes=((0,east),(1,y))),
        }
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,east,north],
                    entry_room='F_BACK',approach='SM_Mansion_MainPantryCeiling',floor=floor,ceiling=ceiling,
                    door=gallery_west_opening(plan,key),entrance='east',west_inset=19,level='F1',parts=parts)
    if key=='SAFE_HALL':
        level=plan['rooms']['F1']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        east,north=x+width,y+depth
        hall=describe_room(plan,'F_SPINE')
        floor,ceiling=hall['floor'],hall['ceiling']
        base,top=floor-5,ceiling+5
        _,_,_,mid,span,_=next(record for record in level['doors'] if record[:2]==['F_SPINE',key])
        deck,_=controlled_vestibule_floor(plan)
        rear=dict(name='SM_Mansion_ControlledVestibuleNorth',finish='Plaster',
                  pieces=[(x-10,north-10,base,east+35,north+10,top)])
        if plan.get('mansion_panic_portal_fitted'):
            _,_,_,doorway,width,_=next(record for record in level['doors'] if record[:2]==[key,'PANIC'])
            rear['cuts']=[(round(doorway*100-width*50),north-11,floor-6,
                           round(doorway*100+width*50),north+11,floor+220)]
        parts={
            'floor':dict(name=deck['name'],finish='Tile'),
            'north':rear,
            'east':dict(name='SM_Mansion_ControlledVestibuleEast',finish='Plaster',exterior='east',
                        pieces=[(east,y+10,base,east+35,north-10,top)],
                        flush_joint_planes=((1,y+10),(1,north-10))),
            'south':hall['parts']['north'],
            'west':describe_room(plan,'F1_LIFT')['parts']['east'],
            'ceiling':dict(name='SM_Mansion_ControlledVestibuleCeiling',finish='Plaster',upper_finish='Concrete',
                           pieces=[(x,y+8,ceiling,east+35,north+10,ceiling+25)],
                           flush_joint_planes=((1,y+8),)),
        }
        parts['east']['cuts']=[(east-1,round(at*100)-40,floor+165,east+36,round(at*100)+40,floor+245)
                              for owner,side,at,span,_ in level['windows']
                              if (owner,side)==(key,'E') and span==.8]
        door=(round(mid*100-span*50),round(mid*100+span*50))
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,east,north],
                    entry_room='F_SPINE',approach=hall['parts']['floor']['name'],floor=floor,ceiling=ceiling,
                    door=door,entrance='south',level='F1',parts=parts)
    if key=='PANIC':
        level=plan['rooms']['F1']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        east,north=x+width,y+depth
        hall=describe_room(plan,'SAFE_HALL')
        floor,ceiling=hall['floor'],hall['ceiling']
        base,top=floor-5,ceiling+5
        _,_,_,mid,span,_=next(record for record in level['doors'] if record[:2]==['SAFE_HALL',key])
        parts={
            'floor':dict(name='SM_Mansion_StaffLockersCeiling',finish='Tile'),
            'north':dict(name='SM_Mansion_UpperSafeRoomNorth',finish='Plaster',exterior='north',
                         pieces=[(x-8,north,base,east+35,north+35,top)]),
            'east':dict(name='SM_Mansion_UpperSafeRoomEast',finish='Plaster',exterior='east',
                        pieces=[(east,y+10,base,east+35,north,top)],
                        flush_joint_planes=((1,y+10),(1,north))),
            'south':{**hall['parts']['north'],'folder':'Anterooms','origin':(*hall['room'][:2],floor)},
            'west':describe_room(plan,'F_BACK')['parts']['east'],
            'ceiling':dict(name='SM_Mansion_UpperSafeRoomCeiling',finish='Plaster',upper_finish='Concrete',
                           pieces=[(x,y+10,ceiling,east+35,north+35,ceiling+25)],
                           flush_joint_planes=((1,y+10),)),
        }
        door=(round(mid*100-span*50),round(mid*100+span*50))
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,east,north],
                    entry_room='SAFE_HALL',approach=hall['parts']['floor']['name'],floor=floor,ceiling=ceiling,
                    door=door,entrance='south',level='F1',parts=parts)
    if key=='TER_E':
        level=plan['rooms']['F1']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        east,north=x+width,y+depth
        gallery=describe_room(plan,'F_BACK')
        floor=gallery['floor']
        _,_,_,mid,span,_=next(record for record in level['doors'] if record[:2]==['F_BACK',key])
        curb=floor+100
        edge=dict(name='SM_Mansion_ServiceTerraceParapet',finish='Concrete',pieces=[
            (east-1,y+35,floor-5,east+23,north+8,curb),
            (east-4,y+35,curb,east+25,north+11,curb+5),
            (x-2,north,floor-5,east+22,north+23,curb),
            (x-2,north-3,curb,east+25,north+25,curb+5),
        ])
        door=(round(mid*100-span*50),round(mid*100+span*50))
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,east,north],
                    entry_room='F_BACK',floor=floor,door=door,entrance='west',level='F1',
                    ceiling=680,parts={'pave':{},'edge':edge,'ceiling':east_patio_roof_parts()[0],
                           'walk':{**gallery['parts']['east'],'folder':'Anterooms','origin':(*gallery['room'][:2],floor)}})
    if key=='TER_F':
        floor=round(plan['rooms']['F1']['z']*100)
        edge=dict(name='SM_Mansion_FamilyTerraceParapet',finish='Concrete',pieces=[
            (1913,2790,floor-5,2392,2810,floor+100),
            (1912,2788,floor+100,2393,2812,floor+105)])
        if plan.get(GARDEN_STAIR_OPEN):
            edge=open_parapet(edge)
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[1915,2300,2390,2800],
                    entry_room='FAM',floor=floor,door=(2060,2240),entrance='south',level='F1',ceiling=680,
                    parts={'floor':dict(name='SM_Mansion_ShowKitchenCeiling',finish='Pavers'),
                           'ceiling':family_patio_roof_parts()[0],
                           'edge':edge})
    if key=='R_WALK':
        level=plan['rooms']['R']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        terrace_opening=roof_walk_openings(plan,'R_TERR')[0] if plan.get('mansion_r_terr_portal_fitted') else None
        south_openings=roof_walk_openings(plan,'R_SOUTH') if plan.get('mansion_r_south_portal_fitted') else ()
        plant_opening=plant_roof_openings(plan)[0] if plan.get('mansion_plant_r_portal_fitted') else None
        lift_opening=roof_lift_opening(plan) if plan.get('mansion_r_lift_portal_fitted') else None
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,x+width,y+depth],
                    entry_room='R_SVC',floor=round(level['z']*100),door=ROOF_EXIT,entrance='north',level='R',
                    parts={'pave':{},'edge':roof_walk_perimeter(terrace_opening,south_openings,plant_opening,lift_opening),'walk':{}},
                    terrace_opening=terrace_opening,south_openings=south_openings,plant_opening=plant_opening,
                    lift_opening=lift_opening)
    if key=='R_TERR':
        level=plan['rooms']['R']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        _,_,_,at,span,_=next(item for item in level['doors'] if item[:2]==['R_WALK',key])
        opening=(round(at*100-span*50),round(at*100+span*50))
        # The northeast wall of the housekeeping room already occupies the last edge strip.
        east=x+width-20
        north=y+depth
        deck=dict(name='SM_Mansion_FamilyRoofTerraceDeck',finish='Concrete',slots=('Concrete','Plaster','Pavers'),
                  pieces=[(x,y,705,east,north,740)])
        perimeter=dict(name='SM_Mansion_FamilyRoofTerracePerimeter',finish='Concrete',pieces=[
            (x,y,735,x+18,north,845),(east-18,y,735,east,north,845),(x,north-18,735,east,north,845),
        ],flush_joint_planes=((0,east),))
        service_opening=service_roof_opening(plan) if plan.get('mansion_r_deck_portal_fitted') else None
        if service_opening:
            perimeter['cuts']=[(east-19,service_opening[0],734,east+1,service_opening[1],846)]
        south_openings=roof_walk_openings(plan,'R_SOUTH') if plan.get('mansion_r_south_portal_fitted') else ()
        main=describe_room(plan,'R_WALK')
        access={**roof_walk_perimeter(opening,south_openings,main['plant_opening'],main['lift_opening']),
                'folder':'Anterooms','origin':(0,1000,740)}
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,x+width,y+depth],
                    entry_room='R_WALK',floor=round(level['z']*100),door=opening,entrance='south',level='R',
                    parts={'bearing':{},'pave':deck,'edge':perimeter,'walk':access},service_opening=service_opening)
    if key=='R_SOUTH':
        level=plan['rooms']['R']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        openings=roof_walk_openings(plan,key)
        family_opening=roof_walk_openings(plan,'R_TERR')[0] if plan.get('mansion_r_terr_portal_fitted') else None
        main=describe_room(plan,'R_WALK')
        access={**roof_walk_perimeter(family_opening,openings,main['plant_opening'],main['lift_opening']),
                'folder':'Anterooms','origin':(0,1000,740)}
        guards=dict(name='SM_Mansion_SouthRoofPerimeter',finish='Concrete',pieces=[
            (0,0,735,18,1000,845),(592,0,735,610,1000,845),(0,0,735,610,18,845),
            (1190,0,735,1208,1000,845),(3617,0,735,3635,1000,845),(1190,0,735,3635,18,845),
        ],flush_joint_planes=((1,1000),))
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,x+width,y+depth],
                    entry_room='R_WALK',floor=round(level['z']*100),door=openings[0],entrance='north',level='R',
                    parts={'pave':{},'edge':guards,'walk':access,'glazing':entry_skylight_structure()},openings=openings)
    if key=='R_DECK':
        level=plan['rooms']['R']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        opening=service_roof_opening(plan)
        family=describe_room(plan,'R_TERR')
        access={**family['parts']['edge'],'folder':'Anterooms','origin':(*family['room'][:2],family['floor'])}
        west=x-20
        east,north=x+width,y+depth
        # The stair enclosure and its overhang occupy the first strip south of the terrace.
        front=y+30
        filler=dict(name='SM_Mansion_ServiceRoofTerraceSill',finish='Concrete',slots=('Concrete','Plaster','Pavers'),
                    pieces=[(west,1870,705,2395,2400,740)])
        guard=dict(name='SM_Mansion_ServiceRoofTerracePerimeter',finish='Concrete',pieces=[
            (west,front,735,east,front+18,845),(east-18,front,735,east,north,845),
            (west,north-18,735,east,north,845),
        ],flush_joint_planes=((0,west),))
        east_opening=None
        if plan.get('mansion_r_east_portal_fitted'):
            _,_,_,at,span,_=next(item for item in level['doors'] if item[:2]==[key,'R_EAST'])
            east_opening=(round(at*100-span*50),round(at*100+span*50))
            guard['pieces'][1]=(east-18,front,735,east+10,north,845)
            guard['cuts']=[(east-19,east_opening[0],734,east+11,east_opening[1],846)]
            guard['flush_joint_planes']+=((0,east+10),(1,front))
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[west,front,east,north],
                    entry_room='R_TERR',floor=round(level['z']*100),door=opening,entrance='west',level='R',
                    parts={'pave':filler,'edge':guard,'walk':access},east_opening=east_opening)
    if key=='R_EAST':
        level=plan['rooms']['R']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        _,_,_,at,span,_=next(item for item in level['doors'] if item[:2]==['R_DECK',key])
        opening=(round(at*100-span*50),round(at*100+span*50))
        east,north=x+width+20,y+depth
        deck=dict(name='SM_Mansion_EastRoofTerraceDeck',finish='Concrete',slots=('Concrete','Plaster','Pavers'),
                  pieces=[(3110,y,705,east,north,740)],flush_joint_planes=((0,3110),))
        guard=dict(name='SM_Mansion_EastRoofTerracePerimeter',finish='Concrete',pieces=[
            (3110,y,735,east,y+18,845),(east-18,y,735,east,north,845),
            (3110,north-18,735,east,north,845),
        ],flush_joint_planes=((0,3110),))
        plant_opening=plant_roof_openings(plan)[1] if plan.get('mansion_plant_r_portal_fitted') else None
        if plant_opening:
            lo,hi=plant_opening
            guard['cuts']=[(lo,y-1,734,hi,y+19,846)]
        service=describe_room(plan,'R_DECK')
        access={**service['parts']['edge'],'folder':'Anterooms','origin':(*service['room'][:2],service['floor'])}
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,x+width,y+depth],
                    entry_room='R_DECK',floor=round(level['z']*100),door=opening,entrance='west',level='R',
                    parts={'bearing':{},'pave':deck,'edge':guard,'walk':access},plant_opening=plant_opening)
    if key=='PLANT_R':
        level=plan['rooms']['R']
        row,=[item for item in level['rooms'] if item[0]==key]
        x,y,width,depth=(round(value*100) for value in row[2:6])
        # Allow 5 cm of jamb on each side of the specified clear doorway width.
        opening,rear=plant_roof_openings(plan)
        east,north=x+width,y+depth
        z=round(level['z']*100)
        ceiling=z+280
        base,top=z-5,ceiling+5

        def wall(side,box,finish='Plaster',cuts=()):
            return dict(name='SM_Mansion_RoofPlant'+side.title(),finish=finish,
                        pieces=[box],cuts=cuts,flush_joint_planes=((1,y+20),(1,north-20)))

        parts={
            'floor':dict(name='SM_Mansion_RoofPlantFloor',finish='Concrete',slots=('Plaster','Concrete'),
                         pieces=[(x,y,705,east+35,north,z)],
                         flush_joint_planes=((1,y),(1,north),(2,z))),
            'north':wall('north',(x,north-20,base,east+35,north,top),
                         cuts=[(rear[0],north-21,z-6,rear[1],north+1,z+220)]),
            'east':wall('east',(east,y+20,base,east+35,north-20,top),'Concrete'),
            'south':wall('south',(x,y,base,east+35,y+20,top),
                         cuts=[(opening[0],y-1,z-6,opening[1],y+21,z+220)]),
            'west':wall('west',(x,y+20,base,x+20,north-20,top)),
            'ceiling':dict(name='SM_Mansion_RoofPlantCeiling',finish='Plaster',upper_finish='Concrete',
                           pieces=[(x,y,ceiling,east+35,north,ceiling+25)]),
        }
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x+20,y+20,east,north-20],
                    entry_room='R_WALK',approach='SM_Mansion_RoofWalkEastDeck',floor=z,ceiling=ceiling,
                    door=opening,rear_opening=rear,entrance='south',level='R',parts=parts)
    if key=='R_LIFT':
        level=plan['rooms']['R']
        row,=[item for item in level['rooms'] if item[0]=='LIFT']
        _,_,x,y,width,depth,_=row
        west,south,east,north=(round(value*100) for value in (x,y,x+width,y+depth))
        z=round(level['z']*100)
        ceiling=z+275
        low,high=z-5,ceiling+5
        opening=roof_lift_opening(plan)
        walls=dict(
            north=[(2815,north-20,low,east,north,high)],
            south=[(west-6,south,low,east,south+20,high)],
            west=[(west-6,south+20,low,2815,1370,high)],
        )
        parts={side:dict(name=f'SM_Mansion_RoofLift{side.title()}',finish='Concrete',pieces=pieces,
                         flush_joint_planes=((1,south+20),(1,north-20),(0,east)))
               for side,pieces in walls.items()}
        parts['south']['cuts']=[(opening[0],south-1,z-6,opening[1],south+21,z+220)]
        parts['west']['others']=['SM_Mansion_RoofStairEast']
        parts['west']['flush_joint_planes']+=((1,1370),)
        parts['east']=describe_room(plan,'PLANT_R')['parts']['west']
        parts['floor']=ROOF_LIFT_DECK
        parts['ceiling']=dict(name='SM_Mansion_RoofLiftCeiling',finish='Plaster',upper_finish='Concrete',
                              pieces=[(west-6,south,ceiling,east,1327,ceiling+25),
                                      (2823,1327,ceiling,east,north,ceiling+25)],
                              flush_joint_planes=((0,2823),(0,east),(1,1327)))
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],
                    room=[west+20,south+20,east,north-20],floor=z,ceiling=ceiling,
                    entry_room='R_WALK',approach='SM_Mansion_RoofWalkEastDeck',
                    door=opening,entrance='south',level='R',parts=parts)
    if key=='R_SVC':
        roof=plan['rooms']['R']
        row,=[row for row in roof['rooms'] if row[0]=='SVC']
        x,y,width,depth=(round(value*100) for value in row[2:6])
        z=round(roof['z']*100)
        parts=dict(floor=ROOF_STAIR_DECK,**roof_stair_house())
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,x+width,y+depth],
                    entry_room='R_WALK',approach=ROOF_STAIR_DECK['name'],floor=z,ceiling=1015,
                    door=ROOF_EXIT,entrance='south',level='R',parts=parts)
    if key=='F1_SVC':
        upper=plan['rooms']['F1']
        row,=[row for row in upper['rooms'] if row[0]=='SVC']
        x,y,width,depth=(round(value*100) for value in row[2:6])
        floor=round(upper['z']*100)
        hall=east_upstairs_room(plan,'F_SPINE')
        parts=dict(floor=UPPER_DECK,ceiling=ROOF_STAIR_DECK,**upstairs_stair_walls(hall['parts']['north']))
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,x+width,y+depth],
                    entry_room='F_SPINE',approach=hall['parts']['floor']['name'],floor=floor,ceiling=floor+300,
                    door=GROUND_STARTS[0],entrance='south',level='F1',parts=parts)
    if key=='G_LIFT':
        ground=plan['rooms']['G']
        row,=[row for row in ground['rooms'] if row[0]=='LIFT']
        x,y,width,depth=(round(value*100) for value in row[2:6])
        doorway,=[row for row in ground['doors'] if row[:2]==['SERVICE','LIFT']]
        center,half=doorway[3]*100,doorway[4]*50
        hall=service_room(plan,'SERVICE')
        mud=service_room(plan,'MUD')
        lockers=service_room(plan,'LOCKERS')
        kitchen=service_room(plan,'SCULL')
        parts={
            'floor':GROUND_DECK,
            'north':dict(name=kitchen['parts']['south']['name'],others=[lockers['parts']['south']['name']]),
            'east':mud['parts']['west'],
            'south':hall['parts']['north'],
            'west':dict(name='SM_Mansion_GroundServiceStairEast',others=['SM_Mansion_B1_StairCore']),
            'ceiling':UPPER_LIFT_DECK,
        }
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,x+width,y+depth],
                    entry_room='SERVICE',approach=hall['parts']['floor']['name'],floor=0,ceiling=355,
                    door=(center-half,center+half),entrance='south',level='G',parts=parts)
    if key=='G_SVC':
        hall=service_room(plan,'SERVICE')
        row,=[row for row in plan['rooms']['G']['rooms'] if row[0]=='SVC']
        x,y,width,depth=(round(value*100) for value in row[2:6])
        parts={
            'north':dict(name='SM_Mansion_GroundServiceStairNorth',finish='Concrete',
                         pieces=[(2419,1831,100,2781,1840,385)],
                         flush_joint_planes=((0,2419),(0,2781),(1,1840))),
            'east':dict(name='SM_Mansion_GroundServiceStairEast',finish='Concrete',
                        pieces=[(2781,1300,100,2809,1859,385)],flush_joint_planes=((0,2781),)),
            'south':hall['parts']['north'],
            'west':dict(name='SM_Mansion_GroundServiceStairWest',finish='Concrete',
                        pieces=[(2391,1300,100,2419,1859,385)],flush_joint_planes=((0,2419),)),
            'ceiling':UPPER_DECK,
        }
        return dict(key=key,name=ROOMS[key][0],reference=ROOMS[key][1],room=[x,y,x+width,y+depth],
                    entry_room='SERVICE',approach=hall['parts']['floor']['name'],floor=0,ceiling=355,
                    door=GROUND_STARTS[0] if plan.get(FITTED_PLAN_KEY) else [2460,2560],
                    entrance='south',level='G',parts=parts)
    if key in BASEMENT_ROOMS:
        return basement_room(plan,key)
    if key in SERVICE_ROOMS:
        return service_room(plan,key)
    if key in SERVICE_UPSTAIRS:
        return east_upstairs_room(plan,key)
    if key=='A_BED':
        return suite_a_bedroom(plan)
    if key in ('A_BATH','A_DRESS'):
        return suite_a_amenity(plan,key)
    if key in ('B_BED','B_BATH','B_DRESS'):
        return suite_b_room(plan,key)
    if key in ('D_BED','D_BATH','D_DRESS'):
        return suite_d_room(plan,key)
    if key in ('MASTER','M_BATH','M_DRESS'):
        return master_suite(plan,key)
    stem,reference=ROOMS[key]
    floor=plan['rooms']['G']
    room,=[row for row in floor['rooms'] if row[0]==key]
    entry=ENTRY_ROOMS.get(key,'PUBLIC')
    door,=[row for row in floor['doors'] if row[:2]==[entry,key]]
    x,y,w,d=[int(round(value*100)) for value in room[2:6]]
    door_x=int(door[3]*100)
    door_half=round(door[4]*50,3)
    z=int(round(floor['z']*100))
    top=int(round(plan['rooms']['F1']['z']*100))
    x_right=x+w
    left=-25 if key=='WC_G' else x
    wall_bottom=z-5
    floor_top=z
    ceiling_bottom=top-25
    if key in ('G_BATH','G_DRESS','KITCHEN'):
        assert door[2]=='N'
        parts=rear_rooms(key,stem,x,x_right,y,y+d,z,top,floor)
        if key=='KITCHEN':
            north=parts['north']
            north['pieces']=[(*piece[:5],min(piece[5],379)) for piece in north['pieces']]
    elif key in ('GUEST','LIVING','DINING'):
        assert door[2]=='N' and y==1300
        parts=north_wing_parts(key,stem,x,x_right,y+d,z,top,floor)
    elif key=='LIB':
        assert (x,y,w,d,door_x,door_half)==(1600,0,800,1000,2000,60),room
        windows=[(round(row[2]*100),round(row[3]*50)) for row in floor['windows'] if row[:2]==['LIB','S']]
        assert windows
        parts={
            'floor':dict(name=f'SM_Mansion_{stem}Floor',pieces=[(1610,0,z-25,2400,990,z),
                         (1610,-35,z-25,2400,0,z-2.22)],finish='Oak'),
            'north':dict(name=GALLERY_WALL),
            'west':dict(name='SM_Mansion_FrontHallEast'),
            'east':dict(name=f'SM_Mansion_{stem}East',pieces=[(2390,0,wall_bottom,2410,990,top),
                         (2394,-2,wall_bottom+1,2406,2,top-1),(2394,988,wall_bottom+1,2406,992,top-1)],finish='Plaster'),
            'south':dict(name=f'SM_Mansion_{stem}South',pieces=[(1600,-35,z-8,2410,0,top+5),
                         (1598,-29,z-4,1602,-7,top-1)],
                         cuts=[(center-half,-36,60,center+half,1,280) for center,half in windows],
                         finish='Plaster',exterior='south'),
            'ceiling':dict(name=f'SM_Mansion_{stem}Ceiling',pieces=[(1600,-35,ceiling_bottom,2410,1000,top)],finish='Plaster'),
        }
    else:
        assert y==700 and w==d==300 and x in (0,300) and door[4]==1,room
        parts=small_room_parts(key,stem,left,x_right,wall_bottom,z,ceiling_bottom,top,floor)
    approach='SM_Mansion_GuestGallerySlab' if entry=='PUBLIC' else f'SM_Mansion_{ROOMS[entry][0]}Floor'
    return dict(key=key,name=room[1],reference=reference,room=[x,y,x_right,y+d],approach=approach,entry_room=entry,
                floor=floor_top,ceiling=ceiling_bottom,door=[door_x-door_half,door_x+door_half],
                entrance='south' if door[2]=='N' else 'north',parts=parts)


def suite_a_bedroom(plan):
    stem,reference=ROOMS['A_BED']
    level=plan['rooms']['F1']
    room,=[item for item in level['rooms'] if item[0]=='A_BED']
    x,y,width,depth=(round(value*100) for value in room[2:6])
    assert (x,y,width,depth)==(0,300,600,700)
    z=round(level['z']*100)
    top=z+325  # Keep the same 3 m clear height as the built upstairs gallery.
    _,_,_,center,opening,_=next(item for item in level['doors'] if item[:2]==['GALLERY','A_BED'])
    lo,hi=round(center*100-opening*50,2),round(center*100+opening*50,2)
    _,_,window_center,window_width,_=next(item for item in level['windows'] if item[:2]==['A_BED','W'])
    window_center,window_half=round(window_center*100),round(window_width*50)
    return dict(key='A_BED',name=room[1],reference=reference,room=[x,y,width, y+depth],
                approach='SM_Mansion_GuestGalleryCeiling',entry_room='GALLERY',floor=z,
                ceiling=top-25,door=[lo,hi],entrance='north',level='F1',
                parts={
                    'floor':dict(name='SM_Mansion_StudyCeiling',finish='Oak',
                                 others=['SM_Mansion_PowderRoomCeiling','SM_Mansion_CoatRoomCeiling']),
                    'north':dict(name='SM_Mansion_UpperWalls',cuts=[(lo,989,z-6,hi,1011,z+220)]),
                    'east':dict(name='SM_Mansion_SuiteABedroomEast',pieces=[(590,310,z-5,610,990,top),
                              (594,308,z-4,606,312,top-1),(594,988,z-4,606,992,top-1)],finish='Plaster'),
                    'south':dict(name='SM_Mansion_SuiteABedroomSouth',pieces=[(-25,290,z-5,610,310,top)],
                                 cuts=[(a,289,z-6,a+100,311,z+220) for a in (100,400)],finish='Plaster'),
                    'west':dict(name='SM_Mansion_SuiteABedroomWest',pieces=[(-25,310,z,10,990,top),(-23,310,z-5,8,990,z+2),
                                (-19,308,z-4,5,312,top-1),(-19,988,z-4,5,992,top-1)],
                                cuts=[(-26,window_center-window_half,z+60,11,window_center+window_half,z+280)],
                                finish='Plaster',exterior='west'),
                    'ceiling':dict(name='SM_Mansion_SuiteABedroomCeiling',pieces=[(-25,300,top-25,610,1000,top)],finish='Plaster'),
                })


def suite_a_amenity(plan,key):
    stem,reference=ROOMS[key]
    level=plan['rooms']['F1']
    room,=[item for item in level['rooms'] if item[0]==key]
    x,y,width,depth=(round(value*100) for value in room[2:6])
    assert (y,width,depth)==(0,300,300) and x in (0,300)
    z=round(level['z']*100)
    top=z+325
    _,_,_,center,opening,_=next(item for item in level['doors'] if item[:2]==['A_BED',key])
    lo,hi=round(center*100-opening*50,2),round(center*100+opening*50,2)
    bath=key=='A_BATH'
    left=-25 if bath else x
    right=x+width if bath else 610
    px='SM_Mansion_'+stem
    divider='SM_Mansion_SuiteABathEast'
    parts={
        'floor':dict(name='SM_Mansion_StudyCeiling',finish='Oak'),
        'north':dict(name='SM_Mansion_SuiteABedroomSouth'),
        'south':dict(name=px+'South',pieces=[(left,-35,z,right,0,top),(left,-30,z-5,right,-5,z+2)],
                     finish='Plaster',exterior='south'),
        'ceiling':dict(name=px+'Ceiling',pieces=[(left,-35,top-25,right,300,top)],finish='Plaster'),
    }
    if bath:
        parts['west']=dict(name=px+'West',pieces=[(-25,0,z,10,290,top),(-23,0,z-5,8,290,z+2),
                                               (-19,-2,z-4,5,2,top-1),(-19,288,z-4,5,292,top-1)],
                           cuts=[(-26,125,z+175,11,205,z+255)],finish='Plaster',exterior='west')
        parts['east']=dict(name=divider,pieces=[(290,0,z-5,310,290,top),
                                              (294,-2,z-4,306,2,top-1),(294,288,z-4,306,292,top-1)],finish='Plaster')
    else:
        parts['west']=dict(name=divider)
        parts['east']=dict(name=px+'East',pieces=[(590,0,z,610,290,top),(592,0,z-5,608,290,z+2),
                                                (594,-2,z-4,606,2,top-1),(594,288,z-4,606,292,top-1)],finish='Plaster')
    return dict(key=key,name=room[1],reference=reference,room=[x,y,x+width,y+depth],
                approach='SM_Mansion_StudyCeiling',entry_room='A_BED',floor=z,ceiling=top-25,
                door=[lo,hi],entrance='north',level='F1',parts=parts)


def suite_a_decks():
    """Expose the deck's existing top faces as floors above the ground-floor rooms."""
    definitions=(
        ('Study','Study',(-25,-35,355,600,710,380),(0,0,0),('Concrete','Plaster','Oak')),
        ('PowderRoom','Anterooms',(-25,710,355,300,1000,380),(0,700,0),('Plaster','Oak')),
        ('CoatRoom','Anterooms',(300,710,355,600,1000,380),(300,700,0),('Plaster','Oak')),
    )
    return [dict(name=f'SM_Mansion_{name}Ceiling',folder=folder,pieces=[bounds],origin=origin,
                 slots=slots,upper_finish='Oak') for name,folder,bounds,origin,slots in definitions]


def suite_a_deck_bearings():
    # These wall caps stay 24 cm into the slab, with the walking face above them.
    return [
        dict(name='SM_Mansion_StudyNorth',folder='Study',origin=(0,0,0),finish='Plaster',
             pieces=[(-25,690,-5,590,710,379),(589,694,-4,592,706,378)]),
        dict(name=DIVIDER,folder='Anterooms',origin=(0,700,0),finish='Plaster',
             pieces=[(290,710,-5,310,990,379),(294,708,-4,306,712,378),
                     (294,988,-4,306,992,378)]),
    ]


def gallery_wall_with_doors(original,descriptions):
    """Open the new rooms off the existing gallery and retain the earlier connections."""
    return dict(name=original['name'],folder='Upstairs',pieces=original['pieces'],origin=(0,0,0),
                cuts=[*original['cuts'],*(cut for room in descriptions for cut in room['parts'][room['entrance']]['cuts'])],
                finish='Plaster')


def family_terrace_portal(original,descriptions):
    part=gallery_wall_with_doors(original,descriptions)
    former=[2050,2270,440,2250,2330,660]
    assert part['cuts'].count(former)==1
    part['cuts'].remove(former)
    part['cuts'].append((2060,2284,374,2240,2316,600))
    return part


def suite_b_room(plan,key):
    stem,reference=ROOMS[key]
    level=plan['rooms']['F1']
    room,=[item for item in level['rooms'] if item[0]==key]
    x,y,width,depth=(round(value*100) for value in room[2:6])
    right,far=x+width,y+depth
    z=round(level['z']*100)
    top=z+325
    entry=ENTRY_ROOMS.get(key,'GALLERY')
    door=next(item for item in level['doors'] if item[:2]==[entry,key])
    _,_,side,center,opening,_=door
    lo,hi=round(center*100-opening*50,2),round(center*100+opening*50,2)
    entrance={'S':'north','E':'west'}[side]
    library='SM_Mansion_LibraryCeiling'
    upper_walls='SM_Mansion_UpperWalls'
    frame_wall='SM_Mansion_SuiteBBedroomEast'
    divider='SM_Mansion_SuiteBBathNorth'
    px='SM_Mansion_'+stem
    parts={
        'floor':dict(name=library,finish='Oak'),
        'ceiling':dict(name=px+'Ceiling',
                       pieces=[(1610 if key=='B_BED' else x,-35 if y==0 else y,top-25,
                                right if key=='B_BED' else 2410,min(far,990),top)],finish='Plaster'),
    }
    if y==0:
        window=next(item for item in level['windows'] if item[:2]==[key,'S'])
        center,half=round(window[2]*100),round(window[3]*50,2)
        sill,lintel=(60,280) if key=='B_BED' else (170,250 if half==40 else 280)
        parts['south']=dict(name=px+'South',pieces=[(x,-35,z, right if key=='B_BED' else 2410,0,top),
                                    (x,-30,z-5,right if key=='B_BED' else 2410,-5,z+2)],
                            cuts=[(center-half,-36,z+sill,center+half,1,z+lintel)],
                            finish='Plaster',exterior='south')
    if key=='B_BED':
        assert (x,y,right,far)==(1600,0,2100,1000)
        parts['north']=dict(name=upper_walls,cuts=[(lo,989,z-6,hi,1011,z+220)])
        parts['west']=dict(name=upper_walls)
        entries=[item for item in level['doors'] if item[0]=='B_BED']
        cuts=[(2089,at*100-span*50,z-6,2111,at*100+span*50,z+220) for _,_,_,at,span,_ in entries]
        parts['east']=dict(name=frame_wall,pieces=[(2090,0,z-5,2110,990,top),
                                                  (2094,-2,z-4,2106,2,top-1),(2094,988,z-4,2106,992,top-1)],
                           cuts=cuts,finish='Plaster')
    else:
        parts['west']=dict(name=frame_wall)
        parts['east']=dict(name=px+'East',pieces=[(2390,10+y,z-5,2410,far-10,top),
                                                (2394,y+8,z-4,2406,y+12,top-1),
                                                (2394,far-12,z-4,2406,far-8,top-1)],finish='Plaster')
        if key=='B_BATH':
            parts['east']['pieces'].extend([(2390,0,z-5,2410,10,top),(2394,-2,z-4,2406,1,top-1)])
            parts['north']=dict(name=divider,pieces=[(2110,390,z-5,2410,410,top),
                                                     (2108,394,z-4,2112,406,top-1),(2388,394,z-4,2392,406,top-1)],
                                finish='Plaster')
        else:
            parts['north']=dict(name=upper_walls)
            parts['south']=dict(name=divider)
    return dict(key=key,name=room[1],reference=reference,room=[x,y,right,far],
                approach='SM_Mansion_GuestGalleryCeiling' if entry=='GALLERY' else library,
                entry_room=entry,floor=z,ceiling=top-25,door=[lo,hi],entrance=entrance,level='F1',parts=parts)


def suite_b_deck():
    return dict(name='SM_Mansion_LibraryCeiling',folder='Anterooms',pieces=[(1600,-35,355,2410,1000,380)],
                origin=(1600,0,0),slots=('Plaster','Oak'),upper_finish='Oak')


SUITE_FLOOR_ROOMS={
    'A_BED':'a','A_BATH':'a','A_DRESS':'a',
    'B_BED':'b','B_BATH':'b','B_DRESS':'b',
    'C_BED':'c','C_BATH':'c','C_DRESS':'c',
    'D_BED':'rear','D_BATH':'rear','D_DRESS':'rear','MASTER':'rear','M_BATH':'rear','M_DRESS':'rear',
    'LAUNDRY':'rear','TER_F':'rear',
}


def suite_floor_decks(plan,wing):
    if wing=='a':return suite_a_decks()
    if wing=='b':return [suite_b_deck()]
    if wing=='c':return [garage_deck(plan)]
    assert wing=='rear'
    return [*suite_d_lower_structure(plan)[0],master_lower_structure(plan)[0],master_dressing_lower_structure(plan)[0],
            gallery_floor_structure(plan)[0][0]]


def suite_floor_extents(description):
    x0,y0,x1,y1=description['room']
    if description['key'] in ('D_BED','MASTER','M_BATH'):
        # The gallery wall occupies the first ten centimetres of the room's plan outline.
        y0=max(y0,1310)
    if description['key']=='TER_F':
        y0=2315
    return x0,y0,x1,y1


def library_south_cap(plan):
    wall=describe_room(plan,'LIB')['parts']['south']
    return {**wall,'folder':'Anterooms','origin':(1600,0,0),
            'pieces':[(*bounds[:5],min(bounds[5],379)) for bounds in wall['pieces']]}


def suite_d_room(plan,key):
    stem,reference=ROOMS[key]
    level=plan['rooms']['F1']
    room,=[item for item in level['rooms'] if item[0]==key]
    x,y,width,depth=(round(value*100) for value in room[2:6])
    right,far=x+width,y+depth
    z=round(level['z']*100)
    top=z+325
    entry=ENTRY_ROOMS.get(key,'GALLERY')
    _,_,_,center,opening,_=next(item for item in level['doors'] if item[:2]==[entry,key])
    lo,hi=round(center*100-opening*50,2),round(center*100+opening*50,2)
    deck='SM_Mansion_GuestSuiteCeiling'
    side_decks={'D_BED':['SM_Mansion_LivingRoomCeiling'],
                'D_BATH':['SM_Mansion_GuestBathCeiling','SM_Mansion_GuestDressingCeiling'],
                'D_DRESS':['SM_Mansion_GuestDressingCeiling','SM_Mansion_LivingRoomCeiling']}
    px='SM_Mansion_'+stem
    left=-25 if x==0 else x
    parts={
        'floor':dict(name=deck,others=side_decks[key],finish='Oak'),
        'ceiling':dict(name=px+'Ceiling',pieces=[(left,max(y,1310),top-25,right,far if key=='D_BED' else far+35,top)],finish='Plaster'),
        'south':dict(name='SM_Mansion_UpperWalls',cuts=[(lo,1289,z-6,hi,1311,z+220)]) if key=='D_BED' else
                     dict(name='SM_Mansion_SuiteDBedroomNorth'),
    }
    if key=='D_BED':
        doors=[(at*100,span*50) for owner,_,_,at,span,_ in level['doors'] if owner=='D_BED']
        parts['north']=dict(name=px+'North',pieces=[(-25,far-10,z-5,right+10,far+10,top)],
                            cuts=[(at-span,far-11,z-6,at+span,far+11,z+220) for at,span in doors],finish='Plaster')
    else:
        cuts=[]
        for _,_,at,span,_ in (item for item in level['windows'] if item[:2]==[key,'N']):
            width=round(span*50)
            station=round(at*100)
            sill,lintel=(170,250) if width==40 else (80,270)
            cuts.append((station-width,far-1,z+sill,station+width,far+36,z+lintel))
        parts['north']=dict(name=px+'North',pieces=[(left,far,z-5,right,far+35,top),
                                                   (right-2,far+5,z-4,right+2,far+30,top-1)],
                            cuts=cuts,finish='Plaster',exterior='north')
    if x==0:
        windows=[]
        for _,_,at,span,_ in (item for item in level['windows'] if item[:2]==[key,'W']):
            width=round(span*50)
            station=round(at*100)
            windows.append((-26,station-width,z+(60 if width==95 else 65),11,station+width,z+280))
        parts['west']=dict(name=px+'West',pieces=[(-25,y+10,z,10,far-10 if key=='D_BED' else far,top),
                                                 (-23,y+10,z-5,8,far-10 if key=='D_BED' else far,z+2),
                                                 (-19,y+8,z-4,5,y+12,top-1),(-19,far-12,z-4,5,far-8,top-1)],
                           cuts=windows,finish='Plaster',exterior='west')
    else:
        parts['west']=dict(name='SM_Mansion_SuiteDBathEast')
    east_end=far-10 if key=='D_BED' else far
    parts['east']=dict(name=px+'East',pieces=[(right-10,y+10,z-5,right+10,east_end,top),
                                             (right-6,y+8,z-4,right+6,y+12,top-1),
                                             (right-6,east_end-2,z-4,right+6,east_end+2,top-1)],finish='Plaster')
    return dict(key=key,name=room[1],reference=reference,room=[x,y,right,far],
                approach='SM_Mansion_GuestGalleryCeiling' if entry=='GALLERY' else deck,
                entry_room=entry,entrance='south',floor=z,ceiling=top-25,door=[lo,hi],level='F1',parts=parts)


def suite_d_lower_structure(plan):
    decks=[]
    for key in ('GUEST','LIVING','G_BATH','G_DRESS'):
        room=describe_room(plan,key)
        decks.append({**room['parts']['ceiling'],'folder':'Anterooms','origin':(*room['room'][:2],0),
                      'slots':('Plaster','Oak'),'upper_finish':'Oak'})
    footings=[]
    for key,side in (('GUEST','north'),('GUEST','east'),('G_BATH','east')):
        room=describe_room(plan,key)
        wall=room['parts'][side]
        footings.append({**wall,'folder':'Anterooms','origin':(*room['room'][:2],0),
                         'pieces':[(*bounds[:5],min(bounds[5],379)) for bounds in wall['pieces']]})
    return decks,footings


def master_suite(plan,key):
    stem,reference=ROOMS[key]
    level=plan['rooms']['F1']
    room,=[item for item in level['rooms'] if item[0]==key]
    x,y,width,depth=(round(value*100) for value in room[2:6])
    right,far=x+width,y+depth
    z=round(level['z']*100)
    top=z+325
    entry=ENTRY_ROOMS.get(key,'GALLERY')
    _,_,_,center,opening,_=next(item for item in level['doors'] if item[:2]==[entry,key])
    lo,hi=round(center*100-opening*50,2),round(center*100+opening*50,2)
    old_walls='SM_Mansion_UpperWalls'
    divider='SM_Mansion_MasterBathNorth'
    living_deck='SM_Mansion_LivingRoomCeiling'
    dining_deck='SM_Mansion_DiningRoomCeiling'
    kitchen_deck='SM_Mansion_ShowKitchenCeiling'
    px='SM_Mansion_'+stem
    if key=='MASTER':
        aperture=[(at*100,span*50) for owner,_,_,at,span,_ in level['doors'] if owner==key]
        parts={
            'floor':dict(name=living_deck,finish='Oak'),
            'south':dict(name=old_walls,cuts=[(lo,1289,z-6,hi,1311,z+220)]),
            'west':dict(name='SM_Mansion_SuiteDBedroomEast',others=['SM_Mansion_SuiteDDressingEast',
                                                                 'SM_Mansion_SuiteDBedroomNorth']),
            'east':dict(name=px+'East',pieces=[(1590,y+10,z-5,1610,far,top),
                                              (1594,y+8,z-4,1606,y+12,top-1)],
                        cuts=[(1589,at-span,z-6,1611,at+span,z+220) for at,span in aperture],finish='Plaster'),
            'ceiling':dict(name=px+'Ceiling',pieces=[(x,1310,top-25,right,far+35,top)],finish='Plaster'),
        }
    else:
        parts={
            'floor':dict(name=dining_deck,others=[kitchen_deck] if key=='M_DRESS' else [],finish='Oak'),
            'west':dict(name='SM_Mansion_MasterBedroomEast'),
            'east':dict(name=old_walls),
            'south':dict(name=old_walls if key=='M_BATH' else divider),
            'ceiling':dict(name=px+'Ceiling',pieces=[(x,max(y,1310),top-25,1885,min(far,2315),top)],finish='Plaster'),
        }
        if key=='M_DRESS':
            parts['ceiling']['pieces'].append((x,2315,top-25,1915,far+35,top))
            window_cuts=[(1884,round(at*100)-95,z+45,1916,round(at*100)+95,z+265)
                         for owner,side,at,span,_ in level['windows'] if (owner,side)==(key,'E') and span==1.9]
            parts['east']=dict(name=px+'East',others=[old_walls],pieces=[(1885,2315,z-5,1915,far,top),
                                   (1890,2313,z-4,1910,2317,top-1)],finish='Plaster',cuts=window_cuts,exterior='east')
    if key=='M_BATH':
        parts['north']=dict(name=divider,pieces=[(1610,far-10,z-5,1885,far+10,top),
                                  (1608,far-6,z-4,1612,far+6,top-1),(1883,far-6,z-4,1887,far+6,top-1)],finish='Plaster')
    else:
        cuts=[]
        for _,_,at,span,_ in (item for item in level['windows'] if item[:2]==[key,'N']):
            width=round(span*50)
            station=round(at*100)
            cuts.append((station-width,far-1,z+60,station+width,far+36,z+280))
        parts['north']=dict(name=px+'North',pieces=[(x,far,z-5,right if key=='MASTER' else 1915,far+35,top)],
                            cuts=cuts,finish='Plaster',exterior='north')
    approach='SM_Mansion_GuestGalleryCeiling' if entry=='GALLERY' else living_deck
    return dict(key=key,name=room[1],reference=reference,room=[x,y,right,far],approach=approach,entry_room=entry,
                entrance='south' if entry=='GALLERY' else 'west',floor=z,ceiling=top-25,door=[lo,hi],
                level='F1',east_inset=18 if key!='MASTER' else 12,parts=parts)


def master_lower_structure(plan):
    living=describe_room(plan,'LIVING')
    wall=living['parts']['east']
    bearing={**wall,'folder':'Anterooms','origin':(*living['room'][:2],0),
             'pieces':[(*bounds[:5],min(bounds[5],379)) for bounds in wall['pieces']]}
    kitchen=describe_room(plan,'KITCHEN')
    deck={**kitchen['parts']['ceiling'],'folder':'Anterooms','origin':(*kitchen['room'][:2],0),
          'slots':('Plaster','Oak'),'upper_finish':'Oak'}
    return deck,bearing


def master_dressing_lower_structure(plan):
    dining=describe_room(plan,'DINING')
    deck,wall=(dining['parts'][name] for name in ('ceiling','north'))
    shared=dict(folder='Anterooms',origin=(*dining['room'][:2],0))
    return ({**deck,**shared,'slots':('Plaster','Oak')},
            {**wall,**shared,'pieces':[(*bounds[:5],min(bounds[5],379)) for bounds in wall['pieces']]})


def ground_gallery_cap(original):
    return dict(name=original['name'],folder='GuestGallery',origin=tuple(original['origin']),
                pieces=[(*bounds[:5],min(bounds[5],379)) for bounds in original['pieces']],
                cuts=original['cuts'],finish='Plaster')


def study_facade_cap(original,side):
    return dict(name=original['name'],folder='Study',origin=tuple(original['origin']),
                pieces=[(*bounds[:5],min(bounds[5],379)) for bounds in original['pieces']],
                cuts=original['cuts'],finish='Plaster',exterior=side,slots=('Concrete','Plaster'))


def front_hall_partition_cap(original,side):
    x=original['axis_x']
    lo,hi=(x+1,x+10) if side=='west' else (x-10,x-1)
    cut=original['opening']
    # The upper dressing partition starts at Z380 on the same front face.
    top=380 if side=='west' else 379
    return dict(name=original['name'],origin=tuple(original['origin']),folder='FrontHall',finish='Plaster',
                pieces=[(x-10,0,-5,x+10,1000,top),(lo,-20,-5,hi,0,top)],
                flush_joint_planes=((2,top),) if side=='west' else (),
                cuts=[(x-10,cut[0],-5,x+10,cut[1],cut[3])] if cut else [])


def rear_rooms(key,stem,x,x_right,near,far,z,top,floor):
    px=f'SM_Mansion_{stem}'
    left=-25 if key=='G_BATH' else x
    near_wall=GUEST_NORTH if key in ('G_BATH','G_DRESS') else DINING_NORTH
    parts={
        'floor':dict(name=px+'Floor',pieces=[(left,near,z-25,x_right,far,z),(left,far,z-25,x_right,far+35,z-2.22)],
                     finish='Marble' if key=='G_BATH' else 'Oak'),
        'ceiling':dict(name=px+'Ceiling',pieces=[(left,near,top-25,x_right,far+35,top)],finish='Plaster'),
        'south':dict(name=near_wall),
    }
    windows=[]
    for _,_,at,width,_ in (row for row in floor['windows'] if row[:2]==[key,'N']):
        center,half=round(at*100),width*50
        sill=z+175 if key=='G_BATH' else z+60
        head=z+255 if key=='G_BATH' and width==.8 else z+280
        windows.append((center-half,far-1,sill,center+half,far+36,head))
    parts['north']=dict(name=px+'North',pieces=[(left,far,z-5,x_right,far+35,top)],
                        cuts=windows,finish='Plaster',exterior='north')
    if key=='G_BATH':
        parts['west']=dict(name=px+'West',pieces=[(-25,near+10,z-5,10,far,top),(-19,near+8,z-4,5,near+12,top-1)],
                           finish='Plaster',exterior='west')
        parts['east']=dict(name=BATH_EAST,pieces=[(390,near+10,z-5,410,far,top),
                           (394,near+8,z-4,406,near+12,top-1)],finish='Plaster')
    elif key=='G_DRESS':
        parts['west']=dict(name=BATH_EAST)
        parts['east']=dict(name=GUEST_EAST)
        parts['north']['pieces'].append((398,far+6,z-4,402,far+30,top-1))
    else:
        # The floor upstairs crosses the dining room wall to its north face.
        # Start the kitchen's separate ceiling there so neither face is doubled.
        parts['ceiling']['pieces']=[(x,near+10,top-25,2415,far+35,top),
                                    (2415,near,top-25,x_right,far+35,top)]
        parts['west']=dict(name=LIVING_EAST)
        parts['east']=dict(name=px+'East',pieces=[(2790,near,z-5,2810,far,top)],
                           cuts=[(2789,2450,z-6,2811,2550,z+220)],finish='Plaster')
        parts['south']=dict(name=px+'South',others=[near_wall],pieces=[(2400,near-10,z-5,2800,near+10,top),
                            (2398,near-6,z-4,2402,near+6,top-1)],
                            cuts=[(2542.5,near-11,z-6,2657.5,near+11,z+220)],finish='Plaster',
                            flush_joint_planes=((0,2800),))
    return parts


def north_wing_parts(key,stem,x,x_right,far,z,top,floor):
    floor_left=-25 if key=='GUEST' else x
    ceiling_end=far+35 if key=='LIVING' else far
    pieces=[(floor_left,1310,z-25,x_right,far,z)]
    if key=='LIVING':pieces.append((x,far,z-25,x_right,far+35,z-2.22))
    px=f'SM_Mansion_{stem}'
    parts={
        'south':dict(name=GALLERY_WALL),
        'floor':dict(name=px+'Floor',pieces=pieces,finish='Oak'),
        'ceiling':dict(name=px+'Ceiling',pieces=[(floor_left,1310,top-25,x_right,ceiling_end,top)],finish='Plaster'),
    }
    if key=='GUEST':
        windows=[(round(row[2]*100),round(row[3]*50)) for row in floor['windows'] if row[:2]==[key,'W']]
        assert len(windows) in (1,2)
        cuts=[(c-51,far-11,z-6,c+51,far+11,z+220) for c in (200,600)]
        parts.update(
            north=dict(name=px+'North',pieces=[(-25,far-10,z-5,800,far+10,top)],cuts=cuts,finish='Plaster'),
            east=dict(name=GUEST_EAST,pieces=[(790,1310,z-5,810,2800,top),
                      (794,1308,z-4,806,1312,top-1)],finish='Plaster'),
            west=dict(name=px+'West',pieces=[(-25,1310,z-5,10,far+10,top),
                      (-19,1308,z-4,5,1312,top-1)],
                      cuts=[(-26,middle-half,z+60,11,middle+half,z+280) for middle,half in windows],
                      finish='Plaster',exterior='west'),
        )
    elif key=='LIVING':
        windows=[row for row in floor['windows'] if row[:2]==[key,'N']]
        cuts=[]
        for _,_,at,width,_ in windows:
            center,half=round(at*100),width*50
            cuts.append((center-half,far-1,z+60,center+half,far+36,z+280))
        cuts.append((1130,far-1,z-6,1370,far+36,z+240))
        parts.update(
            north=dict(name=px+'North',pieces=[(800,far,z-5,1600,far+35,top),
                      (798,far+6,z-4,802,far+30,top-1)],cuts=cuts,finish='Plaster',exterior='north'),
            east=dict(name=LIVING_EAST,pieces=[(1590,1310,z-5,1610,2800,top),
                      (1594,1308,z-4,1606,1312,top-1)],
                      cuts=[(1589,1820,z-6,1611,1980,z+220)],finish='Plaster'),
            west=dict(name=GUEST_EAST),
        )
    else:
        # One slab now replaces the standalone lounge foundation below.
        parts['floor']['pieces']=[(x,1310,z-25,2415,far,z)]
        # This is both the dining ceiling and the upper lounge's walking floor.
        parts['ceiling'].update(pieces=[(x,1310,top-25,2415,far+10,top)],upper_finish='Oak')
        parts.update(
            north=dict(name=px+'North',pieces=[(1600,far-10,z-5,2400,far+10,top)],
                       cuts=[(1870,far-11,z-6,2030,far+11,z+220)],finish='Plaster'),
            east=dict(name=px+'East',others=['SM_Mansion_B1_StairCore'],
                      pieces=[(2390,1310,105,2410,far,top),(2390,1860,z-5,2410,far,105),
                              (2394,1308,106,2406,1312,top-1),
                              (2392,1310,102,2408,1862,112),(2392,1858,z-4,2408,1865,109)],
                      shared_guard=(1860,105),
                      cuts=[(2389,2000,z-6,2411,2100,z+220)],finish='Plaster'),
            west=dict(name=LIVING_EAST,cuts=[(1589,1820,z-6,1611,1980,z+220)]),
        )
    return parts


def dining_piers(step):
    """Keep the roof on supports during fitting, then bear it on the new walls."""
    centers=[(1900,1450),(1900,1800)]
    if step in ('floor','north'):
        centers.extend(((2400,1450),(2400,1800),(2400,2280)))
    if step=='floor':
        centers.append((2060,2280))
    return dict(name='SM_Mansion_DiningRoofPiers',finish='Concrete',
                pieces=[(x-15,y-15,-5,x+15,y+15,355) for x,y in centers])


def small_room_parts(key,stem,left,x_right,wall_bottom,z,ceiling_bottom,top,floor):
    parts={
        'floor':dict(name=f'SM_Mansion_{stem}Floor',pieces=[(left,710,z-25,x_right if key=='WC_G' else 590,990,z)],
                     finish='Marble' if key=='WC_G' else 'Oak'),
        'north':dict(name=GALLERY_WALL),
        'south':dict(name=STUDY_WALL),
        'ceiling':dict(name=f'SM_Mansion_{stem}Ceiling',pieces=[(left,710,ceiling_bottom,x_right,1000,top)],finish='Plaster'),
    }
    if key=='WC_G':
        window,=[row for row in floor['windows'] if row[:2]==[key,'W']]
        middle,half=int(round(window[2]*100)),int(round(window[3]*50))
        parts['west']=dict(name=f'SM_Mansion_{stem}West',
            pieces=[(-25,710,wall_bottom,10,990,top),(-19,708,wall_bottom+1,5,712,top-1),
                    (-19,988,wall_bottom+1,5,992,top-1)],
            cuts=[(-26,middle-half,175,11,middle+half,255)],finish='Plaster',exterior='west')
        parts['east']=dict(name=DIVIDER,
            pieces=[(290,710,wall_bottom,310,990,top),(294,708,wall_bottom+1,306,712,top-1),
                    (294,988,wall_bottom+1,306,992,top-1)],finish='Plaster')
    else:
        parts['west']=dict(name=DIVIDER)
        parts['east']=dict(name=FOYER_WALL)
    return parts


SHOWER_SCREEN_Y={'G_BATH':2480,'A_BATH':137,'B_BATH':272,'C_BATH':332,'D_BATH':2590,'M_BATH':1825}


def skirting(description):
    """Fit a 2 cm deep baseboard with an 8 cm reveal and clear door cuts."""
    x0,y0,x1,y1=description['room']
    z=description['floor']
    parts=description['parts']
    w=x0 if parts['west'].get('exterior')=='west' else x0+10
    if description['key'] in ('WC_G','GUEST','G_BATH','A_BED','A_BATH','D_BED','D_BATH','CLEAN','LAUNDRY'):
        # The original 35 cm exterior section ends 10 cm inside the plan line.
        w=parts['west']['pieces'][0][3]
    if description['key']=='F_SPINE':
        w=2415
    e=x1 if parts['east'].get('exterior')=='east' else x1-10
    if description['key'] in ('M_BATH','M_DRESS'):
        e=1885
    s=y0 if parts['south'].get('exterior')=='south' else y0+10
    n=y1 if parts['north'].get('exterior')=='north' else y1-10
    if description['key']=='F_BACK':
        n=parts['north']['pieces'][0][1]
    low,high=description['door']
    edges={
        'west':(w-.25,s-.25,z-.2,w+1.8,n+.25,z+8),
        'east':(e-1.8,s-.25,z-.2,e+.25,n+.25,z+8),
        'south':(w-.25,s-.25,z-.2,e+.25,s+1.8,z+8),
        'north':(w-.25,n-1.8,z-.2,e+.25,n+.25,z+8),
    }
    if description['key']=='SCULL':
        # On the stair side, the skirt starts where the floor-level backing begins.
        edges['south']=(2811,s-.25,z-.2,e+.25,s+1.8,z+8)
    cuts=[]
    for side,edge in edges.items():
        aisle_axis=0 if side in ('north','south') else 1
        widths=[(cut[aisle_axis],cut[aisle_axis+3]) for cut in parts[side].get('cuts',[]) if cut[2]<=z]
        if (description['key'],side) in (('A_BED','south'),('B_BED','east'),('C_BED','east'),('D_BED','north'),
                                        ('MASTER','east'),('MUD','north'),('PANTRY','south'),
                                        ('LOCKERS','north'),('LOCKERS','west'),('SCULL','north'),('SCULL','west'),
                                        ('F_BACK','east'),('F_BACK','west'),('SAFE_HALL','north'),
                                        ('F_SPINE','north'),('F_SPINE','south')):
            widths=[(start-6,end+6) for start,end in widths]
        if description['key']=='MASS' and side=='north':
            widths=[(start-5.5,end+5.5) for start,end in widths]
        if description['key'] in SHOWER_SCREEN_Y and side=='east':
            # The shower wall channel fills this notch in the stone skirting.
            station=SHOWER_SCREEN_Y[description['key']]
            widths.append((station-1.65,station+1.65))
        if side==description['entrance']:
            # The gym's 112 cm casing meets the rubber trim with a 2.5 mm lap.
            casing={'GUEST':6,'G_BATH':6,'G_DRESS':6,'LIVING':6,'GYM':5.5,'MASS':5.5,'WELL_STORE':5.5,
                    'A_BED':6,'A_BATH':6,'A_DRESS':6,'B_BED':6,'B_BATH':6,'B_DRESS':6,
                    'C_BED':6,'C_BATH':6,'C_DRESS':6,'D_BED':6,'D_BATH':6,'D_DRESS':6,'MASTER':6,
                    'M_BATH':6,'M_DRESS':6,'MUD':6,'PANTRY':6,'UTILITY':6,'LOCKERS':6,'SCULL':6,'CLEAN':6,
                    'F_BACK':6,'LAUNDRY':6,'PANIC':6,'SAFE_HALL':6,'F_SPINE':6}.get(description['key'],0)
            widths.append((low-casing,high+casing))
        for start,end in widths:
            cutter=[edge[0]-1,edge[1]-1,z-1,edge[3]+1,edge[4]+1,z+9]
            cutter[aisle_axis]=start-.25
            cutter[aisle_axis+3]=end+.25
            cuts.append(cutter)
    stem=ROOMS[description['key']][0]
    finish='Marble' if description['key'].endswith('_BATH') or description['key'] in ('MUD','SCULL') else {'GYM':'Rubber','GARAGE':'Concrete'}.get(description['key'],
        'Tile' if description['key'] in ('WC_G','WC_B','SPA','CHANGE','WELL_STORE','MUD','PANTRY','UTILITY') else 'Oak')
    pieces=list(edges.values())
    checks=[(side,axis,sign,edge) for (side,edge),axis,sign in zip(edges.items(),(0,0,1,1),(-1,1,-1,1))]
    if description['key']=='CHANGE':
        # The concrete partition ends 4 cm inside the lightwell. The backing
        # then returns 10 cm before the original retaining wall continues.
        turn=2404
        inset=(e-1.8,s-.25,z-.2,e+.25,turn+.25,z+8)
        straight=(x1-1.8,turn-1.8,z-.2,x1+.25,n+.25,z+8)
        return_trim=(e-.25,turn-.25,z-.2,x1+.25,turn+1.8,z+8)
        pieces[1:2]=[inset,straight,return_trim]
        checks[1:2]=[('east',0,1,inset),('east',0,1,straight)]
    return dict(name=f'SM_Mansion_{stem}Skirting',pieces=pieces,cuts=cuts,finish=finish,checks=checks)


def cinema_wall_panels(description):
    """Fit soft wall panels around the cinema doorway and its projected image."""
    x0,y0,x1,y1=description['room']
    floor=description['floor']
    door_low,door_high=description['door']
    south=((x0+100,x1-100,y0,1),)
    north=((x0+85,door_low-32,y1-10,-1),(door_high+32,x1-85,y1-10,-1))
    rectangles=[]
    for start,end,wall,side in (*south,*north):
        intervals=round((end-start)/142)
        pitch=(end-start)/intervals
        depth=sorted((wall-side*.2,wall+side*4))
        rectangles.extend((start+i*pitch+1.4,depth[0],floor+44,
                           start+(i+1)*pitch-1.4,depth[1],floor+250) for i in range(intervals))
    return dict(name='SM_Mansion_CinemaAcousticPanels',pieces=rectangles,finish='Carpet')


def cinema_screen(description):
    """A 336 cm by 189 cm projected image on the cinema's west wall."""
    floor=description['floor']
    low,high=floor+66,floor+255
    near,far=532,868
    trim=5
    frame=dict(name='SM_Mansion_CinemaScreenFrame',finish='Metal',pieces=[
        (-.2,near-trim,low-trim,6,far+trim,low),
        (-.2,near-trim,high,6,far+trim,high+trim),
        (-.2,near-trim,low,6,near,high),
        (-.2,far,low,6,far+trim,high),
        (1,near-.35,low-.35,3.5,far+.35,high+.35),
    ])
    screen=dict(name='SM_Mansion_CinemaProjectionSurface',finish='Plaster',pieces=[
        (3.3,near-.12,low-.12,4.2,far+.12,high+.12),
    ])
    return frame,screen
