"""Reuse an unscaled Poly Haven rung and form the rail, fixing brackets and gate."""

import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix,Vector

sys.path.insert(0,str(Path(__file__).parent))
from mansion_lift_route import (BOTTOM, FRAME_MESH, GATE_MESH, GATE_ORIGIN, PITCH_CM,
                                RUNG_COUNT, RUNG_FIRST, RUNG_MESH, RUNG_Y, TOP, X)
from mansion_solid_faces import solid_faces


source,out=map(Path,sys.argv[sys.argv.index('--')+1:])
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
donor=next(obj for obj in bpy.context.scene.objects if obj.name=='modular_fire_escape_ladder_bottom')
data=donor.data
points=[donor.matrix_world@vertex.co for vertex in data.vertices]
lo,hi=-1.936,-1.912
faces=[face for face in data.polygons if all(3.646<points[index].x<4.097 and lo<points[index].z<hi
                                               for index in face.vertices)]
assert len(faces)>=8, len(faces)
indexes=sorted({index for face in faces for index in face.vertices})
pivot=Vector(tuple((min(points[v][axis] for v in indexes)+max(points[v][axis] for v in indexes))*.5 for axis in range(3)))
assert .44<max(points[v].x for v in indexes)-min(points[v].x for v in indexes)<.46
obj=bpy.data.meshes.new(RUNG_MESH)
mesh_vertices=[]
mesh_faces=[]
uv_layers=[]
index_by_source={value:i for i,value in enumerate(indexes)}
for rung in range(RUNG_COUNT):
    z=(RUNG_FIRST+PITCH_CM*rung-BOTTOM)/100
    mesh_vertices.extend(points[index]-pivot+Vector((0,0,z)) for index in indexes)
    start=len(indexes)*rung
    for face in faces:
        mesh_faces.append(tuple(start+index_by_source[index] for index in face.vertices))
        uv_layers.append([data.uv_layers.active.data[loop].uv.copy() for loop in face.loop_indices])
obj.from_pydata(mesh_vertices,[],mesh_faces)
uv=obj.uv_layers.new(name='Provider UV')
for face,values in zip(obj.polygons,uv_layers):
    for key,value in zip(face.loop_indices,values):uv.data[key].uv=value
obj.materials.append(data.materials[0])
actor=bpy.data.objects.new(RUNG_MESH,obj)
bpy.context.collection.objects.link(actor)
bpy.ops.object.select_all(action='DESELECT')
actor.select_set(True)
bpy.context.view_layer.objects.active=actor
bpy.ops.export_scene.gltf(filepath=str(out/'LiftRungs.glb'),export_format='GLB',use_selection=True)


def steel(name,pieces,origin):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    vertices,faces=solid_faces(pieces,())
    ox,oy,oz=origin
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([((x-ox)/100,-(y-oy)/100,(z-oz)/100) for x,y,z in vertices],[],faces)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(edge.is_manifold for edge in bm.edges),name
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.dissolve_limit(bm,angle_limit=.00001,verts=list(bm.verts),edges=list(bm.edges))
    bm.to_mesh(mesh)
    bm.free()
    actor=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(actor)
    actor.select_set(True)
    bpy.context.view_layer.objects.active=actor
    bevel=actor.modifiers.new('Rolled steel edge','BEVEL')
    bevel.width=.002
    bevel.segments=2
    bevel.limit_method='ANGLE'
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    mesh.materials.append(bpy.data.materials.new('Metal'))
    uv=mesh.uv_layers.new(name='Metres')
    for face in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(face.normal[i]))
        i,j=[key for key in range(3) if key!=axis]
        for loop in face.loop_indices:
            coordinate=mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv=coordinate[i],coordinate[j]
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
                             axis_forward='-Y',axis_up='Z',object_types={'MESH'},bake_anim=False,
                             mesh_smooth_type='FACE')


frame=[]
for offset in (-24.25,24.25):
    x=X+offset
    frame.append((x-2.2,RUNG_Y-3.5,BOTTOM-3,x+2.2,RUNG_Y+3.5,TOP+65))
    for level in (0,380,740):
        frame.append((x-4,1476,level-13,x+4,RUNG_Y+1,level-5))
    frame.append((x-4,RUNG_Y-6,BOTTOM-2,x+4,RUNG_Y+6,BOTTOM+1))
steel(FRAME_MESH,frame,(X,RUNG_Y,BOTTOM))

gx,gy,gz=GATE_ORIGIN
leaf=[(gx+2,gy-2,gz+36,gx+139,gy+2,gz+42),(gx+2,gy-2,gz+99,gx+139,gy+2,gz+105)]
leaf.extend((gx+a,gy-2,gz+38,gx+a+3,gy+2,gz+102) for a in range(2,138,10))
leaf.append((gx+136,gy-2,gz+38,gx+139,gy+2,gz+102))
steel(GATE_MESH,leaf,GATE_ORIGIN)
(out/'lift_rung_proof.json').write_text(json.dumps({'rungs':RUNG_COUNT,'native_pitch_cm':PITCH_CM,
      'native_width_cm':round(200*max(abs((points[v]-pivot).x) for v in indexes),3),
      'source':'https://polyhaven.com/a/modular_fire_escape'},indent=2)+'\n',encoding='utf-8')
