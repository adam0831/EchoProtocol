"""Assign room material slots without changing the original foundation outline."""

import json
from pathlib import Path
import sys

import bmesh
import bpy


plan_path, source, folder, room_key, *options = sys.argv[sys.argv.index('--') + 1:]
folder = Path(folder)
plan = json.loads(Path(plan_path).read_text(encoding='utf-8'))
receipt_file = folder / 'basement_floor_zones.json'
previous = json.loads(receipt_file.read_text(encoding='utf-8')) if receipt_file.exists() else {}
basin = '--pool' in options or previous.get('pool_basin',False)
zones = {}
for key in dict.fromkeys((*previous.get('zones',{}), room_key)):
    _, _, x, y, width, depth, _ = next(row for row in plan['rooms']['B1']['rooms'] if row[0] == key)
    zones[key] = (x, y, x + width, y + depth)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=source)
mesh_object, = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
bpy.context.view_layer.objects.active = mesh_object
mesh_object.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if basin:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from mansion_pool_basin import POOL_CLEAR

    x0,y0,x1,y1=POOL_CLEAR
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/200,4-(y0+y1)/200,-.1))
    cutter=bpy.context.object
    cutter.dimensions=((x1-x0)/100,(y1-y0)/100,1.2)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bpy.context.view_layer.objects.active=mesh_object
    mesh_object.select_set(True)
    modifier=mesh_object.modifiers.new('Indoor pool opening','BOOLEAN')
    modifier.operation='DIFFERENCE'
    modifier.solver='EXACT'
    modifier.object=cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
mesh = mesh_object.data
assert mesh.uv_layers and [material.name for material in mesh.materials] == ['Concrete']
assert abs(max(vertex.co.z for vertex in mesh.vertices)) < .001
geometry = bmesh.new()
geometry.from_mesh(mesh)
bmesh.ops.remove_doubles(geometry, verts=list(geometry.verts), dist=.00001)
assert all(edge.is_manifold for edge in geometry.edges)
volume_before = geometry.calc_volume()

for axis, sites in (
    (0, {zone[index] for zone in zones.values() for index in (0, 2)}),
    (1, {4 - zone[index] for zone in zones.values() for index in (1, 3)}),
):
    normal = [0., 0., 0.]
    normal[axis] = 1.
    for site in sorted(sites):
        plane = [0., 0., 0.]
        plane[axis] = site
        bmesh.ops.bisect_plane(geometry, geom=[*geometry.verts, *geometry.edges, *geometry.faces],
                              dist=.000001, plane_co=plane, plane_no=normal)

areas = {}
for key, (west, south, east, north) in zones.items():
    mesh.materials.append(bpy.data.materials.new('PlanFloor_' + key))
    slot = len(mesh.materials) - 1
    area = 0.
    for face in geometry.faces:
        center = face.calc_center_median()
        if face.normal.z > .99 and abs(center.z) < .001 and west < center.x < east and south < 4 - center.y < north:
            face.material_index = slot
            area += face.calc_area()
    expected=(east-west)*(north-south)
    if key=='SPA' and basin:
        extent=POOL_CLEAR
        expected-=(extent[2]-extent[0])*(extent[3]-extent[1])/10000
    assert abs(area-expected)<.004,(key,area,expected)
    areas[key] = round(area, 4)
assert all(edge.is_manifold for edge in geometry.edges)
assert abs(volume_before - geometry.calc_volume()) < .0001
geometry.to_mesh(mesh)
geometry.free()
bpy.ops.export_scene.fbx(filepath=str(folder / 'SM_Mansion_B1_Foundation.fbx'), use_selection=True,
                         axis_forward='-Y', axis_up='Z', object_types={'MESH'}, bake_anim=False)
receipt_file.write_text(json.dumps(dict(zones=zones, areas_m2=areas, volume_m3=volume_before, pool_basin=bool(basin)), indent=2) + '\n',
                        encoding='utf-8')
