"""Fit native vertical stone beneath the outlet's existing overhanging bank."""

import json
import runpy
from pathlib import Path

import unreal


AI = Path(unreal.Paths.project_dir())/'AI'
g = runpy.run_path(str(AI/'scripts/survey_mansion_outlet_supports.py'))
SCENE = g['SCENE']
WORLD = g['WORLD']
V = g['V']
read = g['read']
ground = g['ground']
fit_trial = g['fit_trial']


def place(spec,label):
    actor = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,V(*spec['origin_cm']),unreal.Rotator(yaw=spec['yaw']))
    actor.set_actor_label(label)
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(unreal.EditorAssetLibrary.load_asset(spec['path']))
    component.set_collision_profile_name('BlockAll')
    return actor


def hit_bank_edge(y,z,ignore,lo=4750,hi=5390):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        WORLD,V(lo,y,z),V(hi,y,z),'Pawn',True,ignore,unreal.DrawDebugTrace.NONE,True)
    if hit:
        return hit.to_tuple()[5].x
    return None


def main():
    layers = read('mansion_outlet_subgrade_trials.json')
    terrain = read('mansion_fresh_level.json')
    master = read('mansion_ground_candidates.json')
    existing = SCENE.get_all_level_actors()
    plants = [actor for actor in existing if actor.get_actor_label().startswith(g['IGNORE_PREFIXES'])]
    cap = place(layers['bed'],'Trial stone footing')
    fill = place(layers['best'][0],'Trial continuous low ground')
    banks = []
    for y in range(2130,2561,35):
        for x in range(4900,5401,15):
            z,name,_ = ground(x,y,plants+[cap,fill])
            if name==terrain['ground']['label']:
                banks.append((x,y,z))
                break
    goals = [(x,y,z-dz) for x,y,z in banks if 2240<=y<=2490 for dz in (12,32,52,72)]
    assert len(goals)>=28
    limits = [(x,y,z) for x,y,z,_ in terrain['service_route']['corridor_cm']]
    limits += [row['root_contact_cm'] for row in terrain['service_plants']]
    limits += [(x+dx,y,z+10) for x,y,z in banks for dx in (45,90)]
    outlet_end = [(x,2360,z) for x in range(4780,4992,15) for z in (-380,-365,-352)]
    upper_expected = [ground(x,y,plants+[cap,fill])[0] for x,y,_ in banks]
    candidates = []
    funnel = dict(transforms=0,any_hit=0,face_probe=0,water_route=0,protected_grade=0,bank_coverage=0,finish=0)
    closest = []
    for key in ('rock_face_01','rock_face_02','coastal_cliff_02'):
        spec = master[key]
        mesh = unreal.EditorAssetLibrary.load_asset(spec['path'])
        # Warm the mesh's collision before moving any trial actors.
        editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        preflight = place(dict(spec,origin_cm=[13000,14000,-600],yaw=0),'Bank collision preflight')
        section_count = mesh.get_num_sections(0)
        for section in range(section_count):
            assert editor.is_section_collision_enabled(mesh,0,section)
        assert SCENE.destroy_actor(preflight)
        face = place(dict(spec,origin_cm=[10000,10000,-550],yaw=0),'Trial bank face')
        ignored = [*existing,cap,fill]
        try:
            local_low,local_high = spec['bounds_cm']
            middle = V(*[(lo+hi)*.5 for lo,hi in zip(local_low,local_high)])
            for yaw in (0,90,180,270):
                rotated = unreal.MathLibrary.rotate_angle_axis(middle,yaw,V(0,0,1))
                for cx in range(4960,5791,55):
                    for cy in range(2080,2691,100):
                        for cz in range(-650,-311,35):
                            origin = [cx-rotated.x,cy-rotated.y,cz-rotated.z]
                            fit_trial(face,origin,yaw)
                            funnel['transforms']+=1
                            center_hits = [(edge,y,z,hit_bank_edge(y,z,ignored)) for edge,y,z in goals[2::5]]
                            actual_hits = [abs(hit-edge) for edge,y,z,hit in center_hits if hit is not None]
                            if actual_hits:
                                funnel['any_hit']+=1
                                closest.append((len(actual_hits),min(actual_hits),key,origin,yaw,center_hits))
                            if sum(hit is not None and -80<=hit-edge<=55
                                   for edge,y,z,hit in center_hits)<2:
                                continue
                            funnel['face_probe']+=1
                            if any(hit_bank_edge(y,z,ignored,lo=x-7,hi=x+7) is not None
                                   for x,y,z in outlet_end):
                                continue
                            funnel['water_route']+=1
                            if any((top:=ground(x,y,ignored)[0]) is not None and top>z-.2 for x,y,z in limits):
                                continue
                            funnel['protected_grade']+=1
                            hits = []
                            for edge,y,z in goals:
                                x=hit_bank_edge(y,z,ignored)
                                if x is not None and -80<=x-edge<=55:
                                    hits.append([edge,y,z,round(x,2)])
                            if len(hits)<len(goals)*.65:
                                continue
                            funnel['bank_coverage']+=1
                            rims = [(x,y,ground(x,y,ignored)[0],top) for (x,y,_),top in zip(banks,upper_expected)]
                            lifted = [new-top for _,_,new,top in rims if new is not None and top is not None]
                            if lifted and max(lifted)>35:
                                continue
                            funnel['finish']+=1
                            error=sum(abs(actual-edge) for edge,_,_,actual in hits)/len(hits)
                            candidates.append(dict(spec,origin_cm=origin,yaw=yaw,hits=hits,
                                                   error=round(error,2),score=round(8*len(hits)-error,2)))
        finally:
            assert SCENE.destroy_actor(face)
    assert SCENE.destroy_actor(cap) and SCENE.destroy_actor(fill)
    result = dict(goals=goals,faces=sorted(candidates,key=lambda row:-row['score'])[:8],passing=len(candidates),
                  funnel=funnel,closest=sorted(closest,key=lambda row:(-row[0],row[1]))[:6])
    (AI/'mansion_outlet_bank_trials.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[OutletBank] Checked {len(goals)} exposed-bank rays and found {len(candidates)} facing arrangements.')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
