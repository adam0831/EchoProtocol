"""Checks for the installed basement switchback and its floor-to-floor walk."""

import json
import unreal
from mansion_ground_stair import (ROOF_STAIR_DECK, ROOF_STAIR_GUARD, UPPER_DECK, UPPER_GUARD)

STAIR_ROUTE = (
    (2687, 1190, -360), (2687, 1350, -360), (2687, 1725, -180),
    (2514, 1725, -180), (2514, 1310, 0), (2514, 1255, 0),
)
GROUND_LANDING_ROUTE = (
    (2510,1130,0), (2510,1180,0), (2510,1244,0),
    (2510,1320,0), (2510,1244,0), (2510,1180,0), (2510,1130,0),
)
GROUND_TO_UPPER = (
    (2687.5,1160,0),(2687.5,1245,0),(2687.5,1348,0),
    (2687,1725,190),(2514,1725,190),(2514,1322,380),(2514,1202,380),
)
UPPER_LANDING_ROUTE = (
    (2514,1180,380),(2514,1240,380),(2514,1304,380),
    (2514,1322,380),(2514,1304,380),(2514,1240,380),(2514,1180,380),
)
UPPER_TO_ROOF = (
    (2687.5,1160,380),(2687.5,1245,380),(2687.5,1348,380),
    (2687,1725,560),(2514,1725,560),(2514,1322,740),(2514,1135,740),
)


def audit_ground_landing(world,player,scan,require,mesh_actor,hall_name):
    hall=mesh_actor(world,hall_name)
    landing=mesh_actor(world,'SM_Mansion_G_ServiceLanding')
    # The corridor slab cuts back at Y1210 to share the same plane with the landing.
    for x in range(2486,2540,6):
        for y in (1180,1195,1209.75,1210.25,1225,1240,1270,1300,1320):
            hit=scan(world,(x,y,4),(x,y,-9),[player])
            require(hit,[hall if y<1210 else landing],f'Ground stair approach X{x} Y{y:g}')
            if hit:
                assert abs(hit[5].z)<.25,(x,y,hit[5].z)
    for x in range(2440,2770,20):
        for y in (1232,1250,1280,1332,1342):
            hit=scan(world,(x,y,4),(x,y,-9),[player])
            require(hit,[landing],f'Ground landing support X{x} Y{y}')
            if hit:
                assert abs(hit[5].z)<.25,(x,y,hit[5].z)


def audit_existing_upper_floor(world,player,scan,require,mesh_actor,hall_name):
    hall=mesh_actor(world,hall_name)
    deck=mesh_actor(world,UPPER_DECK['name'])
    guard=mesh_actor(world,UPPER_GUARD['name'])
    for x in range(2470,2560,8):
        for y in (1293,1299.75,1300.25,1310,1330,1350,1369.75):
            hit=scan(world,(x,y,386),(x,y,370),[player])
            require(hit,[hall if y<1300 else deck],f'Upstairs stair floor X{x} Y{y:g}')
            if hit:assert abs(hit[5].z-380)<.25
    for x in range(2615,2750,20):
        require(scan(world,(x,1348,425),(x,1377,425),[player]),[guard],f'Upstairs stair guard at X{x}')


def audit_ground_wall(side,desc,world,player,scan,require,mesh_actor):
    core=mesh_actor(world,'SM_Mansion_B1_StairCore')
    wall=mesh_actor(world,desc['parts'][side]['name'])
    guard=mesh_actor(world,'SM_Mansion_G_ServiceLandingGuard')
    spans={
        'north':((2428,2775),1818,1854),
        'east':((1335,1830),2772,2805),
        'south':((2435,2779),1328,1283),
        'west':((1335,1830),2427,2395),
    }
    (start,end),near,far=spans[side]
    cuts=desc['parts']['south']['cuts'] if side=='south' else ()
    jambs={edge for cut in cuts for edge in (cut[0],cut[3])}
    stations=(x for raw in range(start,end,25) for x in
              ((raw-.5,raw+.5) if raw in jambs else (raw,)))
    for station in stations:
        for z in (8,45,95,101,104,106,*range(115,381,25)):
            if side in ('north','south'):
                a,b=(station,near,z),(station,far,z)
            else:
                a,b=(near,station,z),(far,station,z)
            hit=scan(world,a,b,[player,guard])
            if any(cut[0]<station<cut[3] and cut[2]<z<cut[5] for cut in cuts):
                assert not hit,('Ground stair door blocked',station,z)
                continue
            expected=[wall]
            if side!='south' and z<=105:expected.append(core)
            require(hit,expected,f'Ground stair {side} joint X{a[0]} Y{a[1]} Z{z}')


def audit_f1_wall(side,desc,world,player,scan,require,mesh_actor):
    part=desc['parts'][side]
    walls=[mesh_actor(world,name) for name in (part['name'],*part.get('others',[]))]
    if side!='south':
        lower=mesh_actor(world,'SM_Mansion_GroundServiceStair'+side.title())
        walls.append(lower)
    frames=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            if any(actor.actor_has_tag(tag) for tag in
                   ('MansionRoomFrame_G_SVC_UpperExit','MansionRoomFrame_F1_SVC_UpStart'))]
    spans={'north':(2431,2775,1817,1854),'east':(1380,1821,2772,2805),
           'south':(2441,2775,1328,1285),'west':(1380,1821,2428,2395)}
    start,end,near,far=spans[side]
    for t in range(start,end,25):
        for z in (383,384.65,385.35,*range(396,705,25),711):
            if side in ('north','south'):
                a,b=(t,near,z),(t,far,z)
            else:
                a,b=(near,t,z),(far,t,z)
            hit=scan(world,a,b,[player,*frames])
            if any(cut[0]<t<cut[3] and cut[2]<z<cut[5] for cut in part.get('openings',())):
                assert not hit,('Upstairs stair doorway blocked',t,z)
            else:
                require(hit,walls,f'Upstairs stair {side} wall at {a}')


def audit_roof_deck(step,desc,world,player,scan,require,mesh_actor):
    deck=mesh_actor(world,ROOF_STAIR_DECK['name'])
    edge=mesh_actor(world,ROOF_STAIR_GUARD['name'])
    if step=='edgewalls':
        guard=mesh_actor(world,UPPER_GUARD['name'])
        for side,x,out in (('west',2428,2404),('east',2772,2797)):
            for cap,y,far in (('north',1818,1853),('south',1327,1292)):
                names=[desc['parts'][side]['name'],desc['parts'][cap]['name'],
                       *desc['parts'][cap].get('others',[])]
                walls=[mesh_actor(world,name) for name in names]
                for z in range(397,705,25):
                    require(scan(world,(x,y,z),(out,far,z),[player,guard]),walls,
                            f'Upstairs {side}/{cap} corner at Z{z}')
        return
    y_samples=(1019,1100,1220,1277,1318,1340,1369.75) if step=='ceiling' else (1016,1317,1369.75)
    for x in range(2436,2770,24):
        for y in y_samples:
            hit=scan(world,(x,y,747),(x,y,728),[player,edge])
            require(hit,[deck],f'Roof deck X{x} Y{y:g}')
            if hit:assert abs(hit[5].z-740)<.25
    for x in range(2436,2770,24):
        for y in (1320,1346,1369.75):
            hit=scan(world,(x,y,709),(x,y,721),[player])
            require(hit,[deck],f'Roof soffit X{x} Y{y:g}')
            if hit:assert abs(hit[5].z-715)<.25
    for x in (2455,2514,2687,2750):
        assert not scan(world,(x,1410,709),(x,1410,748),[player]),('Stair headroom',x)
    for y in range(1025,1330,25):
        west=scan(world,(2440,y,806),(2410,y,806),[player])
        east=scan(world,(2760,y,806),(2790,y,806),[player])
        if edge.actor_has_tag('MansionRoofWalkConnected') and y<1282:
            assert not west and not east,('Roof walk blocked by the former landing guard',y)
        else:
            require(west,[edge],f'Roof west guard Y{y}')
            require(east,[edge],f'Roof east guard Y{y}')
    for x in range(2438,2770,25):
        require(scan(world,(x,1022,806),(x,995,806),[player]),[edge],f'Roof south guard X{x}')


def audit_roof_stair(world,player,scan,require,mesh_actor):
    actors=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    staircase={actor.static_mesh_component.static_mesh.get_name():actor for actor in actors
               if actor.actor_has_tag('MansionRoofServiceStairFlight')}
    assert len(staircase)==10,staircase.keys()
    for actor in staircase.values():
        size=actor.get_actor_scale3d()
        assert (size.x,size.y,size.z)==(1.,1.,1.)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
    for z,x,base,direction,idx in ((380,2687,1370,1,1),(560,2514,1670,-1,2)):
        flight=staircase[f'SM_Pilot_Lower_Flight_{idx}']
        for tread in range(9):
            y=base+direction*((tread+.5)*300/9)
            height=z+18*(tread+1)
            hit=scan(world,(x,y,height+5),(x,y,height-6),[player])
            require(hit,[flight],f'Roof flight {idx} tread {tread+1}')
            if hit:assert abs(hit[5].z-height)<.35
    roof=mesh_actor(world,ROOF_STAIR_DECK['name'])
    landing=mesh_actor(world,UPPER_DECK['name'])
    middle=staircase['SM_Pilot_Lower_TurnLanding']
    for x,y,z,surface in ((2687,1369.7,380,landing),(2687,1725,560,middle),
                          (2514,1725,560,middle),(2514,1369.7,740,roof)):
        hit=scan(world,(x,y,z+5),(x,y,z-6),[player])
        require(hit,[surface],f'Roof stair landing X{x} Y{y}')
        if hit:assert abs(hit[5].z-z)<.35
    for key,x,z in (('F1_SVC_UpStart',2687.5,380),('F1_SVC_RoofExit',2514,740)):
        frame,=[actor for actor in actors if actor.actor_has_tag('MansionRoomFrame_'+key)]
        assert str(frame.static_mesh_component.get_collision_profile_name())=='BlockAll'
        assert frame.static_mesh_component.static_mesh.get_name()=='SM_PH_GalleryFrame_120'
        point=frame.get_actor_location()
        assert abs(point.x-x)<.1 and abs(point.z-z)<.1
        for height in (55,110,175):
            hits=[scan(world,(x,point.y,z+height),(x+d,point.y,z+height),[player]) for d in (-70,70)]
            assert all(hit and hit[9]==frame for hit in hits),hits
            assert abs(hits[1][5].x-hits[0][5].x-110)<.3,hits
    return 110


def audit_roof_house(step,desc,world,player,scan,require,mesh_actor):
    parts=desc['parts']
    roof=mesh_actor(world,parts['floor']['name'])
    if step in ('floor','edgefloor'):
        for x in range(2440,2769,20):
            for y in (1021,1060,1190,1260,1315,1348,1369.75):
                if y>=1348 and not 2460<x<2568:
                    continue
                hit=scan(world,(x,y,744),(x,y,728),[player])
                require(hit,[roof],f'Roof stair floor edge X{x} Y{y:g}')
                if hit:assert abs(hit[5].z-740)<.25
        return
    side_axes={
        'north':(0,2435,2770,1815,1853),
        'east':(1,1385,1830,2772,2805),
        'south':(0,2437,2774,1381,1325),
        'west':(1,1385,1830,2428,2396),
    }
    if step in side_axes:
        surface=mesh_actor(world,parts[step]['name'])
        frames=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                if actor.actor_has_tag('MansionRoomFrame_F1_SVC_RoofExit')]
        axis,lo,hi,near,far=side_axes[step]
        for t in range(lo,hi,25):
            heights=(744,769,*range(797,1015,25),953,958) if step=='south' else (744,769,*range(797,1015,25))
            for z in heights:
                a,b=((near,t,z),(far,t,z)) if axis else ((t,near,z),(t,far,z))
                hit=scan(world,a,b,[player,*frames])
                if step=='south' and 2454<t<2574 and z<952:
                    assert not hit,('Roof exit opening is blocked',t,z)
                else:
                    require(hit,[surface],f'Roof {step} wall at {a}')
        return
    if step=='edgewalls':
        for side,x,far in (('west',2429,2397),('east',2770,2801)):
            for cap,y,back in (('north',1816,1851),('south',1383,1341)):
                joined=[mesh_actor(world,parts[key]['name']) for key in (side,cap)]
                for z in range(750,1015,25):
                    require(scan(world,(x,y,z),(far,back,z),[player]),joined,f'Roof {side}/{cap} join at Z{z}')
        return
    cap=mesh_actor(world,parts['ceiling']['name'])
    if step=='ceiling':
        points=[(x,y) for x in range(2431,2769,25) for y in range(1383,1822,25)]
    else:
        points=[(x,y) for x in range(2431,2770,25) for y in (1364,1824,1844)]
        points.extend((x,y) for x in (2400,2423,2777,2800) for y in range(1380,1840,25))
    walls=[mesh_actor(world,parts[key]['name']) for key in side_axes]
    for x,y in points:
        hit=scan(world,(x,y,1009),(x,y,1022),[player,*walls])
        require(hit,[cap],f'Roof cap underside X{x} Y{y}')
        if hit:assert abs(hit[5].z-1015)<.25


def audit_upper_landing(step, desc, world, player, scan, require, mesh_actor):
    deck = mesh_actor(world, UPPER_DECK['name'])
    guard = mesh_actor(world, UPPER_GUARD['name'])
    upper_hall = mesh_actor(world, 'SM_Mansion_UpperServiceHallFloor')

    if step in ('ceiling','edgetop'):
        stations = (1311,1335,1351,1369) if step=='ceiling' else (1300.25,1369.75)
        for x in range(2432,2769,25):
            for y in stations:
                hit=scan(world,(x,y,349),(x,y,359),[player])
                require(hit,[deck],f'Upper soffit at X{x} Y{y:g}')
                if hit:assert abs(hit[5].z-355)<.25
        for x in (2450,2514,2687,2750):
            hit=scan(world,(x,1420,340),(x,1420,390),[player])
            assert not hit, ('Deck crosses the stair void',x)
        for x in range(2615,2766,25):
            require(scan(world,(x,1348,425),(x,1377,425),[player]),[guard],f'Upper fall guard at X{x}')

    if step in ('edgefloor','edgetop'):
        for x in range(2440,2766,25):
            for y in (1299.75,1300.25,1311):
                hit=scan(world,(x,y,387),(x,y,372),[player,guard])
                require(hit,[upper_hall if y<1300 else deck],f'Upper slab splice X{x} Y{y:g}')
                if hit:assert abs(hit[5].z-380)<.25
    if step=='edgewalls':
        core=mesh_actor(world,'SM_Mansion_B1_StairCore')
        lower_guard=mesh_actor(world,'SM_Mansion_G_ServiceLandingGuard')
        for side,x,outer in (('west',2427,2405),('east',2772,2795)):
            sidewall=mesh_actor(world,desc['parts'][side]['name'])
            for wall_name,inside_y,outside_y in (('north',1819,1850),('south',1327,1295)):
                cap=mesh_actor(world,desc['parts'][wall_name]['name'])
                for z in range(10,340,25):
                    hit=scan(world,(x,inside_y,z),(outer,outside_y,z),[player,lower_guard])
                    require(hit,[core,sidewall,cap],f'{side} / {wall_name} stair corner at Z{z}')


def audit_upper_stair(world, player, scan, require, mesh_actor):
    actors=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
    modules={actor.static_mesh_component.static_mesh.get_name():actor for actor in actors
             if actor.actor_has_tag('MansionGroundServiceStairFlight')}
    assert len(modules)==10,modules.keys()
    deck=mesh_actor(world,UPPER_DECK['name'])
    landing=mesh_actor(world,'SM_Mansion_G_ServiceLanding')
    for actor in modules.values():
        scale=actor.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
    for z, center, base, direction, name in (
        (0,2687,1370,1,'SM_Pilot_Upper_Flight_1'),
        (190,2514,1670,-1,'SM_Pilot_Upper_Flight_2'),
    ):
        for i in range(10):
            y=base+direction*(i*30+15)
            height=z+(i+1)*380/22
            hit=scan(world,(center,y,height+5),(center,y,height-6),[player])
            require(hit,[modules[name]],f'Upper stair tread {name} at Y{y}')
            if hit:assert abs(hit[5].z-height)<.35
    for x,y,z,surface in (
        (2687,1369.7,0,landing),(2687,1700,190,modules['SM_Pilot_Upper_TurnLanding']),
        (2514,1725,190,modules['SM_Pilot_Upper_TurnLanding']),(2514,1369.7,380,deck),
    ):
        hit=scan(world,(x,y,z+6),(x,y,z-8),[player])
        require(hit,[surface],f'Stair landing at {x}, {y}')
        if hit:assert abs(hit[5].z-z)<.35
    for tag,x,z in (('G_SVC',2514,0),('G_SVC_UpStart',2687.5,0),('G_SVC_UpperExit',2514,380)):
        frame,=[a for a in actors if a.actor_has_tag('MansionRoomFrame_'+tag)]
        assert frame.static_mesh_component.static_mesh.get_name()=='SM_PH_GalleryFrame_120'
        assert str(frame.static_mesh_component.get_collision_profile_name())=='BlockAll'
        location=frame.get_actor_location()
        assert abs(location.x-x)<.1 and abs(location.z-z)<.1
        for height in (55,110,175):
            y=location.y
            hits=[scan(world,(x,y,z+height),(x+dx,y,z+height),[player]) for dx in (-70,70)]
            assert all(hit and hit[9]==frame for hit in hits),hits
            assert abs(hits[1][5].x-hits[0][5].x-110)<.3,hits
    return 110


def audit_stair(step, world, player, scan, require, mesh_actor, manifest, opening):
    floor = mesh_actor(world, 'SM_Mansion_B1_Foundation')
    core = mesh_actor(world, 'SM_Mansion_B1_StairCore')
    hall = mesh_actor(world, 'SM_Mansion_LowerServiceHallNorth')
    landing = mesh_actor(world, 'SM_Mansion_G_ServiceLanding')

    def check(start, end, expected, ignore=(player,), elevation=None):
        hit = scan(world, start, end, ignore)
        require(hit, expected, f'Stair {step} at {start}')
        if hit and elevation is not None:
            assert abs(hit[5].z-elevation) < .35, (start, elevation, hit[5].z)

    if step in ('floor', 'walk'):
        entries=json.loads(manifest.read_text(encoding='utf-8'))['assets']
        oak,=[entry for entry in entries if entry['id']=='MI_PilotOakUV']
        assert oak['source']=='https://polyhaven.com/a/oak_wood_planks' and oak['license']=='CC0-1.0'
        for x in (2465, 2514, 2687, 2740):
            for y in (1240, 1345):
                check((x,y,-351),(x,y,-372),[floor],elevation=-360)
        check((2687,1300,-351),(2687,1300,-372),[floor],elevation=-360)
        for x,begin,sign,base,name in (
            (2687,1370,1,-360,'SM_Pilot_Lower_Flight_1'),
            (2514,1670,-1,-180,'SM_Pilot_Lower_Flight_2'),
        ):
            flight = mesh_actor(world,name,approved_material=oak['path'])
            for index in range(9):
                y=begin+sign*(index+.5)*300/9
                z=base+(index+1)*18
                check((x,y,z+8),(x,y,z-8),[flight],elevation=z)
        turn=mesh_actor(world,'SM_Pilot_Lower_TurnLanding',approved_material=oak['path'])
        for x in (2514,2687):
            for y in (1700,1750,1800):
                check((x,y,-172),(x,y,-188),[turn],elevation=-180)
        for y in (1240,1300,1350):
            check((2514,y,7),(2514,y,-9),[landing],elevation=0)

    walls = ('north','east','south','west') if step=='edgewalls' else (step,)
    for side in walls:
        if side not in ('north','east','south','west'):
            continue
        expected=[hall,core] if side=='south' else [core]
        low, high = (2435,2770) if side in ('north','south') else (1330,1826)
        stations=range(low,high,25)
        if step=='edgewalls':
            stations=(low,high-1)
        for value in stations:
            for z in (-357,-314,-255,-151,-105,-42):
                if side=='north':
                    a,b=(value,1819,z),(value,1868,z)
                elif side=='south':
                    a,b=(value,1325,z),(value,1286,z)
                    if opening[0]<value<opening[1] and z < -140:
                        assert not scan(world,a,b,[player]), ('blocked stair opening',value,z)
                        continue
                elif side=='east':
                    a,b=(2773,value,z),(2817,value,z)
                else:
                    a,b=(2426,value,z),(2383,value,z)
                check(a,b,expected)

    if step=='edgefloor':
        for x,y in (
            *((x,y) for x in range(2440,2770,20) for y in (1335,1821)),
            *((x,y) for x in (2432,2771) for y in range(1335,1825,20)),
        ):
            check((x,y,-351),(x,y,-371),[floor],elevation=-360)

    if step in ('ceiling','edgetop'):
        for x in range(2450,2755,30):
            for y in ((1235,1260,1350) if step=='ceiling' else (1215,1366)):
                check((x,y,-35),(x,y,-19),[landing],elevation=-25)
        for x in (2514,2687):
            for y in (1700,1750,1800):
                hit=scan(world,(x,y,-170),(x,y,31),[player])
                assert not hit, ('turn landing headroom',x,y,hit[5] if hit else None)

    if step in ('door','walk'):
        frame,=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
                if actor.actor_has_tag('MansionRoomFrame_SVC')]
        mesh=frame.static_mesh_component.static_mesh
        assert mesh.get_name()=='SM_PH_GalleryFrame_120'
        scale=frame.get_actor_scale3d()
        assert (scale.x,scale.y,scale.z)==(1.,1.,1.)
        location=frame.get_actor_location()
        x,y,z=location.x,location.y,location.z
        assert abs(x-sum(opening)/2)<.1 and abs(y-1300)<=10 and z==-360
        widths=[]
        for h in (-305,-250,-185):
            hits=[scan(world,(x,y,h),(end,y,h),[player]) for end in (opening[0]-15,opening[1]+15)]
            assert all(hit and hit[9]==frame for hit in hits),hits
            widths.append(hits[1][5].x-hits[0][5].x)
        assert abs(min(widths)-110)<.3,widths
        return round(min(widths),2)
