"""Export a continuous graded site terrain with room for the facility and drain."""
import math
import sys
from pathlib import Path

import bpy

destination = Path(sys.argv[sys.argv.index('--') + 1])
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Unreal centimetres. Blender's right-handed Y is reversed on FBX import.
x_grid = sorted(set(range(-59000, 62001, 3000)) | {-6500, 0, 4800, 18000, -16000})
y_grid = sorted(set(range(-58000, 64001, 3000)) | {0, 880, 2120, 3200, -16000, 19000})
vertices, faces, indices = [], [], {}


def vertex(x, y):
    if (x,y) not in indices:
        distance = max(abs(x-2400), abs(y-1600))
        far = min(max((distance-12500)/17000,0),1.0)
        z = -16 + far * (-170 + 110*math.cos(x/8100)*math.sin(y/9300))
        indices[x,y] = len(vertices)
        vertices.append((x/100.0, -y/100.0, z/100.0))
    return indices[x,y]


for x0,x1 in zip(x_grid,x_grid[1:]):
    for y0,y1 in zip(y_grid,y_grid[1:]):
        if (0 <= x0 < x1 <= 4800 and 0 <= y0 < y1 <= 3200) or (
            -6500 <= x0 < x1 <= 0 and 880 <= y0 < y1 <= 2120
        ):
            continue
        a,b,c,d = (vertex(*p) for p in ((x0,y0),(x0,y1),(x1,y1),(x1,y0)))
        faces.extend(((a,b,c),(a,c,d)))

name = 'SM_Echowell_GradedSite'
mesh = bpy.data.meshes.new(name)
mesh.from_pydata(vertices, [], faces)
mesh.update()
uv = mesh.uv_layers.new(name='Ground metres')
for polygon in mesh.polygons:
    polygon.use_smooth = True
    for loop in polygon.loop_indices:
        v = mesh.vertices[mesh.loops[loop].vertex_index].co
        uv.data[loop].uv = (v.x,v.y)
obj = bpy.data.objects.new(name,mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(destination), use_selection=True, axis_forward='-Y', axis_up='Z',
                         global_scale=1.0, bake_anim=False)
