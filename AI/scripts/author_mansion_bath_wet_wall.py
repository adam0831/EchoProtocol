"""Assign tile to the shower walls without changing the wall structure."""

import json
from pathlib import Path
import sys

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mansion_anteroom_plan import SHOWER_SCREEN_Y, describe_room


plan_path, source, output, key = sys.argv[sys.argv.index('--') + 1:]
source, output = Path(source), Path(output)
output.mkdir(parents=True, exist_ok=True)
plan = json.loads(Path(plan_path).read_text(encoding='utf-8'))
room = describe_room(plan, key)
x0, y0, _, _ = room['room']
z = room['floor']
if key not in ('G_BATH', 'A_BATH', 'B_BATH', 'C_BATH', 'D_BATH', 'M_BATH'):
    raise ValueError(f'No measured shower wall profile for {key}')

# Local points use metres with the Blender Y direction reversed from Unreal.
screen = SHOWER_SCREEN_Y[key]
east_face = 1885 if key == 'M_BATH' else room['parts']['east']['pieces'][0][0]
return_side = 'south' if key == 'A_BATH' else 'north'
return_face = room['parts'][return_side]['pieces'][0][1]
near, far = sorted((return_face, screen))
regions = (
    ('east', 0, east_face, 1, near, far, -1),
    (return_side, 1, return_face, 0, east_face - 128, east_face, -1 if return_side == 'south' else 1),
)
records = {}
for side, axis, wall_face, horizontal, start, finish, interior_normal in regions:
    name = room['parts'][side]['name']
    head = z + 220
    holes = [[max(start, cut[horizontal]), min(finish, cut[horizontal + 3]),
              max(z, cut[2]), min(head, cut[5])]
             for cut in room['parts'][side].get('cuts', ())
             if cut[axis] < wall_face < cut[axis + 3]]
    holes = [hole for hole in holes if hole[0] < hole[1] and hole[2] < hole[3]]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source / f'{name}.fbx'))
    actor, = (item for item in bpy.context.scene.objects if item.type == 'MESH')
    bpy.context.view_layer.objects.active = actor
    actor.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mesh = actor.data
    original_slots = tuple(item.name for item in mesh.materials)
    assert mesh.uv_layers and 'Plaster' in original_slots

    geometry = bmesh.new()
    geometry.from_mesh(mesh)
    bmesh.ops.remove_doubles(geometry, verts=list(geometry.verts), dist=.000001)
    assert all(edge.is_manifold for edge in geometry.edges)
    volume = geometry.calc_volume()
    bounds = (min(v.co[axis] for v in geometry.verts), max(v.co[axis] for v in geometry.verts))
    shared_upper_wall = name == 'SM_Mansion_UpperWalls'
    origin = (0, 0, 0) if shared_upper_wall else (x0, y0, z)
    sign = (1, -1, 1)

    def local(direction, value):
        return (value - origin[direction]) * sign[direction] / 100.

    for direction, coordinate in ((horizontal, start), (horizontal, finish), (2, z), (2, head)):
        point, normal = [0.] * 3, [0.] * 3
        point[direction], normal[direction] = local(direction, coordinate), 1.
        bmesh.ops.bisect_plane(geometry, geom=[*geometry.verts, *geometry.edges, *geometry.faces],
                              dist=.000001, plane_co=point, plane_no=normal)

    geometry.normal_update()
    lower, upper = sorted((local(horizontal, start), local(horizontal, finish)))
    slot = len(mesh.materials)
    mesh.materials.append(bpy.data.materials.new('WetWall'))
    area = 0.
    for face in geometry.faces:
        center = face.calc_center_median()
        if (face.normal[axis] * interior_normal > .99 and abs(center[axis] - local(axis, wall_face)) < .001
                and lower < center[horizontal] < upper and local(2, z) < center.z < local(2, head)):
            face.material_index = slot
            area += face.calc_area()

    expected = ((finish - start) * (head - z)
                - sum((right - left) * (top - bottom) for left, right, bottom, top in holes)) / 10000.
    assert expected * .96 < area <= expected * 1.001, (name, area, expected, bounds)
    assert all(edge.is_manifold for edge in geometry.edges)
    assert abs(geometry.calc_volume() - volume) < .00005, (name, volume, geometry.calc_volume())
    geometry.to_mesh(mesh)
    geometry.free()
    bpy.ops.export_scene.fbx(filepath=str(output / f'{name}.fbx'), use_selection=True,
                             axis_forward='-Y', axis_up='Z', object_types={'MESH'}, bake_anim=False)
    records[side] = {'mesh': name, 'area_m2': round(area, 5), 'volume_m3': round(volume, 6),
                     'base_slots': original_slots, 'wall_face_cm': wall_face,
                     'folder': 'Upstairs' if shared_upper_wall else 'Anterooms',
                     'extent_cm': [start, finish, z, head], 'openings_cm': holes}

receipt = output / f'wet_wall_{key.lower()}.json'
receipt.write_text(json.dumps(records, indent=2) + '\n', encoding='utf-8')
