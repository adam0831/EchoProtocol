"""Model the wall-mounted garment rail for the compact upstairs dressing room."""

from math import atan2, pi
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector


destination, = sys.argv[sys.argv.index('--') + 1:]
destination = Path(destination)
destination.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
metal = bpy.data.materials.new('BrushedMetal')
fastener = bpy.data.materials.new('Fastener')
pieces = []


def point(x, depth, z):
    return Vector((x / 100, -depth / 100, z / 100))


def cylinder(label, head, tail, radius, finish, segments=32):
    start, end = point(*head), point(*tail)
    axis = end - start
    bpy.ops.mesh.primitive_cylinder_add(vertices=segments, radius=radius / 100, depth=axis.length,
                                        location=(start + end) / 2)
    part = bpy.context.object
    part.name = label
    part.rotation_euler = axis.to_track_quat('Z', 'Y').to_euler()
    part.data.materials.append(finish)
    for face in part.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    bevel = part.modifiers.new('Machined edges', 'BEVEL')
    bevel.width = .0008
    bevel.segments = 3
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    uvs = part.data.uv_layers.active.data
    for face in part.data.polygons:
        coordinates = [part.data.vertices[part.data.loops[index].vertex_index].co for index in face.loop_indices]
        angles = [atan2(vertex.y, vertex.x) for vertex in coordinates]
        wrap = max(angles) - min(angles) > pi
        for index, vertex, angle in zip(face.loop_indices, coordinates, angles):
            if abs(face.normal.z) > .7:
                uvs[index].uv = vertex.x, vertex.y
            else:
                if wrap and angle < 0:
                    angle += 2 * pi
                uvs[index].uv = radius * angle / 100, vertex.z
    pieces.append(part)


for x in (-50, 50):
    cylinder('Wall flange', (x, -.2, 0), (x, .53, 0), 3.8, metal)
    cylinder('Inner collar', (x, .4, 0), (x, 2.8, 0), 2.13, metal)
    cylinder('Wall arm', (x, 2.7, 0), (x, 31, 0), 1.58, metal)
    cylinder('Bar bracket', (x, 30, 0), (x, 32, 0), 1.84, metal)
    for z in (-2.53, 2.53):
        cylinder('Flush fixing head', (x, .49, z), (x, .77, z), .54, fastener, segments=12)

cylinder('Hanging rod', (-56, 31, 0), (56, 31, 0), 1.58, metal, segments=48)
for x, sign in ((-56, -1), (56, 1)):
    cylinder('Rounded end plug', (x, 31, 0), (x + sign * .3, 31, 0), 1.52, fastener)

bpy.ops.object.select_all(action='DESELECT')
for part in pieces:
    part.select_set(True)
bpy.context.view_layer.objects.active = pieces[0]
bpy.ops.object.join()
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
rail = bpy.context.object
rail.name = 'SM_Mansion_WallClothesRail'
geometry = bmesh.new()
geometry.from_mesh(rail.data)
assert all(edge.is_manifold for edge in geometry.edges)
assert len(geometry.faces) > 600
geometry.free()
assert rail.data.uv_layers and all(slot.material for slot in rail.material_slots)
bpy.ops.export_scene.fbx(filepath=str(destination / f'{rail.name}.fbx'), use_selection=True,
                         axis_forward='-Y', axis_up='Z', object_types={'MESH'}, bake_anim=False)
