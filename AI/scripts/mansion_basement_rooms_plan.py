"""Rooms fitted to the existing basement foundation and level changes."""
from mansion_lift_landings import SHAFT

BASEMENT_ROOMS = {
    'B_HALL': ('WellnessHall', 'mansion-wellness-hall'),
    'B_SPINE': ('LowerServiceHall', 'mansion-lower-service-hall'),
    'CIN': ('Cinema', 'mansion-cinema'),
    'WINE': ('WineCellar', 'mansion-wine-cellar'),
    'MEDIA': ('MediaStore', 'mansion-media-store'),
    'STAFF': ('BasementStaffRoom', 'mansion-basement-staff-room'),
    'WC_B': ('BasementStaffBath', 'mansion-basement-staff-bath'),
    'TOWEL': ('LinenStore', 'mansion-linen-store'),
    'SPA': ('IndoorPool', 'mansion-indoor-pool'),
    'GYM': ('BasementGym', 'mansion-basement-gym'),
    'CHANGE': ('PoolChangingRoom', 'mansion-pool-changing-room'),
    'MASS': ('BasementTreatmentRoom', 'mansion-basement-treatment-room'),
    'WELL_STORE': ('BasementSpaStore', 'mansion-spa-store'),
    'PLANT': ('BasementMechanicalRoom', 'mansion-basement-plant'),
    'SEC': ('BasementSecurityRoom', 'mansion-basement-security'),
    'B_BACK': ('BackServiceHall', 'mansion-back-service-hall'),
    'WORK': ('MaintenanceWorkshop', 'mansion-maintenance-workshop'),
    'STORE': ('BasementSecureStorage', 'mansion-secure-storage'),
    'SVC': ('BasementServiceStair', 'mansion-basement-service-stairs'),
    'LIFT': ('BasementLiftLanding', 'mansion-lift-lobby'),
}
SOUTH_ROOMS = ('CIN', 'WINE', 'MEDIA', 'STAFF', 'WC_B', 'TOWEL')
BASEMENT_ENTRIES = dict(B_HALL='B_SPINE', B_SPINE='B_HALL', CIN='B_HALL', WINE='B_HALL',
                        MEDIA='B_HALL', STAFF='B_HALL', WC_B='STAFF', TOWEL='B_SPINE', SPA='B_HALL',
                        GYM='B_HALL', CHANGE='SPA', MASS='B_HALL', WELL_STORE='MASS', PLANT='B_SPINE', SEC='PLANT',
                        B_BACK='SEC', WORK='B_BACK', STORE='WORK', SVC='B_SPINE', LIFT='B_SPINE')
FOUNDATION = 'SM_Mansion_B1_Foundation'
OUTER_WALL = 'SM_Mansion_B1_ExteriorWall'
WIDE_PARTITION = 'SM_Mansion_B1_WideDoorPartition'

def service_stair_opening(level):
    center, span = next(row[3:5] for row in level['doors'] if row[:2] == ['SVC','B_SPINE'])
    if center == 25.8 and span == 1:
        return (2635,2740)  # Existing as-built rough opening before the frame is fitted.
    return tuple(round((center+sign*span/2)*100,2) for sign in (-1,1))

def basement_room(plan, key):
    level = plan['rooms']['B1']
    _, name, left, front, width, depth, _ = next(item for item in level['rooms'] if item[0] == key)
    x0, y0, x1, y1 = (round(value * 100) for value in (left, front, left + width, front + depth))
    floor = round(level['z'] * 100)
    ceiling = -50
    stem, reference = BASEMENT_ROOMS[key]
    prefix = 'SM_Mansion_' + stem
    if key in SOUTH_ROOMS:
        return south_room(level, key, name, reference, (x0, y0, x1, y1), floor, ceiling)
    if key == 'SPA':
        return pool_room(level, name, reference, (x0, y0, x1, y1), floor, ceiling)
    if key == 'GYM':
        return gym_room(level, name, reference, (x0, y0, x1, y1), floor, ceiling)
    if key in ('CHANGE', 'MASS', 'WELL_STORE'):
        return wellness_amenity(level, key, name, reference, (x0, y0, x1, y1), floor, ceiling)
    if key == 'PLANT':
        return mechanical_room(plan, name, reference, (x0, y0, x1, y1), floor, ceiling)
    if key == 'SEC':
        return security_room(level, name, reference, (x0, y0, x1, y1), floor, ceiling)
    if key in ('B_BACK','WORK','STORE'):
        return rear_service_room(level, key, name, reference, (x0, y0, x1, y1), floor, ceiling)
    if key == 'SVC':
        hall=basement_room(plan,'B_SPINE')
        south=dict(hall['parts']['north'],origin=(*hall['room'][:2],floor),folder='Anterooms')
        return dict(key=key, name=name, reference=reference, room=[x0,y0,x1,y1],
                    entry_room='B_SPINE', approach=FOUNDATION, floor=floor, ceiling=ceiling,
                    door=service_stair_opening(level), entrance='south', level='B1', parts={'south':south})
    if key == 'LIFT':
        return lift_landing(level,name,reference,(x0,y0,x1,y1),floor,ceiling)

    def partition(boundary, side, extra=()):
        cuts = []
        for owner, _, direction, center, span, _ in level['doors']:
            if owner == key and direction == side:
                a, b = (round((center + sign * span / 2) * 100, 2) for sign in (-1, 1))
                cuts.append((a, boundary - 11, floor - 6, b, boundary + 11, floor + 220))
        cuts.extend((a, boundary - 11, floor - 6, b, boundary + 11, floor + 220) for a, b in extra)
        low, high = (-4, 2392) if key == 'B_HALL' else (2392 if side=='S' else 2408, 3604)
        return dict(pieces=[(low, boundary - 10, floor - 5, high, boundary + 10, -25)],
                    cuts=cuts, finish='Plaster',
                    **({'flush_joint_x':2392} if side=='S' else {}))

    entry_side = 'east' if key == 'B_HALL' else 'west'
    outer_side = 'west' if key == 'B_HALL' else 'east'
    ceiling_limits = (-12, 2406) if key == 'B_HALL' else (2404, 3612)
    # The lowest stair enters north of the service hall at X2687.
    stair_opening = (service_stair_opening(level),) if key == 'B_SPINE' else ()
    parts = {
        'floor': dict(name=FOUNDATION, finish='Concrete', material_name='MI_PilotConcrete'),
        'north': dict(name=prefix + 'North', **partition(y1, 'N', stair_opening)),
        entry_side: dict(name=WIDE_PARTITION, cuts=[(2390, 1060, floor - 6, 2410, 1240, -110)]),
        'south': dict(name=prefix + 'South', **partition(y0, 'S')),
        outer_side: dict(name=OUTER_WALL),
        'ceiling': dict(name=prefix + 'Ceiling', pieces=[(ceiling_limits[0], y0 - 6, ceiling, ceiling_limits[1], y1 + 6, -25)],
                        finish='Plaster'),
    }
    return dict(key=key, name=name, reference=reference, room=[x0, y0, x1, y1], approach=FOUNDATION,
                entry_room='B_SPINE' if key == 'B_HALL' else 'B_HALL',
                floor=floor, ceiling=ceiling, door=[1060, 1240], entrance=entry_side,
                level='B1', parts=parts, existing_frame='SM_Mansion_WideDoorFrame')


def lift_landing(level,name,reference,bounds,floor,ceiling):
    x0,y0,x1,y1=bounds

    def opening(owner,target):
        _,_,_,center,span,_=next(row for row in level['doors'] if row[:2]==[owner,target])
        return tuple(round((center+sign*span/2)*100,2) for sign in (-1,1))

    door=opening('B_SPINE','LIFT')
    rear=opening('LIFT','B_BACK')
    left,front,right,back=SHAFT
    parts={
        'floor':dict(name=FOUNDATION,finish='Concrete',material_name='MI_PilotConcrete'),
        'north':dict(name='SM_Mansion_BackServiceHallSouth',others=['SM_Mansion_B1_StairCore'],
                     cuts=[(rear[0],y1-11,floor-6,rear[1],y1+11,floor+220)]),
        'east':dict(name='SM_Mansion_BasementMechanicalRoomWest'),
        'south':dict(name='SM_Mansion_LowerServiceHallNorth'),
        'west':dict(name='SM_Mansion_B1_StairCore'),
        'ceiling':dict(name='SM_Mansion_BasementLiftLandingCeiling',finish='Plaster',
                       pieces=[(x0+4,y0,ceiling,x1,y1,-25)],
                       cuts=[(left,front,ceiling-1,right,back,-24)]),
    }
    return dict(key='LIFT',name=name,reference=reference,room=list(bounds),approach=FOUNDATION,
                entry_room='B_SPINE',floor=floor,ceiling=ceiling,door=door,entrance='south',
                level='B1',parts=parts,shaft=(left,front,right,back),rear_opening=rear)


def south_room(level, key, name, reference, bounds, floor, ceiling):
    x0, y0, x1, y1 = bounds
    assert y0 == 400 and y1 == 1000
    prefix = 'SM_Mansion_' + BASEMENT_ROOMS[key][0]
    entry, _, direction, center, span, _ = next(row for row in level['doors'] if row[1] == key)
    opening = [round((center + sign * span / 2) * 100, 2) for sign in (-1, 1)]
    entrance = {'S': 'north', 'E': 'west'}[direction]
    north_walls = []
    if x0 < 2400:
        north_walls.append('SM_Mansion_WellnessHallSouth')
    if x0 < 2400 < x1:
        north_walls.append(WIDE_PARTITION)
    if x1 > 2400:
        north_walls.append('SM_Mansion_LowerServiceHallSouth')
    west = OUTER_WALL if x0 == 0 else 'SM_Mansion_' + BASEMENT_ROOMS[SOUTH_ROOMS[SOUTH_ROOMS.index(key) - 1]][0] + 'East'

    def east_doors():
        for owner, _, side, position, width, _ in level['doors']:
            if owner != key or side != 'E':
                continue
            midpoint, half = position * 100, width * 50
            yield (x1 - 11, midpoint - half, floor - 6, x1 + 11, midpoint + half, floor + 220)

    parts = {
        'floor': dict(name=FOUNDATION, finish='Concrete', material_name='MI_PilotConcrete'),
        'north': dict(name=north_walls[0], others=north_walls[1:]),
        'east': dict(name=OUTER_WALL, exterior='east') if x1 == 3600 else
                dict(name=prefix + 'East', pieces=[(x1 - 10, y0 - 4, floor - 5, x1 + 10, y1 - 6, -25)],
                     cuts=list(east_doors()), finish='Plaster'),
        'south': dict(name=OUTER_WALL, exterior='south'),
        'west': dict(name=west, **({'exterior':'west'} if west==OUTER_WALL else {})),
        'ceiling': dict(name=prefix + 'Ceiling', pieces=[(x0 - (12 if x0 == 0 else 0), y0 - 12, ceiling,
                                                         x1 + (12 if x1 == 3600 else 0), y1, -25)],
                        finish='Plaster'),
    }
    return dict(key=key, name=name, reference=reference, room=list(bounds), approach=FOUNDATION,
                entry_room=entry, floor=floor, ceiling=ceiling, door=opening, entrance=entrance,
                level='B1', parts=parts)


def pool_room(level, name, reference, bounds, floor, ceiling):
    x0, y0, x1, y1 = bounds
    _, _, _, entry_center, entry_span, _ = next(row for row in level['doors'] if row[:2] == ['B_HALL', 'SPA'])
    _, _, _, change_center, change_span, _ = next(row for row in level['doors'] if row[:2] == ['SPA', 'CHANGE'])
    entry_lo, entry_hi = (round((entry_center + sign * entry_span / 2) * 100) for sign in (-1, 1))
    change_lo, change_hi = (round((change_center + sign * change_span / 2) * 100) for sign in (-1, 1))
    parts = {
        'floor': dict(name=FOUNDATION, finish='Concrete', material_name='MI_PilotConcrete'),
        'north': dict(name=OUTER_WALL, exterior='north'),
        'east': dict(name='SM_Mansion_IndoorPoolEast',
                     pieces=[(x1 - 10, y0 + 6, floor - 5, x1 + 10, y1 + 4, -25)],
                     cuts=[(x1 - 11, change_lo, floor - 6, x1 + 11, change_hi, floor + 220)],
                     finish='Plaster'),
        'south': dict(name='SM_Mansion_WellnessHallNorth'),
        'west': dict(name=OUTER_WALL, exterior='west'),
        'ceiling': dict(name='SM_Mansion_IndoorPoolCeiling',
                        pieces=[(x0 - 12, y0, ceiling, x1, y1 + 12, -25)], finish='Plaster'),
    }
    return dict(key='SPA', name=name, reference=reference, room=list(bounds), approach=FOUNDATION,
                entry_room='B_HALL', floor=floor, ceiling=ceiling, door=[entry_lo, entry_hi], entrance='south',
                level='B1', parts=parts)


def gym_room(level, name, reference, bounds, floor, ceiling):
    x0, y0, x1, y1 = bounds
    _, _, _, center, span, _ = next(row for row in level['doors'] if row[:2] == ['B_HALL', 'GYM'])
    lo, hi = (round((center + sign * span / 2) * 100) for sign in (-1, 1))
    outside = next(row for row in level['rooms'] if row[0] == 'LIGHT')
    lightwell_south = round(outside[3] * 100)
    parts = {
        'floor': dict(name=FOUNDATION, finish='Concrete', material_name='MI_PilotConcrete'),
        'north': dict(name='SM_Mansion_BasementGymNorth',
                      pieces=[(x0 + 6, y1 - 10, floor - 5, x1 - 6, y1 + 10, -25)], finish='Plaster'),
        # This partition continues into the changing room up to the lightwell return.
        'east': dict(name='SM_Mansion_BasementGymEast',
                     pieces=[(x1 - 10, y0 + 6, floor - 5, x1 + 10, lightwell_south + 4, -25)],
                     finish='Plaster'),
        'south': dict(name='SM_Mansion_WellnessHallNorth'),
        'west': dict(name='SM_Mansion_IndoorPoolEast'),
        'ceiling': dict(name='SM_Mansion_BasementGymCeiling',
                        pieces=[(x0, y0, ceiling, x1, y1, -25)], finish='Plaster'),
    }
    return dict(key='GYM', name=name, reference=reference, room=list(bounds), approach=FOUNDATION,
                entry_room='B_HALL', floor=floor, ceiling=ceiling, door=[lo, hi], entrance='south',
                level='B1', parts=parts)


def wellness_amenity(level, key, name, reference, bounds, floor, ceiling):
    x0, y0, x1, y1 = bounds
    entry_room, _, direction, center, span, _ = next(row for row in level['doors'] if row[1] == key)
    lo, hi = (round((center + sign * span / 2) * 100) for sign in (-1, 1))
    if key == 'CHANGE':
        walls = {
            'north': dict(name=OUTER_WALL, exterior='north'),
            'east': dict(name='SM_Mansion_BasementGymEast', others=[OUTER_WALL]),
            'south': dict(name='SM_Mansion_BasementGymNorth'),
            'west': dict(name='SM_Mansion_IndoorPoolEast'),
        }
        ceiling_bounds = (x0, y0, ceiling, x1 + 12, y1 + 12, -25)
    elif key == 'WELL_STORE':
        walls = {
            'north': dict(name=OUTER_WALL, exterior='north'),
            'east': dict(name='SM_Mansion_BasementTreatmentRoomEast'),
            'south': dict(name='SM_Mansion_BasementTreatmentRoomNorth'),
            'west': dict(name='SM_Mansion_BasementGymEast'),
        }
        ceiling_bounds = (x0, y0, ceiling, x1, y1 + 12, -25)
    else:
        _, _, _, store_center, store_span, _ = next(row for row in level['doors'] if row[:2] == ['MASS', 'WELL_STORE'])
        store_lo, store_hi = (round((store_center + sign * store_span / 2) * 100) for sign in (-1, 1))
        lightwell = next(row for row in level['rooms'] if row[0] == 'LIGHT')
        lightwell_south = round(lightwell[3] * 100)
        walls = {
            'north': dict(name='SM_Mansion_BasementTreatmentRoomNorth',
                          pieces=[(x0 + 6, y1 - 10, floor - 5, x1 - 6, y1 + 10, -25)],
                          cuts=[(store_lo, y1 - 11, floor - 6, store_hi, y1 + 11, floor + 220)],
                          finish='Plaster'),
            # The stair enclosure already closes the east side up to its north return.
            'east': dict(name='SM_Mansion_BasementTreatmentRoomEast', others=['SM_Mansion_B1_StairCore'],
                         pieces=[(x1 - 10, 1860, floor - 5, x1 + 10, lightwell_south + 4, -25),
                                 (x1 - 6, 1856, floor - 4, x1 + 6, 1862, -26)],
                         finish='Plaster'),
            'south': dict(name='SM_Mansion_WellnessHallNorth'),
            'west': dict(name='SM_Mansion_BasementGymEast'),
        }
        ceiling_bounds = (x0, y0, ceiling, x1, y1, -25)
    stem, _ = BASEMENT_ROOMS[key]
    return dict(key=key, name=name, reference=reference, room=list(bounds), approach=FOUNDATION,
                entry_room=entry_room, floor=floor, ceiling=ceiling, door=[lo, hi],
                entrance={'E': 'west', 'N': 'south'}[direction], level='B1',
                parts=dict(floor=dict(name=FOUNDATION, finish='Concrete', material_name='MI_PilotConcrete'),
                           **walls, ceiling=dict(name=f'SM_Mansion_{stem}Ceiling',
                                                 pieces=[ceiling_bounds], finish='Plaster')))


def mechanical_room(plan, name, reference, bounds, floor, ceiling):
    x0, y0, x1, y1 = bounds
    doors = plan['rooms']['B1']['doors']
    _, _, _, center, span, _ = next(row for row in doors if row[:2] == ['B_SPINE', 'PLANT'])
    lo, hi = (round((center + sign * span / 2) * 100) for sign in (-1, 1))
    _, _, _, center, span, _ = next(row for row in doors if row[:2] == ['PLANT', 'SEC'])
    sec_lo, sec_hi = (round((center + sign * span / 2) * 100) for sign in (-1, 1))
    bottom, top = floor - 5, -25
    drain_y, drain_end = 1440, 1680
    south = basement_room(plan, 'B_SPINE')
    south_wall = dict(south['parts']['north'], origin=(*south['room'][:2], floor), folder='Anterooms')
    parts = {
        'floor': dict(name=FOUNDATION, finish='Concrete', material_name='MI_PilotConcrete'),
        'north': dict(name='SM_Mansion_BasementMechanicalRoomNorth',
                      pieces=[(x0 + 6, y1 - 10, bottom, x1 + 4, y1 + 10, top)],
                      cuts=[(sec_lo, y1 - 11, floor - 6, sec_hi, y1 + 11, floor + 220)],
                      finish='Plaster'),
        'east': dict(name=OUTER_WALL, exterior='east',
                     cuts=[(x1 - 1, drain_y, floor - 6, x1 + 41, drain_end, floor + 230)]),
        'south': south_wall,
        'west': dict(name='SM_Mansion_BasementMechanicalRoomWest',
                     pieces=[(x0 - 10, y0 + 6, bottom, x0 + 10, y1 + 4, top)], finish='Plaster'),
        'ceiling': dict(name='SM_Mansion_BasementMechanicalRoomCeiling',
                        pieces=[(x0, y0, ceiling, x1 + 12, y1, top)], finish='Plaster'),
    }
    return dict(key='PLANT', name=name, reference=reference, room=list(bounds), approach=FOUNDATION,
                entry_room='B_SPINE', floor=floor, ceiling=ceiling, door=[lo, hi], entrance='south',
                level='B1', parts=parts)


def security_room(level, name, reference, bounds, floor, ceiling):
    x0, y0, x1, y1 = bounds
    _, _, _, center, span, _ = next(row for row in level['doors'] if row[:2] == ['PLANT', 'SEC'])
    lo, hi = (round((center + sign * span / 2) * 100) for sign in (-1, 1))
    _, _, _, center, span, _ = next(row for row in level['doors'] if row[:2] == ['B_BACK', 'SEC'])
    rear_lo, rear_hi = (round((center + sign * span / 2) * 100) for sign in (-1, 1))
    bottom, top = floor - 5, -25
    parts = {
        'floor': dict(name=FOUNDATION, finish='Concrete', material_name='MI_PilotConcrete'),
        'north': dict(name='SM_Mansion_BasementSecurityRoomNorth',
                      pieces=[(x0 + 6, y1 - 10, bottom, x1 + 4, y1 + 10, top)], finish='Plaster'),
        'east': dict(name=OUTER_WALL, exterior='east'),
        'south': dict(name='SM_Mansion_BasementMechanicalRoomNorth'),
        'west': dict(name='SM_Mansion_BasementSecurityRoomWest',
                     pieces=[(x0 - 10, y0 + 6, bottom, x0 + 10, y1 + 4, top)],
                     cuts=[(x0 - 11, rear_lo, floor - 6, x0 + 11, rear_hi, floor + 220)],
                     finish='Plaster'),
        'ceiling': dict(name='SM_Mansion_BasementSecurityRoomCeiling',
                        pieces=[(x0, y0, ceiling, x1 + 12, y1, top)], finish='Plaster'),
    }
    return dict(key='SEC', name=name, reference=reference, room=list(bounds), approach=FOUNDATION,
                entry_room='PLANT', floor=floor, ceiling=ceiling, door=[lo, hi], entrance='south',
                level='B1', parts=parts)


def rear_service_room(level, key, name, reference, bounds, floor, ceiling):
    x0, y0, x1, y1 = bounds
    bottom, top = floor - 5, -25
    entry_room = BASEMENT_ENTRIES[key]

    def opening(owner, target):
        _, _, _, center, span, _ = next(row for row in level['doors'] if row[:2] == [owner, target])
        return [round((center + sign * span / 2) * 100) for sign in (-1, 1)]

    if key == 'B_BACK':
        workshop_lo, workshop_hi = opening('B_BACK','WORK')
        lift_lo, lift_hi = opening('LIFT','B_BACK')
        walls = {
            'north': dict(name='SM_Mansion_BackServiceHallNorth',
                          pieces=[(x0 + 6, y1 - 10, bottom, x1 - 6, y1 + 10, top)],
                          cuts=[(workshop_lo, y1 - 11, floor - 6, workshop_hi, y1 + 11, floor + 220)],
                          finish='Plaster'),
            'east': dict(name='SM_Mansion_BasementSecurityRoomWest'),
            'south': dict(name='SM_Mansion_BackServiceHallSouth', others=['SM_Mansion_B1_StairCore'],
                          pieces=[(2810, y0 - 10, bottom, x1 + 4, y0 + 10, top),
                                  (2806, y0 - 8, bottom + 1, 2812, y0 + 8, top - 1)],
                          cuts=[(lift_lo, y0 - 11, floor - 6, lift_hi, y0 + 11, floor + 220)],
                          finish='Plaster'),
            'west': dict(name='SM_Mansion_BasementTreatmentRoomEast', others=['SM_Mansion_B1_StairCore']),
        }
        entrance, door = 'east', opening('B_BACK','SEC')
        ceiling_bounds = (x0, y0, ceiling, x1, y1, top)
    elif key == 'WORK':
        store_lo, store_hi = opening('WORK','STORE')
        walls = {
            'north': dict(name=OUTER_WALL, exterior='north'),
            'east': dict(name='SM_Mansion_MaintenanceWorkshopEast',
                         pieces=[(x1 - 10, y0 + 6, bottom, x1 + 10, y1 + 4, top)],
                         cuts=[(x1 - 11, store_lo, floor - 6, x1 + 11, store_hi, floor + 220)],
                         finish='Plaster'),
            'south': dict(name='SM_Mansion_BackServiceHallNorth'),
            'west': dict(name='SM_Mansion_BasementTreatmentRoomEast', others=[OUTER_WALL]),
        }
        entrance, door = 'south', opening('B_BACK','WORK')
        ceiling_bounds = (x0 - 12, y0, ceiling, x1, y1 + 12, top)
    else:
        walls = {
            'north': dict(name=OUTER_WALL, exterior='north'),
            'east': dict(name=OUTER_WALL, exterior='east'),
            'south': dict(name='SM_Mansion_BasementSecurityRoomNorth'),
            'west': dict(name='SM_Mansion_MaintenanceWorkshopEast'),
        }
        entrance, door = 'west', opening('WORK','STORE')
        ceiling_bounds = (x0, y0, ceiling, x1 + 12, y1 + 12, top)

    stem, _ = BASEMENT_ROOMS[key]
    return dict(key=key, name=name, reference=reference, room=list(bounds), approach=FOUNDATION,
                entry_room=entry_room, floor=floor, ceiling=ceiling, door=door, entrance=entrance,
                level='B1', parts=dict(floor=dict(name=FOUNDATION, finish='Concrete', material_name='MI_PilotConcrete'),
                                       **walls, ceiling=dict(name='SM_Mansion_' + stem + 'Ceiling',
                                                             pieces=[ceiling_bounds], finish='Plaster')))
