"""Find a gravity outlet outside the measured walking strip."""
import heapq
import json
import math
import sys
from pathlib import Path


MOUTH = (5300, 1560)
WALK_HALF = 50
CHANNEL_HALF = 60
SILL = -365.0
GRADE = .02
CLEARANCE = 160
STEPS = tuple((x,y) for x in (-50,0,50) for y in (-50,0,50) if x or y)


def segment_distance(point, a, b):
    dx,dy = b[0]-a[0],b[1]-a[1]
    size = dx*dx+dy*dy
    t = min(1,max(0,((point[0]-a[0])*dx+(point[1]-a[1])*dy)/size))
    return math.hypot(point[0]-a[0]-t*dx,point[1]-a[1]-t*dy)


def trail_gap(point, points):
    return min(segment_distance(point,a,b) for a,b in zip(points,points[1:]))


def receiving_ground(point, ground, bed):
    """Check a continuous native bank beyond the planned end."""
    x,y = point
    for dx,dy in ((0,50),(-50,50),(-50,0),(50,50),(50,0)):
        rows = [(x+i*dx,y+i*dy) for i in range(1,7)]
        if not all(p in ground for p in rows):
            continue
        heights = [ground[p][0] for p in rows]
        if heights[0] <= min(bed+2,ground[point][0]) and heights[-1] <= bed-15 and all(
                high <= low for low,high in zip(heights,heights[1:])):
            return rows
    return []


def find_outfall(point, ground, allowed, bed):
    """Find the lower bank across the existing split in the terrain."""
    x,y = point
    for span in range(150,351,50):
        end = (x-span,y)
        pipe_grade = GRADE*span
        if end not in allowed or not bed-pipe_grade-40 <= ground[end][0] <= bed-pipe_grade-4:
            continue
        rows = [(x-offset,y) for offset in range(50,span,50)]
        if not any(p not in ground for p in rows):
            continue
        tail = receiving_ground(end,ground,bed-pipe_grade)
        if tail and all(p in allowed for p in tail):
            return dict(start=list(point),end=list(end),span_cm=span,bed_start=round(bed,2),
                        bed_end=round(bed-pipe_grade,2),ground_end=ground[end][0],
                        probes=[[px,py,*(ground.get((px,py),[None,None]))] for px,py in rows]),tail
    return None


def solve(ground, walk, start, obstacles):
    allowed = {}
    for point,row in ground.items():
        gap = min(trail_gap(point,walk),math.dist(point,start))
        if gap < CLEARANCE or any(math.dist(point,center) < CHANNEL_HALF+radius+20 for center,radius in obstacles):
            continue
        sides = [(point[0]+dx,point[1]+dy) for dx,dy in STEPS]
        if point != MOUTH and not all(p in ground for p in sides):
            continue
        allowed[point] = gap
    assert MOUTH in allowed, 'The ditch inlet conflicts with the service route'
    queue = [(0.0,0.0,MOUTH)]
    costs = {MOUTH: 0.0}
    parent = {}
    while queue:
        cost,distance,point = heapq.heappop(queue)
        if cost != costs[point]:
            continue
        bed = SILL-distance*GRADE
        sink = receiving_ground(point,ground,bed) if ground[point][0] <= bed+1 else []
        if not all(p in allowed for p in sink):
            sink = []
        bridge = find_outfall(point,ground,allowed,bed)
        if sink or bridge:
            route = [point]
            while route[-1] != MOUTH:
                route.append(parent[route[-1]])
            return route[::-1], *(bridge or (None,sink))
        for dx,dy in STEPS:
            target = (point[0]+dx,point[1]+dy)
            if target not in allowed or (distance < 180 and dy<=0):
                continue
            run = math.hypot(dx,dy)
            length = distance+run
            cut = ground[target][0]-(SILL-length*GRADE)
            if not -10 <= cut <= 150:
                continue
            next_cost = cost+run*(1+(max(cut,0)/110)**2)
            if next_cost < costs.get(target,math.inf):
                costs[target] = next_cost
                parent[target] = point
                heapq.heappush(queue,(next_cost,length,target))
    raise RuntimeError('No supported outlet with space for a 120 cm channel and preserved footpath')


def main(root):
    ai = root/'AI'
    raw = json.loads((ai/'mansion_outlet_survey.json').read_text(encoding='utf-8'))['surface']
    ground = {tuple(map(int,key.split(','))):value for key,value in raw.items()}
    placement = json.loads((ai/'mansion_fresh_level.json').read_text(encoding='utf-8'))
    walk = [(r[0],r[1]) for r in placement['service_route']['waypoints_cm']]
    start = tuple(placement['start_cm'][:2])
    shrubs = [(tuple(r['root_contact_cm'][:2]),r['canopy_radius_cm']) for r in placement['service_plants']]
    trees = [(tuple(r['position_cm'][:2]),65)
             for r in placement['planted'] if 'shade tree' in r['label']]
    path, outfall, tail = solve(ground,walk,start,[*shrubs,*trees])
    length = 0.0
    bed = []
    for i,point in enumerate(path):
        if i:
            length += math.dist(path[i-1],point)
        z,label = ground[point]
        level = round(SILL-length*GRADE,2)
        separation = min(trail_gap(point,walk),math.dist(point,start))
        bed.append(dict(xy=list(point),existing_z=z,actor=label,bed_z=level,
                        cut_cm=round(z-level,2),distance_to_walk_cm=round(separation,2)))
    downstream = [[*point,*ground[point]] for point in tail]
    record = dict(length_cm=round(length,2),grade_percent=GRADE*100,channel_width_cm=CHANNEL_HALF*2,
                  footpath_width_cm=WALK_HALF*2,bed=bed,receiving_ground=downstream,
                  pipe_crossing=outfall,
                  survey_locations=len(ground),proposed_mouth_z=SILL,
                  clearance_from_footpath_cm=round(min(row['distance_to_walk_cm'] for row in bed)-WALK_HALF-CHANNEL_HALF,2),
                  max_cut_cm=max(row['cut_cm'] for row in bed))
    (ai/'mansion_ditch_outlet.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print('Length:',record['length_cm'],'mouth:',bed[0], 'outlet:',bed[-1])
    print('Max cut:',record['max_cut_cm'], 'walk separation:',record['clearance_from_footpath_cm'])
    print('Downstream:', downstream)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
