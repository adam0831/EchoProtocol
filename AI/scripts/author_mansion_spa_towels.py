"""Shape a small stack of folded towels for the indoor pool's dry shelf."""

import math
from pathlib import Path
import sys

import bmesh
import bpy


OUTPUT=Path(sys.argv[sys.argv.index('--')+1])
NAME='SM_Mansion_IndoorPoolTowels'
SAMPLES=48
vertices,faces=[],[]
bpy.ops.wm.read_factory_settings(use_empty=True)

for cx,cy,base,width,depth,angle in ((0,0,0,32,28,0),(.5,.6,3.38,32,28,-.04),
                                      (-.7,.1,6.78,30,26,.05)):
    start=len(vertices)
    profiles=((.87,0),(.97,.35),(1.,.95),(.99,1.85),(.97,2.85),(.89,3.38),(.75,3.43))
    for scale,height in profiles:
        for i in range(SAMPLES):
            phase=i*2*math.pi/SAMPLES
            c,s=math.cos(phase),math.sin(phase)
            x=math.copysign(abs(c)**.28,c)*width*scale/2
            y=math.copysign(abs(s)**.28,s)*depth*scale/2
            z=base+height+(.13*math.cos(3*phase) if height else 0)
            vertices.append(((cx+x*math.cos(angle)-y*math.sin(angle))/100,
                             -(cy+x*math.sin(angle)+y*math.cos(angle))/100,z/100))
    faces.append(tuple(reversed(range(start,start+SAMPLES))))
    for ring in range(start,len(vertices)-SAMPLES,SAMPLES):
        for i in range(SAMPLES):
            nxt=(i+1)%SAMPLES
            faces.append((ring+i,ring+nxt,ring+SAMPLES+nxt,ring+SAMPLES+i))
    faces.append(tuple(range(len(vertices)-SAMPLES,len(vertices))))

mesh=bpy.data.meshes.new(NAME)
mesh.from_pydata(vertices,[],faces)
bm=bmesh.new()
bm.from_mesh(mesh)
assert all(edge.is_manifold for edge in bm.edges)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(mesh)
bm.free()
mesh.update()
mesh.materials.append(bpy.data.materials.new('Linen'))
uv=mesh.uv_layers.new(name='Metres')
for face in mesh.polygons:
    face.use_smooth=len(face.vertices)==4
    axis=max(range(3),key=lambda i:abs(face.normal[i]))
    u,v=[i for i in range(3) if i!=axis]
    for loop in face.loop_indices:
        point=mesh.vertices[mesh.loops[loop].vertex_index].co
        uv.data[loop].uv=(point[u],point[v])
actor=bpy.data.objects.new(NAME,mesh)
bpy.context.collection.objects.link(actor)
bpy.context.view_layer.objects.active=actor
actor.select_set(True)
OUTPUT.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.fbx(filepath=str(OUTPUT/f'{NAME}.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',
                         object_types={'MESH'},bake_anim=False,mesh_smooth_type='FACE')
