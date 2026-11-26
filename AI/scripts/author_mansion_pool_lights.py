"""Build a compact recessed pool light with a rolled bezel and a separate lens."""

from math import cos, pi, sin
from pathlib import Path
import sys

import bmesh
import bpy


OUT=Path(sys.argv[sys.argv.index('--')+1])
NAME='SM_Mansion_IndoorPoolLight'
COUNT=56
bpy.ops.wm.read_factory_settings(use_empty=True)


def turn_part(name,profiles,finish):
    vertices=[(depth/100,-radius*cos(i*2*pi/COUNT)/100,radius*sin(i*2*pi/COUNT)/100)
              for depth,radius in profiles for i in range(COUNT)]
    faces=[tuple(reversed(range(COUNT)))]
    for start in range(0,len(vertices)-COUNT,COUNT):
        for i in range(COUNT):
            j=(i+1)%COUNT
            faces.append((start+i,start+j,start+COUNT+j,start+COUNT+i))
    faces.append(tuple(range(len(vertices)-COUNT,len(vertices))))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    geometry=bmesh.new()
    geometry.from_mesh(mesh)
    assert all(edge.is_manifold for edge in geometry.edges)
    bmesh.ops.recalc_face_normals(geometry,faces=list(geometry.faces))
    geometry.to_mesh(mesh)
    geometry.free()
    mesh.update()
    mesh.materials.append(bpy.data.materials.new(finish))
    uv=mesh.uv_layers.new(name='Metres')
    for face in mesh.polygons:
        face.use_smooth=len(face.vertices)==4
        for index in face.loop_indices:
            point=mesh.vertices[mesh.loops[index].vertex_index].co
            uv.data[index].uv=(point.y,point.z)
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    return obj


frame=turn_part('Rolled stainless bezel',((-.8,7.65),(-.25,7.9),(.52,8.),(1.24,7.95),
                (1.55,7.63),(1.55,6.44),(1.16,6.31),(.3,6.15)),'Steel')
turn_part('Recessed diffused lens',((.25,6.17),(.50,6.23),(.91,6.15),(1.1,6.05),(1.16,5.9)),'Lens')
bpy.context.view_layer.objects.active=frame
bpy.ops.object.join()
fixture=bpy.context.object
fixture.name=NAME
fixture.data.name=NAME
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.fbx(filepath=str(OUT/f'{NAME}.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',
                         object_types={'MESH'},bake_anim=False,mesh_smooth_type='FACE')
