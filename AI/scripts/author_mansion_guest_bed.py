"""Export a fitted upholstered bed with a shaped mattress and draped cover."""

import math
from pathlib import Path
import sys

import bmesh
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from author_mansion_gym_weights import LAYER, block, save


NAME='SM_Mansion_GuestBed'


def textile(name,vertices,faces,finish):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([(x/100,-y/100,z/100) for x,y,z in vertices],[],faces)
    edit=bmesh.new()
    edit.from_mesh(mesh)
    assert all(edge.is_manifold for edge in edit.edges),name
    bmesh.ops.recalc_face_normals(edit,faces=list(edit.faces))
    edit.to_mesh(mesh)
    edit.free()
    mesh.update()
    mesh.uv_layers.new(name='Metres')
    for polygon in mesh.polygons:
        polygon.use_smooth=len(polygon.vertices)==4
    if finish not in LAYER:
        LAYER[finish]=bpy.data.materials.new(finish)
    mesh.materials.append(LAYER[finish])
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)


def mattress():
    profile=((.966,29),(.994,30.4),(1.,32.5),(1.,50.4),(.986,52.7),(.95,54),(.80,54.7))
    sides=64
    vertices=[]
    for span,z in profile:
        for step in range(sides):
            angle=math.tau*step/sides
            a,b=math.cos(angle),math.sin(angle)
            x=math.copysign(abs(a)**.23,a)*80*span
            y=math.copysign(abs(b)**.23,b)*100*span-1
            vertices.append((x,y,z))
    faces=[tuple(reversed(range(sides)))]
    for ring in range(len(profile)-1):
        base=ring*sides
        for i in range(sides):
            j=(i+1)%sides
            faces.append((base+i,base+j,base+j+sides,base+i+sides))
    faces.append(tuple(range(len(vertices)-sides,len(vertices))))
    textile('Rounded upholstered mattress',vertices,faces,'Mattress')


def cover():
    width,length=45,44
    vertices=[]
    for i in range(length):
        for j in range(width):
            x=-91+182*j/(width-1)
            y=-107+178*i/(length-1)
            side=max(0.,(abs(x)-79)/12)
            foot=max(0.,(-y-98)/9)
            folds=.72*math.sin(x*.137+y*.040)+.37*math.sin(y*.181-x*.051)
            hem=.36*math.sin(y*.123+x*.078)*max(side,foot)
            height=57.4-16.7*max(side,foot)**.88+folds+hem
            vertices.append((x,y,height))
    sheet=len(vertices)
    vertices.extend((x,y,z-2.4) for x,y,z in vertices[:sheet])
    faces=[]
    for i in range(length-1):
        for j in range(width-1):
            v=i*width+j
            quad=(v,v+1,v+width+1,v+width)
            faces.extend((quad,tuple(index+sheet for index in reversed(quad))))
    rim=(*range(width),*range(2*width-1,sheet,width),
         *range(sheet-2,sheet-width-1,-1),*range(sheet-2*width,0,-width))
    for a,b in zip(rim,rim[1:]+rim[:1]):
        faces.append((a,b,b+sheet,a+sheet))
    textile('Duvet with a rounded drape and sewn hem',vertices,faces,'Cover')


bpy.ops.wm.read_factory_settings(use_empty=True)
for x in (-64,64):
    for y in (-82,82):
        block('Recessed solid oak foot',(x,y,10.5),(11,13,21),'Oak',.75)
for x in (-84,84):
    block('Solid oak bed rail',(x,-1,22.5),(8,208,20),'Oak',1.25)
for y in (-101,100):
    block('Rounded end rail',(0,y,22.5),(165,8,20),'Oak',1.05)
for y in (-83,-59,-35,-11,13,37,61,85):
    block('Supported mattress slat',(0,y,27.65),(166,9,3.3),'Oak',.45)
block('Headboard shell',(0,103.5,61.5),(178,8,99),'Oak',2.7)
for x in (-43.1,43.1):
    block('Padded headboard panel',(x,96.8,77.9),(85.6,10.7,61.6),'HeadFabric',4.4)
mattress()
cover()
save(NAME)
