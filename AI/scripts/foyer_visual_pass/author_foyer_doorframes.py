"""Model two fitted door linings and their mitered, profiled timber casings."""
import json
import sys
from pathlib import Path

import bmesh
import bpy


output = Path(sys.argv[sys.argv.index('--') + 1])
output.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system = 'METRIC'

# Cross section of one continuous lining and casing in centimetres. The
# 20 cm jamb depth fills the rough opening. Both faces have a projecting
# casing with a small shoulder, so side light can reveal their thickness.
PROFILE = (
    (-10.0, 0.0), (-10.4, 0.5), (-11.8, 0.5), (-12.4, 1.15),
    (-12.4, 9.3), (-11.9, 10.0), (-9.8, 10.0), (-9.8, 5.7),
    (9.8, 5.7), (9.8, 10.0), (11.9, 10.0), (12.4, 9.3),
    (12.4, 1.15), (11.8, 0.5), (10.4, 0.5), (10.0, 0.0),
)
MATERIALS = [bpy.data.materials.new(name) for name in ('Oak', 'Stop')]


def author(name, opening):
    half = opening / 2
    size = len(PROFILE)
    vertices = []
    for station in range(4):
        side = -1 if station < 2 else 1
        at_head = station in (1, 2)
        for depth, offset in PROFILE:
            height = 210 + offset * 1.58 if at_head else -0.2
            vertices.append((side * (half + offset) / 100, depth / 100, height / 100))
    faces = [tuple(reversed(range(size)))]
    indices = [0]
    for station in range(3):
        first = station * size
        second = (station + 1) * size
        for index in range(size):
            following = (index + 1) % size
            faces.append((first + index, first + following, second + following, second + index))
            indices.append(1 if index == size - 1 else 0)
    faces.append(tuple(range(3 * size, 4 * size)))
    indices.append(0)

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    for material in MATERIALS:
        mesh.materials.append(material)
    uv = mesh.uv_layers.new(name='Metres')
    for face, material in zip(mesh.polygons, indices):
        face.material_index = material
        is_head = 1 + size <= face.index < 1 + size * 2
        for loop in face.loop_indices:
            vert = mesh.vertices[mesh.loops[loop].vertex_index].co
            distance = vert.x if is_head else vert.z
            width = vert.y if abs(face.normal.y) < .5 else vert.z if is_head else vert.x
            uv.data[loop].uv = (distance, width)

    representation = bmesh.new()
    representation.from_mesh(mesh)
    assert all(edge.is_manifold for edge in representation.edges), name
    bmesh.ops.recalc_face_normals(representation, faces=list(representation.faces))
    representation.to_mesh(mesh)
    representation.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    modifier = obj.modifiers.new('Eased timber edges', 'BEVEL')
    modifier.width = 0.0012
    modifier.segments = 2
    modifier.limit_method = 'ANGLE'
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.ops.export_scene.fbx(filepath=str(output / f'{name}.fbx'), use_selection=True,
                            axis_forward='-Y', axis_up='Z', object_types={'MESH'},
                            bake_anim=False, mesh_smooth_type='FACE')
    bpy.data.objects.remove(obj, do_unlink=True)


frames = {'SM_Mansion_FoyerGalleryFrame': 175, 'SM_Mansion_FoyerStudyFrame': 90}
for name, width in frames.items():
    author(name, width)
(output / 'foyer_frames.json').write_text(json.dumps({
    'clear_width_cm': frames, 'clear_height_cm': 210, 'wall_thickness_cm': 20,
    'deepest_projection_cm': 2.4, 'minimum_z_cm': -0.2, 'scale': 1,
}, indent=2) + '\n')
print('Exported both fitted casings and linings.')
