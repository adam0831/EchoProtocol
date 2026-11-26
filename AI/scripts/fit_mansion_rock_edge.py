"""Fit an unchanged terrain scan at the cut beside the service path."""
import json
import math
import runpy
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
AI = ROOT / 'AI'
PROVIDERS = ROOT / 'SourceArt/PolyHaven/MansionDrainside'
MAP = 'L_EchoProtocol_Mansion'
LABEL = 'Service path lower rock shoulder'
V = unreal.Vector
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR_ASSETS = unreal.EditorAssetLibrary


def trace(start, end, ignore=()):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        WORLD, start, end, 'Pawn', True, list(ignore), unreal.DrawDebugTrace.NONE, True)
    if hit:
        data = hit.to_tuple()
        return data[9].get_actor_label(), data[5]
    return None, None


def surface(x, y, ignore=()):
    return trace(V(x, y, 900), V(x, y, -900), ignore)


def ground_on_strip(receipt):
    for x, y, z, label in receipt['service_route']['corridor_cm']:
        yield x, y, z-.11, z+.11, label
        for dx, dy in ((-50,0),(50,0),(0,-50),(0,50)):
            yield x+dx, y+dy, z-38, z+38, None
    for row in receipt['service_plants']:
        x, y, z = row['root_contact_cm']
        yield x, y, z-.11, z+.11, row['support']


def valid_strip(restrictions, candidate_only):
    for x, y, upper in restrictions:
        _, hit = surface(x, y, candidate_only)
        if hit is not None and hit.z > upper:
            return False
    return True


def targets(survey):
    return [(x, y, z) for px, py, row in survey['camera']
            if 390 <= px <= 630 and 520 <= py <= 555 and row and row[0]=='East service approach lower slope'
            for x,y,z in [row[1]]]


def assess(samples, candidate_only):
    visible = []
    for x, y, base in samples:
        _, hit = surface(x, y, candidate_only)
        if hit is not None and 8 < hit.z-base <= 65:
            visible.append([x,y,base,round(hit.z,2)])
    return visible


def footing(candidate_only, plants):
    joined = []
    for x in range(4300, 5001, 50):
        for y in range(1320, 1931, 50):
            _, scan = surface(x,y,candidate_only)
            if scan is None:
                continue
            label, base = surface(x,y,plants)
            if base is not None and 1 <= base.z-scan.z <= 70:
                joined.append([x,y,round(base.z,2),round(scan.z,2),label])
    return joined


def rim_clearance(rim, origin, yaw, highest):
    east, north, elevation = origin
    angle = math.radians(yaw)
    cosine, sine = round(math.cos(angle)), round(math.sin(angle))
    clearance = []
    for dx,dy,dz in rim:
        x,y = east+dx*cosine-dy*sine,north+dx*sine+dy*cosine
        base = highest(x,y)
        z = round(elevation+dz,2)
        clearance.append([x,y,z,base,None if base is None else round(base-z,2)])
    return clearance


def main():
    assert WORLD.get_name() == MAP
    receipt_path = AI/'mansion_fresh_level.json'
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    source = {row['key']:row for row in json.loads((PROVIDERS/'sources.json').read_text(encoding='utf-8'))}
    boundaries = json.loads((AI/'mansion_rock_rims.json').read_text(encoding='utf-8'))
    gather = runpy.run_path(str(AI/'scripts/upgrade_mansion_drainside.py'))
    actors = ACTORS.get_all_level_actors()
    assert all(a.get_actor_label() != LABEL for a in actors), 'Restore the pre-fit map before retrying'
    plants = [actor for actor in actors if actor.get_actor_label().startswith('Service path shrub')]
    survey = json.loads((AI/'mansion_rock_edge_survey.json').read_text(encoding='utf-8'))
    samples = targets(survey)
    assert len(samples) >= 18
    original_restrictions = {}
    for x,y,_,high,label in ground_on_strip(receipt):
        original_restrictions[x,y] = min(
            original_restrictions.get((x,y),float('inf')),
            high-.12, surface(x,y,plants)[1].z-.12 if label else float('inf'))
    restrictions = [(x,y,upper) for (x,y),upper in original_restrictions.items()
                    if 3700 < x < 5500 and 750 < y < 2100]
    # Keep any new fill clear of the future basement and out of the held walking strip.
    protected_basement = [(x,y,-380) for x in range(2950,3601,100)
                         for y in range(950,2151,100)]
    restrictions.extend(protected_basement)
    trials = []
    shortlist = []
    for key in ('coast_land_rocks_02','coast_land_rocks_03'):
        item = source[key]
        meshes = [asset for asset in gather['import_assets'](item) if isinstance(asset,unreal.StaticMesh)]
        mesh, = meshes
        gather['place_model'](item, mesh, LABEL, [8000,8000,-600], 0)
        candidate = gather['actor_with_label'](LABEL)
        min_mesh,max_mesh = mesh.get_bounding_box().min,mesh.get_bounding_box().max
        assert min_mesh.x <= min(point[0] for point in boundaries[key])+.15
        assert max_mesh.y >= max(point[1] for point in boundaries[key])-.15
        ignored = [*plants,candidate]
        cache = {}

        def highest(x,y):
            key = (x,y)
            if key not in cache:
                _, spot = surface(x,y,ignored)
                cache[key] = None if spot is None else round(spot.z,2)
            return cache[key]

        for yaw in (0, 90, 180, 270):
            candidate.set_actor_rotation(unreal.Rotator(yaw=yaw),False)
            for x in (4410,4530,4650,4770,4890,5010):
                for y in (1520,1630,1740,1850,1960):
                    for z in range(-435,-334,10):
                        candidate.set_actor_location(V(x,y,z),False,False)
                        visible = assess(samples, actors)
                        if len(visible) < 9 or not valid_strip(restrictions, actors):
                            continue
                        rim = rim_clearance(boundaries[key],(x,y,z),yaw,highest)
                        exposed = [row for row in rim if row[-1] is None or row[-1] < 4]
                        if exposed:
                            continue
                        # Evaluate contact with existing ground without tracing into the fitting actor.
                        joined = footing(actors, ignored)
                        if len(joined) < 14:
                            continue
                        supported = [row for row in joined if row[-1]=='East service approach lower slope']
                        mean_lift = sum(row[3]-row[2] for row in visible)/len(visible)
                        score = len(visible)*3 + min(30,len(supported)) + mean_lift*.2
                        summary = dict(asset=key,origin=[x,y,z],yaw=yaw,visible=len(visible),
                                       ground_contacts=len(joined),mean_lift=round(mean_lift,2),score=round(score,2))
                        trials.append(summary)
                        shortlist.append((score,item,mesh,(x,y,z),yaw,visible,joined,rim))
        assert ACTORS.destroy_actor(candidate)
    (AI/'mansion_rock_edge_trials.json').write_text(
        json.dumps(sorted(trials,key=lambda row: -row['score']),indent=2)+'\n',encoding='utf-8')
    assert shortlist, 'No native scan spans the edge while staying clear of the checked walking strip'
    _,item,mesh,origin,yaw,visible,joined,rim = max(shortlist,key=lambda row: row[0])
    placed = gather['place_model'](item,mesh,LABEL,list(origin),yaw)
    candidate = gather['actor_with_label'](LABEL)
    candidate.set_folder_path('Mansion/East service path')
    for x,y,baseline,high,label in ground_on_strip(receipt):
        actual, spot = surface(x,y,plants)
        assert spot is not None and baseline <= spot.z <= high, (x,y,actual,spot)
        assert label is None or label == actual, (x,y,label,actual)
    revised_edge = []
    for x,y,old_z,old_label in receipt['service_route']['lower_edge_probes_cm']:
        actual, spot = surface(x,y,plants)
        assert actual and spot is not None, (x,y)
        if actual != LABEL:
            assert actual == old_label and abs(old_z-spot.z) < .1
        revised_edge.append([x,y,round(spot.z,2),actual])
    receipt['service_route']['lower_edge_probes_cm'] = revised_edge
    receipt['service_ground'].append(placed)
    receipt['service_edge_blend'] = {
        'label':LABEL, 'lift_samples_cm':visible, 'overlap_samples_cm':joined,
        'basement_clearance_samples_cm':protected_basement,
        'rim_samples_cm':rim}
    assert LEVELS.save_current_level()
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    temp = receipt_path.with_suffix('.tmp')
    temp.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    temp.replace(receipt_path)
    unreal.log(f'[MansionRockEdge] Saved {item["key"]} at {origin}, yaw {yaw}; '
               f'{len(visible)} seam points, {len(joined)} overlap measurements, {len(rim)} buried rim samples.')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
