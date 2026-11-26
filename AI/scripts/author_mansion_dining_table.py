"""Model a full-size dining table with solid timber joinery and foot pads."""

import math
from pathlib import Path
import sys

import bmesh
import bpy


output=Path(sys.argv[sys.argv.index('--')+1])
name='SM_Mansion_DiningTable'
bpy.ops.wm.read_factory_settings(use_empty=True)
vertices,faces,slots=[],[],[]


def rounded_profile(cx,cy,width,depth,radius,height):
    for sign_x,sign_y,start in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        x=cx+sign_x*(width*.5-radius)
        y=cy+sign_y*(depth*.5-radius)
        for point in range(7):
            angle=math.radians(start+15*point)
            yield (x+radius*math.cos(angle),y+radius*math.sin(angle),height)


def join_profiles(profiles,slot):
    start=len(vertices)
    rings=[tuple(rounded_profile(*profile)) for profile in profiles]
    size=len(rings[0])
    for ring in rings:
        vertices.extend((x/100,y/100,z/100) for x,y,z in ring)
    faces.append(tuple(reversed(range(start,start+size))))
    for ring in range(start,start+(len(rings)-1)*size,size):
        for side in range(size):
            nxt=(side+1)%size
            faces.append((ring+side,ring+nxt,ring+size+nxt,ring+size+side))
    finish=start+(len(rings)-1)*size
    faces.append(tuple(range(finish,finish+size)))
    slots.extend([slot]*(2+(len(rings)-1)*size))


join_profiles([(0,0,width,depth,radius,z) for width,depth,radius,z in
               ((101,287,12,71.1),(103.6,289.6,13.2,72.6),
                (104,290,13.4,74.6),(103.6,289.6,13.2,75.5),(102.6,288.6,12.7,76))],0)
for end in (-1,1):
    y=88*end
    join_profiles([(0,y,83,9,1.5,63),(0,y,86,10,2,64),(0,y,86,10,2,72)],0)
    for side in (-1,1):
        x=37*side
        join_profiles([(x,y,8.2,8.2,1.2,0),(x,y,8.6,8.6,1.4,.3),
                       (x,y,8.6,8.6,1.4,1.1)],1)
        join_profiles([(x,y,8.2,8.2,1.2,1),(x,y,8.7,8.7,1.4,2),
                       (36*side,y,9.4,9.4,1.4,37),(34*side,y,10.2,10.2,1.5,66)],0)
join_profiles([(0,0,6,174,1.4,61),(0,0,7,176,1.6,62),(0,0,7,176,1.6,71.7)],0)

mesh=bpy.data.meshes.new(name)
mesh.from_pydata(vertices,[],faces)
mesh.update()
mesh.materials.append(bpy.data.materials.new('Oak'))
mesh.materials.append(bpy.data.materials.new('FootPad'))
uv=mesh.uv_layers.new(name='Metres')
for polygon,material in zip(mesh.polygons,slots):
    polygon.material_index=material
    polygon.use_smooth=False
    axis=max(range(3),key=lambda i:abs(polygon.normal[i]))
    u,v=[i for i in (1,0,2) if i!=axis]
    for loop in polygon.loop_indices:
        point=mesh.vertices[mesh.loops[loop].vertex_index].co
        uv.data[loop].uv=(point[u],point[v])

bm=bmesh.new()
bm.from_mesh(mesh)
assert all(edge.is_manifold for edge in bm.edges)
assert bm.calc_volume(signed=True)>0
bm.free()
actor=bpy.data.objects.new(name,mesh)
bpy.context.collection.objects.link(actor)
actor.select_set(True)
output.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.fbx(filepath=str(output/f'{name}.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',
                         object_types={'MESH'},bake_anim=False,mesh_smooth_type='FACE')
