"""Measure the remaining cut across the planned open drain and test its map clearance."""

import json
import math
import runpy
from pathlib import Path

import unreal


AI = Path(unreal.Paths.project_dir())/'AI'
g = runpy.run_path(str(AI/'scripts/survey_mansion_outlet_supports.py'))
read,ground,SCENE,V = (g[key] for key in ('read','ground','SCENE','V'))


def main():
    assert g['WORLD'].get_name()=='L_EchoProtocol_Mansion'
    level = read('mansion_fresh_level.json')
    plan = read('mansion_ditch_outlet.json')
    ignored = [a for a in SCENE.get_all_level_actors() if a.get_actor_label().startswith(g['IGNORE_PREFIXES'])]
    probes = {}
    half = plan['channel_width_cm']*.5
    path = level['service_route']['corridor_cm']
    for first,last in zip(plan['bed'],plan['bed'][1:]):
        ax,ay = first['xy']
        bx,by = last['xy']
        run = math.hypot(bx-ax,by-ay)
        left_x,left_y = (ay-by)/run,(bx-ax)/run
        pieces = math.ceil(run/25)
        for i in range(pieces+1):
            alpha = i/pieces
            z_model = first['bed_z']+(last['bed_z']-first['bed_z'])*alpha
            for offset in (-half,-half/2,0,half/2,half):
                x = round(ax+(bx-ax)*alpha+left_x*offset,2)
                y = round(ay+(by-ay)*alpha+left_y*offset,2)
                if (x,y) in probes:
                    continue
                z,name,_ = ground(x,y,ignored)
                distance = min(math.hypot(px-x,py-y) for px,py,_,_ in path)-plan['footpath_width_cm']*.5
                probes[x,y] = dict(x=x,y=y,bed_z=round(z_model,2),actual_z=z,actor=name,
                                   cut_cm=None if z is None else round(z-z_model,2),
                                   clear_from_footpath_cm=round(distance,2))
    rows = list(probes.values())
    blocked = [p for p in rows if p['cut_cm'] is not None and p['cut_cm']>2]
    missing = [p for p in rows if p['actual_z'] is None]
    assert blocked
    report = dict(total_probes=len(rows),obstructed_probes=len(blocked),unsupported_probes=len(missing),
                  peak_cut=max(blocked,key=lambda p:p['cut_cm']),mouth=rows[2],
                  min_clearance_cm=min(p['clear_from_footpath_cm'] for p in rows),samples=rows)
    (AI/'mansion_ditch_install_preflight.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[DitchPreflight] {len(blocked)} of {len(rows)} probes intersect existing stone; {len(missing)} have no bed support.')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
