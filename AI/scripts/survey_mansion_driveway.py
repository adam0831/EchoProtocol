"""Measure the front approach and both guard-post pads in Windows Unreal."""
import json
import math
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
V = unreal.Vector
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def grid(zone, step):
    x_min,y_min,x_max,y_max = zone
    for x in range(x_min,x_max+1,step):
        for y in range(y_min,y_max+1,step):
            yield x,y


def main():
    assert WORLD.get_name() == 'L_EchoProtocol_Mansion'
    plan = json.loads((ROOT/'docs/floorplans/mansion_design.json').read_text(encoding='utf-8'))
    zones = {area[0]:area[1:5] for area in plan['site']}
    x,y,width,length = (round(n*100) for n in zones['Main gate / guard'])
    dx,dy,dw,dl = (round(n*100) for n in zones['Entry drive'])
    assert dw==600 and x<dx<dx+dw<x+width and y+length==dy
    gate = [x,y,x+width,dy]
    _,door = plan['entries']['front'][-2:]
    front_door = [round(n*100) for n in door]
    bounds = {
        'street_apron':[dx,y-500,dx+dw,y],
        'gate_lane':[dx,y,dx+dw,dy],
        'driveway':[dx,dy,dx+dw,dy+dl],
        'forecourt_lane':[dx,dy+dl,dx+dw,front_door[1]],
        'west_hut_pad':[x,y,dx,dy],
        'east_hut_pad':[dx+dw,y,x+width,dy],
    }
    native_plants = ('Service path shrub','Rock bank planting','Drainage shade tree','East slope pine')
    ignored = [actor for actor in ACTORS.get_all_level_actors() if actor.get_actor_label().startswith(native_plants)]

    def trace(x,y):
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            WORLD,V(x,y,850),V(x,y,-1350),'Pawn',True,ignored,unreal.DrawDebugTrace.NONE,True)
        if hit:
            point = hit.to_tuple()
            return [x,y,round(point[5].z,2),round(point[7].z,4),point[9].get_actor_label()]
        return [x,y,None,None,None]

    cache = {}
    reports = {}
    for key,rect in bounds.items():
        samples = []
        for point in grid(rect,50):
            if point not in cache:
                cache[point] = trace(*point)
            samples.append(cache[point])
        reports[key] = dict(bounds_cm=rect,samples=samples,
                            ground_hits=sum(row[2] is not None for row in samples))
    far = [trace(*point) for point in grid([0,-4000,7000,2700],100)]
    near = [row for row in far if row[2] is not None]
    assert near, 'The search grid should include parts of the current east approach'
    driveway = reports['driveway']['bounds_cm']

    def distance_to_drive(row):
        xx,yy = row[:2]
        x_offset = max(driveway[0]-xx,xx-driveway[2],0)
        y_offset = max(driveway[1]-yy,yy-driveway[3],0)
        return math.hypot(x_offset,y_offset)

    nearest = min(near,key=distance_to_drive)
    result = dict(front_door_cm=front_door,front_threshold_z_cm=0,lane_width_cm=dw,
                  gate_footprint_cm=gate,pad_width_cm=min(dx-x,x+width-dx-dw),
                  probe_interval_cm=50,regions=reports,area_interval_cm=100,
                  area_probes=far,nearest_terrain=nearest,
                  nearest_terrain_distance_cm=round(distance_to_drive(nearest),2))
    (AI/'mansion_driveway_survey.json').write_text(json.dumps(result,separators=(',',':'))+'\n',encoding='utf-8')
    unreal.log(f'[MansionDriveway] Measured {len(cache)} frontage locations '
               f'and {len(far)} around the planned drive')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
