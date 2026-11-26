"""Build the worktop and floor plinth for two native cabinet assemblies."""

from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector


output=Path(sys.argv[sys.argv.index('--')+1])
name='SM_Mansion_KitchenIslandTrim'
bpy.ops.wm.read_factory_settings(use_empty=True)
materials={key:bpy.data.materials.new(key) for key in ('Stone','Oak')}
pieces=[]

for label,dimensions,center,bevel,material in (
        ('Inset timber plinth',(236,94,19),(0,0,9.5),.4,'Oak'),
        ('Rounded stone worktop',(252,111,6),(0,0,90),.75,'Stone')):
    bpy.ops.mesh.primitive_cube_add(size=1,location=Vector(center)/100)
    actor=bpy.context.object
    actor.name=label
    actor.dimensions=Vector(dimensions)/100
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    modifier=actor.modifiers.new('Rounded exposed edges','BEVEL')
    modifier.width=bevel/100
    modifier.segments=4
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    mesh=actor.data
    mesh.materials.append(materials[material])
    for original in tuple(mesh.uv_layers):
        mesh.uv_layers.remove(original)
    uv=mesh.uv_layers.new(name='Metres')
    uv.active_render=True
    for polygon in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(polygon.normal[i]))
        u,v=[i for i in range(3) if i!=axis]
        for loop in polygon.loop_indices:
            point=actor.matrix_world @ mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv=(point[u],point[v])
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(edge.is_manifold for edge in bm.edges) and bm.calc_volume(signed=True)>0,label
    bm.free()
    pieces.append(actor)

bpy.ops.object.select_all(action='DESELECT')
for actor in pieces:
    actor.select_set(True)
bpy.context.view_layer.objects.active=pieces[0]
bpy.ops.object.join()
stack=bpy.context.object
stack.name=name
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
output.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.fbx(filepath=str(output/f'{name}.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',
                         object_types={'MESH'},bake_anim=False,mesh_smooth_type='FACE')
