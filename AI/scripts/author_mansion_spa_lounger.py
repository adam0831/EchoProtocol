"""Make a pool lounger with a shaped cushion and an open hardwood frame."""

import math
from pathlib import Path
import sys

import bmesh
import bpy


OUT=Path(sys.argv[sys.argv.index('--')+1])
NAME='SM_Mansion_IndoorPoolLounger'
SEGMENTS=56
RECLINE=math.radians(-33)
HINGE_Y=-19
HINGE_Z=33
bpy.ops.wm.read_factory_settings(use_empty=True)


def lie_back(x,y,z):
    return (x,HINGE_Y+y*math.cos(RECLINE)-z*math.sin(RECLINE),
            HINGE_Z+y*math.sin(RECLINE)+z*math.cos(RECLINE))


def mesh_part(label,vertices,faces,finish,smooth=False):
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata([(x/100,-y/100,z/100) for x,y,z in vertices],[],faces)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(edge.is_manifold for edge in bm.edges),label
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    for face in mesh.polygons:face.use_smooth=smooth and len(face.vertices)==4
    mesh.materials.append(bpy.data.materials.get(finish) or bpy.data.materials.new(finish))
    obj=bpy.data.objects.new(label,mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def timber(label,bounds,finish='Timber',tilt=False,bevel=.65):
    x,y,z,W,L,H=bounds
    vertices=[(a,b,c) for c in (z,H) for a,b in ((x,y),(W,y),(W,L),(x,L))]
    if tilt:vertices=[lie_back(*v) for v in vertices]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    obj=mesh_part(label,vertices,faces,finish)
    bpy.context.view_layer.objects.active=obj
    edge=obj.modifiers.new('Rounded timber edge','BEVEL')
    edge.width=bevel/100
    edge.segments=3
    bpy.ops.object.modifier_apply(modifier=edge.name)
    return obj


def cushion(label,width,near,far,bottom,tilt=False):
    vertices=[]
    profiles=((.925,0.),(.98,.6),(1.,1.8),(1.005,4.),(1.,6.1),(.974,8.5),(.88,9.5),(.68,10.2))
    center=(near+far)/2

    def shape(value):
        return math.copysign(abs(value)**.26,value)

    for span,height in profiles:
        for index in range(SEGMENTS):
            angle=index*2*math.pi/SEGMENTS
            x=shape(math.cos(angle))*span*width/2
            y=center+shape(math.sin(angle))*span*(far-near)/2
            point=(x,y,bottom+height)
            vertices.append(lie_back(*point) if tilt else point)
    faces=[tuple(reversed(range(SEGMENTS)))]
    for start in range(0,len(vertices)-SEGMENTS,SEGMENTS):
        for i in range(SEGMENTS):
            j=(i+1)%SEGMENTS
            faces.append((start+i,start+j,start+SEGMENTS+j,start+SEGMENTS+i))
    faces.append(tuple(range(len(vertices)-SEGMENTS,len(vertices))))
    return mesh_part(label,vertices,faces,'Linen',smooth=True)


def recline_brace(x):
    ends=((-52,31),(-71,67))
    corners=((-1.,-1.4),(1.,-1.4),(1.,1.4),(-1.,1.4))
    vertices=[(x+dx,y+.88*offset,z+.48*offset) for y,z in ends for dx,offset in corners]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return mesh_part('Adjustable backrest brace',vertices,faces,'Hardware')


parts=[]
for x in (-36,30):
    parts.append(timber('Continuous outer rail',(x,-94,25,x+6,94,33)))
    for y in (-77,69):
        parts.append(timber('Sealed hardwood foot',(x,y,0,x+6,y+8,27)))
        parts.append(timber('Rubber foot pad',(x-.25,y-.25,0,x+6.25,y+8.25,1),'Hardware',bevel=.25))
    parts.append(timber('Reclined support rail',(x+1,-78,-2,x+5,0,2),tilt=True))
    parts.append(timber('Hinge plate',(x-.3,-27,28,x+.8,-14,33),'Hardware',bevel=.24))
    parts.append(recline_brace(x+3))
for y in (-81,-39,-5,21,47,72,85):
    parts.append(timber('Seat slat',(-31,y,30,31,y+4,33.15),bevel=.42))
for y in (-73,-52,-29,-5):
    parts.append(timber('Backrest slat',(-33,y,-1,33,y+4,2.25),tilt=True,bevel=.42))
parts.append(cushion('Seat cushion',66,-21,90,32.9))
parts.append(cushion('Back cushion',66,-78,-1,2.05,tilt=True))

bpy.ops.object.select_all(action='DESELECT')
for obj in parts:obj.select_set(True)
bpy.context.view_layer.objects.active=parts[0]
bpy.ops.object.join()
chair=bpy.context.object
chair.name=NAME
chair.data.name=NAME
uv=chair.data.uv_layers.new(name='Metres')
for face in chair.data.polygons:
    axis=max(range(3),key=lambda i:abs(face.normal[i]))
    u,v=[i for i in range(3) if i!=axis]
    for index in face.loop_indices:
        point=chair.data.vertices[chair.data.loops[index].vertex_index].co
        uv.data[index].uv=(point[u],point[v])
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.fbx(filepath=str(OUT/f'{NAME}.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',
                         object_types={'MESH'},bake_anim=False,mesh_smooth_type='FACE')
