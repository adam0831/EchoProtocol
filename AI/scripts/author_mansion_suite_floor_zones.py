"""Keep the shared upstairs decks solid while assigning room finishes to their walkable faces."""

import json
from pathlib import Path
import sys

import bmesh
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from mansion_anteroom_plan import SUITE_FLOOR_ROOMS,describe_room,suite_floor_decks,suite_floor_extents


plan_path,source,output,room=sys.argv[sys.argv.index('--')+1:]
plan=json.loads(Path(plan_path).read_text(encoding='utf-8'))
source,output=Path(source),Path(output)
output.mkdir(parents=True,exist_ok=True)
wing=SUITE_FLOOR_ROOMS[room]
receipt=output/f'suite_{wing}_floor_zones.json'
previous=json.loads(receipt.read_text(encoding='utf-8')) if receipt.is_file() else {}
rooms=tuple(dict.fromkeys((*previous.get('rooms',()),room)))
assert all(SUITE_FLOOR_ROOMS[key]==wing for key in rooms)
regions={key:suite_floor_extents(describe_room(plan,key)) for key in rooms}
meters={key:0. for key in rooms}
decks={}

for deck in suite_floor_decks(plan,wing):
    top=max(piece[5] for piece in deck['pieces'])
    surfaces=[piece for piece in deck['pieces'] if piece[5]==top]
    ox,oy,oz=deck['origin']
    zones={}
    for key,(a,b,c,d) in regions.items():
        fits=[]
        for x0,y0,_,x1,y1,_ in surfaces:
            west,south,east,north=max(a,x0),max(b,y0),min(c,x1),min(d,y1)
            if west<east and south<north:fits.append((west,south,east,north))
        if fits:zones[key]=fits
    if not zones:continue

    name=deck['name']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source/f'{name}.fbx'))
    actor,=[item for item in bpy.context.scene.objects if item.type=='MESH']
    bpy.context.view_layer.objects.active=actor
    actor.select_set(True)
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    mesh=actor.data
    assert tuple(item.name for item in mesh.materials)==deck['slots']
    geometry=bmesh.new()
    geometry.from_mesh(mesh)
    bmesh.ops.remove_doubles(geometry,verts=list(geometry.verts),dist=.000001)
    assert all(edge.is_manifold for edge in geometry.edges)
    volume=geometry.calc_volume()
    for axis in (0,1):
        stations={extent[index] for region in zones.values() for extent in region for index in (axis,axis+2)}
        for station in sorted(stations):
            point=[0.,0.,0.]
            normal=[0.,0.,0.]
            point[axis]=(station-ox)/100 if axis==0 else (oy-station)/100
            normal[axis]=1.
            bmesh.ops.bisect_plane(geometry,geom=[*geometry.verts,*geometry.edges,*geometry.faces],
                                  dist=.000001,plane_co=point,plane_no=normal)
    geometry.normal_update()
    areas={}
    for key,patches in zones.items():
        slot=len(mesh.materials)
        mesh.materials.append(bpy.data.materials.new('PlanFloor_'+key))
        area=0.
        for face in geometry.faces:
            center=face.calc_center_median()
            x,y=ox+100*center.x,oy-100*center.y
            if (face.normal.z>.99 and abs(center.z-(top-oz)/100)<.001
                    and any(west<x<east and south<y<north for west,south,east,north in patches)):
                face.material_index=slot
                area+=face.calc_area()
        expected=sum((east-west)*(north-south) for west,south,east,north in patches)/10000
        assert abs(area-expected)<.004,(name,key,area,expected)
        areas[key]=round(area,5)
        meters[key]+=area
    assert all(edge.is_manifold for edge in geometry.edges)
    assert abs(geometry.calc_volume()-volume)<.00005,(name,volume,geometry.calc_volume())
    geometry.to_mesh(mesh)
    geometry.free()
    bpy.ops.export_scene.fbx(filepath=str(output/f'{name}.fbx'),use_selection=True,
                             axis_forward='-Y',axis_up='Z',object_types={'MESH'},bake_anim=False)
    decks[name]={'folder':deck['folder'],'areas_m2':areas}

for key,(west,south,east,north) in regions.items():
    assert abs(meters[key]-(east-west)*(north-south)/10000)<.01,(key,meters[key])
receipt.write_text(json.dumps({'rooms':rooms,'decks':decks,'areas_m2':meters},indent=2)+'\n',encoding='utf-8')
