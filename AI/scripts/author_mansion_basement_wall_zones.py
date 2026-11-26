"""Give basement rooms their own finish on the inside of the original retaining wall."""

import json
from pathlib import Path
import sys

import bmesh
import bpy


plan_path, source, destination, room_key = sys.argv[sys.argv.index('--') + 1:]
directory = Path(destination)
plan = json.loads(Path(plan_path).read_text(encoding='utf-8'))
receipt_file = directory / 'basement_wall_zones.json'
prior = json.loads(receipt_file.read_text(encoding='utf-8'))['areas_m2'] if receipt_file.exists() else {}
rooms = {}
for key in dict.fromkeys((*prior, room_key)):
    _, _, west, south, width, depth, _ = next(row for row in plan['rooms']['B1']['rooms'] if row[0] == key)
    rooms[key] = (west, south, west + width, south + depth)
    assert (south == 4 and south + depth <= 10) or key in ('SPA','CHANGE'), key

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=source)
wall, = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
bpy.context.view_layer.objects.active = wall
wall.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
mesh = wall.data
assert mesh.uv_layers and [material.name for material in mesh.materials] == ['Concrete']
geometry = bmesh.new()
geometry.from_mesh(mesh)
bmesh.ops.remove_doubles(geometry, verts=list(geometry.verts), dist=.00001)
assert all(edge.is_manifold for edge in geometry.edges)
original_volume = geometry.calc_volume()

for axis, sites in ((0, {site for west, _, east, _ in rooms.values() for site in (west,east)}),
                    (1, {4 - site for west, south, east, north in rooms.values()
                         if west == 0 or east == 36 or east == 17 for site in (south,north)})):
    normal = [0., 0., 0.]
    normal[axis] = 1.
    for site in sorted(sites):
        plane = [0., 0., 0.]
        plane[axis] = site
        bmesh.ops.bisect_plane(geometry, geom=[*geometry.verts,*geometry.edges,*geometry.faces],
                              dist=.000001, plane_co=plane, plane_no=normal)

areas = {}
for key, (west,south,east,north) in rooms.items():
    mesh.materials.append(bpy.data.materials.new('PlanWall_' + key))
    slot = len(mesh.materials) - 1
    area = 0.
    for face in geometry.faces:
        center = face.calc_center_median()
        south_face = south == 4 and face.normal.y < -.99 and abs(center.y) < .001 and west < center.x < east
        north_face = key in ('SPA','CHANGE') and face.normal.y > .99 and abs(4-center.y-north) < .001 and west < center.x < east
        east_face = east == 36 and face.normal.x < -.99 and abs(center.x-36) < .001 and south < 4-center.y < north
        lightwell_face = key == 'CHANGE' and face.normal.x < -.99 and abs(center.x-17) < .001 and 24 < 4-center.y < north
        west_face = west == 0 and face.normal.x > .99 and abs(center.x) < .001 and south < 4-center.y < north
        if south_face or north_face or east_face or lightwell_face or west_face:
            face.material_index = slot
            area += face.calc_area()
    expected_width = east-west + (north-south if west == 0 or east == 36 else 0)
    if key=='CHANGE':expected_width+=north-24
    assert 3.1*expected_width < area < 3.6*expected_width, (key,area)
    areas[key] = round(area,4)
assert all(edge.is_manifold for edge in geometry.edges)
assert abs(geometry.calc_volume()-original_volume) < .0001
geometry.to_mesh(mesh)
geometry.free()
bpy.ops.export_scene.fbx(filepath=str(directory / 'SM_Mansion_B1_ExteriorWall.fbx'), use_selection=True,
                         axis_forward='-Y', axis_up='Z', object_types={'MESH'}, bake_anim=False)
receipt_file.write_text(json.dumps(dict(areas_m2=areas, volume_m3=original_volume), indent=2) + '\n',
                        encoding='utf-8')
