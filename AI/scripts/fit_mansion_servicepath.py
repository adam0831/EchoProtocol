"""Use measured native ground to extend the approach toward the planned service door."""
import heapq
import json
import math
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
LIB = unreal.EditorAssetLibrary
V = unreal.Vector
LABEL = 'East service path rock footing'
SUBGRADE = 'East service approach lower slope'
START = (5650,1475)
GOAL = (3950,1150)
STEP = 25
OFFSETS = ((-50,0),(50,0),(0,-50),(0,50),(-25,-25),(25,-25),(-25,25),(25,25))
NEIGHBOURS = [(x,y) for x in (-STEP,0,STEP) for y in (-STEP,0,STEP) if x or y]


def distance(a,b):
    return math.hypot(a[0]-b[0],a[1]-b[1])


def probe(x,y):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        WORLD,V(x,y,800),V(x,y,-550),'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
    if hit:
        data = hit.to_tuple()
        return round(data[5].z,2),data[7].z,data[9].get_actor_label()


def cells():
    result = {}
    samples = {(x,y):probe(x,y) for x in range(3825,5801,STEP) for y in range(325,2501,STEP)}
    for (x,y),hit in samples.items():
        supports = [samples.get((x+dx,y+dy)) for dx,dy in OFFSETS]
        if not hit or hit[1] < .70 or None in supports:
            continue
        if max(abs(height[0]-hit[0]) for height in supports) <= 38:
            result[x,y] = hit
    return result


def route(grid):
    if START not in grid or GOAL not in grid:
        return [],set()
    scores = {START:0}
    previous = {}
    queue = [(distance(START,GOAL),0,START)]
    while queue:
        _,cost,current = heapq.heappop(queue)
        if cost != scores[current]:
            continue
        if current == GOAL:
            path = [current]
            while path[-1] != START:
                path.append(previous[path[-1]])
            return list(reversed(path)),set(scores)
        for dx,dy in NEIGHBOURS:
            other = current[0]+dx,current[1]+dy
            if other not in grid:
                continue
            rise = abs(grid[other][0]-grid[current][0])
            run = distance(current,other)
            if rise > .62*run:
                continue
            if dx and dy and ((current[0]+dx,current[1]) not in grid or (current[0],current[1]+dy) not in grid):
                continue
            score = cost + run + rise*.8
            if score < scores.get(other,float('inf')):
                scores[other] = score
                previous[other] = current
                heapq.heappush(queue,(score+distance(other,GOAL),score,other))
    return [],set(scores)


def simplifies_between(grid,a,b):
    # Resample the entire shortcut and keep the same supported step envelope.
    count = max(1,math.ceil(distance(a,b)/(STEP/2)))
    previous = a
    for index in range(1,count+1):
        f = index/count
        point = tuple(round((s+(t-s)*f)/STEP)*STEP for s,t in zip(a,b))
        # The survey uses world grid multiples, including both route anchors.
        if point not in grid or abs(grid[point][0]-grid[previous][0]) > 22:
            return False
        previous = point
    return True


def simplify(grid,path):
    result = [path[0]]
    current = 0
    while current < len(path)-1:
        furthest = current+1
        for i in range(current+2,len(path)):
            if distance(path[current],path[i]) > 420:
                break
            if simplifies_between(grid,path[current],path[i]):
                furthest = i
        result.append(path[furthest])
        current = furthest
    return result


def lower_slope(receipt):
    shore = next(item for item in receipt['surroundings'] if item['label']=='East bank lower hillside')
    mesh = LIB.load_asset(shore['path'])
    assert isinstance(mesh,unreal.StaticMesh) and LIB.get_metadata_tag(mesh,'AI_Source') == shore['source']
    actor = next((a for a in SCENE.get_all_level_actors() if a.get_actor_label()==SUBGRADE),None)
    position = V(2040,1275,-430)
    rotation = unreal.Rotator(pitch=4,yaw=0)
    if actor is None:
        actor = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,position,rotation)
        actor.set_actor_label(SUBGRADE)
    actor.set_folder_path('Mansion/East service path')
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    if comp.get_editor_property('static_mesh') != mesh:
        assert comp.set_static_mesh(mesh)
    comp.set_collision_profile_name('BlockAll')
    actor.set_actor_location(position,False,False)
    actor.set_actor_rotation(rotation,False)
    below_basement = []
    for x in range(100,3601,175):
        for y in range(100,2801,175):
            hit = probe(x,y)
            if hit and hit[2]==SUBGRADE:
                below_basement.append((x,y,hit[0]))
    assert below_basement, 'The subgrade must carry the west side'
    high = max(z for _,_,z in below_basement)
    if high > -382:
        position.z -= math.ceil(high+382)
        actor.set_actor_location(position,False,False)
    record = dict(label=SUBGRADE,path=shore['path'],position_cm=[position.x,position.y,position.z],
                  yaw=0,pitch=4,source=shore['source'],scale=[1,1,1],basement_height_max_cm=min(high,-382))
    return record


def main():
    assert WORLD.get_name() == 'L_EchoProtocol_Mansion'
    receipt_path = AI/'mansion_fresh_level.json'
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    assert (AI/'backups/mansion-service-path/hashes.json').is_file()
    ground_fill = lower_slope(receipt)
    choices = json.loads((AI/'mansion_terrain_measurements.json').read_text(encoding='utf-8'))
    item = next(row for row in choices if row['key']=='coast_land_rocks_04')
    row, = item['meshes']
    mesh = LIB.load_asset(row['path'])
    assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12
    assert LIB.get_metadata_tag(mesh,'AI_Source') == item['url']
    assert LIB.get_metadata_tag(mesh,'AI_License') == 'CC0-1.0'
    body = mesh.get_editor_property('body_setup')
    body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    asset = next((a for a in SCENE.get_all_level_actors() if a.get_actor_label()==LABEL),None)
    if asset is None:
        asset = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,V(4280,1125,-326))
        asset.set_actor_label(LABEL)
    asset.set_folder_path('Mansion/East service path')
    comp = asset.get_component_by_class(unreal.StaticMeshComponent)
    if comp.get_editor_property('static_mesh') != mesh:
        assert comp.set_static_mesh(mesh)
    comp.set_collision_profile_name('BlockAll')

    candidates = ((4250,1125,-327,0),(4250,1150,-313,0),(4210,1125,-333,0),
                  (4250,1150,-310,180),(4260,1190,-338,180),(4260,1180,-329,90))
    surveyed = []
    winner = None
    for x,y,z,yaw in candidates:
        asset.set_actor_location(V(x,y,z),False,False)
        asset.set_actor_rotation(unreal.Rotator(yaw=yaw),False)
        grid = cells()
        travelled,reachable = route(grid)
        count = sum(grid[p][2] == LABEL for p in travelled)
        surveyed.append(dict(origin=[x,y,z],yaw=yaw,walkable_cells=len(grid),path_cells=len(travelled),new_surface_cells=count,
                             start=grid.get(START),goal=grid.get(GOAL),
                             reached_west_cm=min((point[0] for point in reachable),default=None)))
        if count >= 12:
            winner = x,y,z,yaw,grid,travelled
            break
    (AI/'mansion_service_placement_trials.json').write_text(json.dumps(surveyed,indent=2)+'\n',encoding='utf-8')
    assert winner, f'No surveyed placement could carry the service route: {surveyed}'
    x,y,z,yaw,grid,travelled = winner
    waypoints = simplify(grid,travelled)
    length = sum(distance(a,b) for a,b in zip(travelled,travelled[1:]))
    start_actor = next(a for a in SCENE.get_all_level_actors() if a.get_actor_label()=='Mansion player start')
    start_actor.set_actor_rotation(unreal.Rotator(yaw=192),False)
    receipt['start_yaw'] = 192
    receipt['service_ground'] = [dict(label=LABEL,path=row['path'],position_cm=[x,y,z],yaw=yaw,
                                     source=item['url'],scale=[1,1,1]),ground_fill]
    flank = []
    for x in range(3675,4626,125):
        for y in range(425,1801,125):
            hit = probe(x,y)
            if hit:
                flank.append([x,y,hit[0],hit[2]])
    assert len(flank)>=74, f'The ground edge remains exposed. {len(flank)} checks hit.'
    receipt['service_route'] = dict(
        waypoints_cm=[[x,y,grid[x,y][0]] for x,y in waypoints],
        corridor_cm=[[x,y,grid[x,y][0],grid[x,y][2]] for x,y in travelled],
        length_cm=round(length,2),grade_change_cm=round(grid[GOAL][0]-grid[START][0],2),
        next_threshold_cm=[3600,1150,0],clear_width_cm=100,lower_edge_probes_cm=flank,
        scope='Outdoor ground only. The next landing and the actual service door are pending.')
    assert LIB.save_loaded_asset(mesh)
    assert LEVELS.save_current_level()
    temp=receipt_path.with_suffix('.tmp')
    temp.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    temp.replace(receipt_path)
    unreal.log(f'[MansionServicePath] Saved {length:.1f} cm path, {len(waypoints)} turn points')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
