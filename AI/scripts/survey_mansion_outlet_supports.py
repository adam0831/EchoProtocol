"""Find native-scale rock scans that could connect the banks below the pipe."""

import json
import math
from pathlib import Path

import unreal


AI = Path(unreal.Paths.project_dir()) / 'AI'
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
V = unreal.Vector
IGNORE_PREFIXES = ('Service path shrub', 'Rock bank planting', 'Drainage shade tree', 'East slope pine')
TRIAL_LABEL = 'Outlet stone bed fitting trial'


def read(name):
    return json.loads((AI/name).read_text(encoding='utf-8'))


def ground(x, y, ignore, top=150, bottom=-950, world=None):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world or WORLD, V(x,y,top), V(x,y,bottom), 'Pawn', True,
        ignore, unreal.DrawDebugTrace.NONE, True)
    if hit:
        row = hit.to_tuple()
        return round(row[5].z,3), row[9].get_actor_label(), round(row[7].z,4)
    return None, None, None


def pipe_contacts(plan, pipe):
    crossing = plan['pipe_crossing']
    start_x, y = crossing['start']
    end_x = crossing['end'][0]
    grade = (crossing['bed_start']-crossing['bed_end'])/(start_x-end_x)
    allowance = pipe['bearing_allowance_per_bank_cm']
    first = pipe['parts']['Triple']['length_cm']
    second = pipe['parts']['Double']['length_cm']
    axis_horizontal = 1 / math.hypot(1,grade)
    joints = [start_x+allowance-distance*axis_horizontal for distance in (first,first+second)]
    def exterior_bottom(x):
        return crossing['bed_start'] + (x-start_x)*grade - 1.0343
    return y, joints, exterior_bottom


def fit_trial(actor, at, yaw):
    actor.set_actor_location(V(*at),False,False)
    actor.set_actor_rotation(unreal.Rotator(yaw=yaw),False)


def main():
    assert WORLD.get_name()=='L_EchoProtocol_Mansion'
    plan, pipe = read('mansion_ditch_outlet.json'),read('mansion_outlet_pipe_fit.json')
    y, joints, underside = pipe_contacts(plan,pipe)
    points = [(round(x+dx,2),y+dy) for x in joints for dx in (-12,0,12) for dy in (-8,0,8)]
    scene = SCENE.get_all_level_actors()
    plants = [actor for actor in scene if actor.get_actor_label().startswith(IGNORE_PREFIXES)]
    profiles = []
    for x in range(4750,5201,10):
        top = ground(x,y,plants)
        bottom = ground(x,y,plants,top=underside(x)+.1,bottom=-800)
        profiles.append(dict(x=x,y=y,pipe_bottom_cm=round(underside(x),2),
                             terrain_top=top,terrain_below=bottom))
    placed = read('mansion_fresh_level.json')
    keep_clear = [row[:3] for row in placed['service_route']['corridor_cm']
                  if 4000<=row[0]<=5600 and 1000<=row[1]<=1850]
    keep_clear.extend([row['root_contact_cm'] for row in placed['service_plants']])
    clear_orig = [(x0,y0,ground(x0,y0,plants)[0]) for x0,y0,_ in keep_clear]
    joins = [(x0,y0,ground(x0,y0,plants)[0]) for x0 in list(range(4520,4841,40))+list(range(5090,5371,40))
             for y0 in range(y-250,y+251,50)]
    manifest = read('asset_manifest.json')['assets']
    candidates = [row for row in manifest if row['size_cm'] and row['id'] in
                  ('coast_land_rocks_02_2k','coast_land_rocks_03_2k','coast_land_rocks_04_2k')]
    assert len(candidates)==3
    fits = []
    closest = []
    for row in candidates:
        mesh = unreal.EditorAssetLibrary.load_asset(row['path'])
        assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12
        trial = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,V(9500,8000,-700))
        trial.set_actor_label(TRIAL_LABEL)
        component = trial.get_component_by_class(unreal.StaticMeshComponent)
        assert component.set_static_mesh(mesh)
        component.set_collision_profile_name('BlockAll')
        try:
            for yaw in (0,90,180,270):
                for cx in range(4770,5141,60):
                    for cy in range(2210,2521,60):
                        fit_trial(trial,(cx,cy,-430),yaw)
                        exposed = [ground(x0,y0,scene)[0] for x0,y0 in points]
                        if any(z is None for z in exposed):
                            continue
                        needed = [underside(x0)-z for (x0,_),z in zip(points,exposed)]
                        low = max(needed)-28
                        high = min(needed)-1
                        spread = max(needed)-min(needed)
                        closest.append(dict(asset=row['id'],xy=[cx,cy],yaw=yaw,top_range_cm=round(spread,2)))
                        if high<low or not -220 <= high <= 160:
                            continue
                        cz = round(-430+high-.3,2)
                        fit_trial(trial,(cx,cy,cz),yaw)
                        if any((new:=ground(x0,y0,scene)[0]) is not None and (base is None or new>base-.2)
                               for x0,y0,base in clear_orig):
                            continue
                        contact = []
                        for x0,y0,base in joins:
                            if base is None:
                                continue
                            new = ground(x0,y0,scene)[0]
                            if new is not None and 0 <= base-new <= 90:
                                contact.append([x0,y0,base,new])
                        west = sum(x0<4800 for x0,_,_,_ in contact)
                        east = sum(x0>5080 for x0,_,_,_ in contact)
                        if min(west,east)<4:
                            continue
                        support = []
                        for x0,y0 in points:
                            z,_,normal = ground(x0,y0,scene)
                            clearance = round(underside(x0)-z,3)
                            support.append([x0,y0,z,clearance,normal])
                        score = round(min(west,30)+min(east,30) - spread*.5,2)
                        fits.append(dict(score=score,path=row['path'],source=row['source'],origin_cm=[cx,cy,cz],
                                         yaw=yaw,contact=contact,support=support,west=west,east=east))
        finally:
            assert SCENE.destroy_actor(trial)
    best = sorted(fits,key=lambda entry:-entry['score'])[:20]
    receipt = dict(pipe_xy_y=y,joint_x_cm=joints,profile=profiles,candidate_count=len(closest),
                   possible_fits=len(fits),fits=best,
                   best_unconstrained=sorted(closest,key=lambda entry:entry['top_range_cm'])[:10])
    (AI/'mansion_outlet_support_trials.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[OutletSupports] Measured {len(closest)} candidate positions and found {len(fits)} tied-in trials.')


if __name__=='__main__' or __name__=='__console__':
    try:
        main()
    finally:
        unreal.SystemLibrary.quit_editor()
