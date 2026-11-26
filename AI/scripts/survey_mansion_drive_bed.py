"""Measure native scans under the driveway, gate pads and street apron."""

import json
import math
import runpy
from pathlib import Path

import unreal


AI = Path(unreal.Paths.project_dir())/'AI'
g = runpy.run_path(str(AI/'scripts/survey_mansion_outlet_supports.py'))
read,ground,SCENE,V = (g[key] for key in ('read','ground','SCENE','V'))


def main():
    candidates = read('mansion_ground_candidates.json')
    manifest = read('asset_manifest.json')['assets']
    for row in manifest:
        if row['size_cm'] and row['id'] in ('coast_line_01_2k','coast_rocks_02_2k'):
            candidates[row['id']] = row
    specs = [value for key,value in candidates.items()
             if 'coast_line' in key or 'coast_rocks' in key]
    references = read('mansion_driveway_survey.json')
    footprint = sorted({tuple(row[:2]) for name in ('street_apron','gate_lane','driveway','east_hut_pad','west_hut_pad')
                        for row in references['regions'][name]['samples']})
    sparse = [(x,y) for x in (500,700,1000,1300,1500) for y in range(-3700,-699,300)
              if x in (700,1000,1300) or -3200<=y<=-2700]
    service = read('mansion_fresh_level.json')
    protection = [(x,y,z) for x,y,z,_ in service['service_route']['corridor_cm'][::3]]
    protection += [row['root_contact_cm'] for row in service['service_plants']]
    protection += [(x,y,-382) for x in range(0,3601,450) for y in (0,150,400,800,1200)]
    existing = SCENE.get_all_level_actors()
    plants = [a for a in existing if a.get_actor_label().startswith(g['IGNORE_PREFIXES'])]
    ties = [(x,y,ground(x,y,plants)[0]) for x in range(600,1651,150) for y in range(-700,-299,75)]
    fits = []
    strongest = []
    attempts=0
    prefilter=0
    collision={}
    for row in specs:
        mesh = unreal.EditorAssetLibrary.load_asset(row['path'])
        assert isinstance(mesh,unreal.StaticMesh)
        trial = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,V(10000,14000,-740))
        trial.set_actor_label('Driveway foundation measurement')
        component = trial.get_component_by_class(unreal.StaticMeshComponent)
        assert component.set_static_mesh(mesh)
        component.set_collision_profile_name('BlockAll')
        collision[row['source']]=sum(ground(10000+dx,14000+dy,existing,top=800,bottom=-1800)[0] is not None
                                     for dx in range(-1600,1601,400) for dy in range(-1600,1601,400))
        try:
            for yaw in (0,90,180,270):
                for tilt in (-5,0,5):
                    angles = dict(pitch=tilt) if yaw%180 else dict(roll=tilt)
                    rotation = unreal.Rotator(**angles,yaw=yaw)
                    trial.set_actor_rotation(rotation,False)
                    for cx in range(650,2151,300):
                        for cy in range(-2800,-1149,250):
                            attempts+=1
                            trial.set_actor_location(V(cx,cy,-775),False,False)
                            approach = [ground(x,y,existing)[0] for x,y in sparse]
                            coverage = sum(z is not None for z in approach)
                            if coverage != len(approach):
                                continue
                            prefilter+=1
                            # The lower drive ends beside today's forecourt bank.
                            aim = [(-680+(y+700)*.044) for _,y in sparse]
                            offset = sum(target-z for target,z in zip(aim,approach))/len(aim)
                            roughness = math.sqrt(sum((z+offset-target)**2
                                                     for target,z in zip(aim,approach))/len(aim))
                            record = dict(path=row['path'],source=row['source'],angles=dict(angles,yaw=yaw),
                                          location_cm=[cx,cy,round(-775+offset,2)],
                                          profile_rmse_cm=round(roughness,2),sparse_hits=coverage)
                            strongest.append(record)
                            if roughness>75:
                                continue
                            trial.set_actor_location(V(*record['location_cm']),False,False)
                            if any((value:=ground(x,y,existing)[0]) is not None and value>z-.2
                                   for x,y,z in protection):
                                continue
                            support = []
                            score = 0
                            closed=0
                            for x,y in footprint:
                                z,_,normal = ground(x,y,existing)
                                if z is not None:
                                    closed+=1
                                    score+=normal>=.93
                                    support.append([x,y,z,normal])
                            contacted = [(x,y,z,z2) for x,y,z in ties if z is not None and
                                         (z2:=ground(x,y,existing)[0]) is not None and abs(z-z2)<=42]
                            if closed<len(footprint) or len(contacted)<8 or score<closed*.78:
                                continue
                            record.update(support=support,ties=contacted,
                                          score=round(score/closed*100+len(contacted)-roughness*.8,2))
                            fits.append(record)
        finally:
            assert SCENE.destroy_actor(trial)
    report = dict(attempts=attempts,sparse_coverage_attempts=prefilter,footprint_probes=len(footprint),
                  candidate_count=len(specs),accepted=len(fits),collision=collision,
                  best=sorted(fits,key=lambda row:-row['score'])[:6],
                  closest=sorted(strongest,key=lambda row:row['profile_rmse_cm'])[:10])
    (AI/'mansion_drive_bed_trials.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[DriveBed] {attempts} native-scale orientations. {len(fits)} continuous ground fits for the lower drive.')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
