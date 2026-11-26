"""Fit solid terrain below the outlet banks while preserving the service route."""

import json
import runpy
from pathlib import Path

import unreal


AI = Path(unreal.Paths.project_dir())/'AI'
geometry = runpy.run_path(str(AI/'scripts/survey_mansion_outlet_supports.py'))
read, ground, fit_trial = (geometry[key] for key in ('read','ground','fit_trial'))
SCENE = geometry['SCENE']
V = unreal.Vector


def trial_actor(path,label,location,yaw=0):
    mesh = unreal.EditorAssetLibrary.load_asset(path)
    assert isinstance(mesh,unreal.StaticMesh)
    actor = SCENE.spawn_actor_from_class(
        unreal.StaticMeshActor,V(*location),unreal.Rotator(yaw=yaw))
    actor.set_actor_label(label)
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(mesh)
    component.set_collision_profile_name('BlockAll')
    return actor


def main():
    receipt = read('mansion_fresh_level.json')
    spec = read('mansion_outlet_support_trials.json')
    existing = SCENE.get_all_level_actors()
    plants = [actor for actor in existing if actor.get_actor_label().startswith(geometry['IGNORE_PREFIXES'])]
    cap = spec['fits'][0]
    bed = trial_actor(cap['path'],'Outlet footing trial',cap['origin_cm'],cap['yaw'])
    limits = [(rx,ry,rz) for rx,ry,rz,_ in receipt['service_route']['corridor_cm']]
    limits += [(x,y,z) for x in range(2600,3601,200) for y in range(1000,2401,200) for z in [-420]]
    limits += [(x,y,z) for x,y,z,_ in cap['contact']]
    for x,y,z,_,_ in cap['support']:
        limits.append((x,y,z))
    limits += [tuple(row['root_contact_cm']) for row in receipt['service_plants']]
    contact_sites = [(x,y,ground(x,y,plants)[0]) for x in range(4540,5621,60)
                     for y in range(1870,3131,60)]
    area = [(x,y,base) for x,y,base in contact_sites if base is None]
    required = [(x,y,base) for x,y,base in area if 4760<=x<=5290 and 1910<=y<=2690]
    sample = required[::4]
    assert len(sample)>=5
    candidates = {row['id']:row for row in read('asset_manifest.json')['assets']
                  if row['size_cm'] and row['id'] in ('coast_line_01_2k','coast_rocks_02_2k')}
    base_only_ignore = [*existing,bed]
    ranked = []
    for row in candidates.values():
        fill = trial_actor(row['path'],'Outlet subgrade trial',(6000,8500,-630))
        try:
            for yaw in (0,90,180,270):
                for cx in range(5075,6576,250):
                    for cy in range(2750,4751,250):
                        fit_trial(fill,(cx,cy,-600),yaw)
                        occupied = [ground(x,y,base_only_ignore)[0] for x,y,_ in sample]
                        if any(z is None for z in occupied):
                            continue
                        levels = [z for z in occupied if z is not None]
                        target = -500
                        off = target - sum(levels)/len(levels)
                        if max(levels)+off > -445 or min(levels)+off < -590:
                            continue
                        cz = round(-600+off,2)
                        fit_trial(fill,(cx,cy,cz),yaw)
                        if any((new:=ground(x,y,base_only_ignore)[0]) is not None and new>z-1
                               for x,y,z in limits):
                            continue
                        covered = [(x,y,ground(x,y,base_only_ignore)[0]) for x,y,_ in area]
                        missing = [(x,y) for x,y,z in covered if z is None]
                        if any((x,y) in missing for x,y,_ in required):
                            continue
                        depths = [z for _,_,z in covered if z is not None]
                        shared = []
                        for x,y,top in contact_sites:
                            if top is None:
                                continue
                            new = ground(x,y,base_only_ignore)[0]
                            if new is not None and -35<=top-new<=35:
                                shared.append([x,y,top,new])
                        if len(shared)<15:
                            continue
                        score = len(covered)-len(missing)+min(len(shared),120)-max(depths)+min(depths)
                        ranked.append(dict(score=round(score,1),path=row['path'],source=row['source'],
                                           origin_cm=[cx,cy,cz],yaw=yaw,shared=shared,missing=missing,
                                           covered=[r for r in covered if r[-1] is not None]))
        finally:
            assert SCENE.destroy_actor(fill)
    assert SCENE.destroy_actor(bed)
    result = dict(bed=cap,required_for_base=required,best=sorted(ranked,key=lambda row:-row['score'])[:6])
    (AI/'mansion_outlet_subgrade_trials.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[OutletSubgrade] {len(required)} open probes by the bed, {len(ranked)} original-scale fill options.')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
