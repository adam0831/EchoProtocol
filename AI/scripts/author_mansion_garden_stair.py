"""Model the supported steel-and-stone stair and its continuous walk surface."""

import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).parent))
from mansion_garden_stair import (FIRST_STEP, LAST_STEP, LEFT, LOW_JOIN, LOW_JOIN_Z, LOW_Z,
                                  ORIGIN, RAIL_MESH, RAMP_MESH, RIGHT, RISE, RISERS,
                                  SUPPORT_MESH, TOP_JOIN, TOP_Z, TREAD, TREADS_MESH, ramp_height)


output = Path(sys.argv[sys.argv.index('--') + 1])
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = 'METRIC'


def coordinates(point):
    x,y,z=(v-o for v,o in zip(point,ORIGIN))
    return x/100,-y/100,z/100


def part(points, faces):
    data=bpy.data.meshes.new('Fabricated part')
    data.from_pydata([coordinates(point) for point in points],[],faces)
    mesh=bmesh.new()
    mesh.from_mesh(data)
    assert all(edge.is_manifold for edge in mesh.edges)
    bmesh.ops.recalc_face_normals(mesh,faces=list(mesh.faces))
    mesh.to_mesh(data)
    mesh.free()
    obj=bpy.data.objects.new('Fabricated part',data)
    bpy.context.collection.objects.link(obj)
    return obj


def strip(profile, left, right):
    count=len(profile)
    points=[(x,y,z) for x in (left,right) for y,z in profile]
    sides=[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    return part(points,[tuple(range(count)),tuple(range(count,count*2)),*sides])


def box(x0,y0,z0,x1,y1,z1):
    return strip([(y0,z0),(y1,z0),(y1,z1),(y0,z1)],x0,x1)


def tube(start,end,radius,sides=12):
    begin,finish=map(Vector,(start,end))
    along=(finish-begin).normalized()
    side=along.cross(Vector((1,0,0))).normalized()
    normal=along.cross(side).normalized()
    points=[]
    for center in (begin,finish):
        for i in range(sides):
            angle=i*math.tau/sides
            points.append(tuple(center+radius*(math.cos(angle)*side+math.sin(angle)*normal)))
    faces=[(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
    return part(points,[tuple(range(sides)),tuple(range(sides,2*sides)),*faces])


def export(name, objects, category, bevel):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    body=bpy.context.object
    body.name=body.data.name=name
    if bevel:
        modifier=body.modifiers.new('Rounded edge','BEVEL')
        modifier.width=bevel/100
        modifier.segments=2
        modifier.limit_method='ANGLE'
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    body.data.materials.append(bpy.data.materials.new(category))
    uv=body.data.uv_layers.new(name='Metres')
    for face in body.data.polygons:
        axis=max(range(3),key=lambda i:abs(face.normal[i]))
        a,b=(i for i in range(3) if i!=axis)
        for loop in face.loop_indices:
            co=body.data.vertices[body.data.loops[loop].vertex_index].co
            uv.data[loop].uv=(co[a],co[b])
    bpy.ops.export_scene.fbx(filepath=str(output/f'{name}.fbx'),use_selection=True,
                             axis_forward='-Y',axis_up='Z',object_types={'MESH'},bake_anim=False,
                             mesh_smooth_type='FACE')
    bpy.data.objects.remove(body,do_unlink=True)


top=[(TOP_JOIN,TOP_Z),(FIRST_STEP,TOP_Z)]
for step in range(1,RISERS):
    y=FIRST_STEP+(step-1)*TREAD
    z=TOP_Z-step*RISE
    top.extend(((y,z),(y+TREAD,z)))
top.extend(((LAST_STEP,LOW_Z),(LOW_JOIN,LOW_JOIN_Z)))
# Use a continuous stair soffit beneath the complete stone tread profile. The
# two landings share the ends, so no raised seam crosses the walking surface.
bottom=[(LOW_JOIN,-37),(LAST_STEP,-37),(FIRST_STEP,TOP_Z-26),(TOP_JOIN,TOP_Z-26)]
export(TREADS_MESH,[strip(top+bottom,LEFT,RIGHT)],'Pavers',.38)

support=[]
for x in (LEFT+6,RIGHT-6):
    support.append(strip([(TOP_JOIN,354),(FIRST_STEP,354),(LAST_STEP,-33),(LAST_STEP,-47),
                          (FIRST_STEP,338),(TOP_JOIN,338)],x-4,x+4))
    for y,head in ((2843,357),(3047,247),(3280,101)):
        foot=-43 if y<3200 else -53
        support.extend((box(x-4,y-4,foot,x+4,y+4,head),
                        box(x-13,y-13,foot-4,x+13,y+13,foot+6)))
export(SUPPORT_MESH,support,'Metal',.16)

rail=[]
for x in (LEFT-3,RIGHT+3):
    heights=[(2803,TOP_Z),(FIRST_STEP,TOP_Z),(LAST_STEP,LOW_Z),(3630,ramp_height(3630))]
    rail.extend(tube((x,y0,z0+103),(x,y1,z1+103),2.1) for (y0,z0),(y1,z1) in zip(heights,heights[1:]))
    stations=[2812,TOP_JOIN,2909,*range(2985,LAST_STEP-35,72),LAST_STEP,3630]
    for y in stations:
        z=ramp_height(y)
        # The first post bears on the parapet-side landing. The raking posts
        # are sunk past the nearest nosing so the steel plates stay supported.
        rail.extend((tube((x,y,z-17),(x,y,z+102),1.8),box(x-5,y-4,z-19,x+5,y+4,z-17)))
    for (y0,z0),(y1,z1) in zip(heights,heights[1:]):
        rail.append(tube((x,y0,z0+10),(x,y1,z1+10),1.25))
        divisions=math.ceil((y1-y0)/10)
        for index in range(1,divisions):
            y=y0+(y1-y0)*index/divisions
            z=ramp_height(y)
            rail.append(tube((x,y,z+10),(x,y,z+102),.68,8))
export(RAIL_MESH,rail,'Metal',0)

ramp=[(y,ramp_height(y)) for y in (TOP_JOIN,FIRST_STEP,LAST_STEP,LOW_JOIN)]
floor=[(y,z-8) for y,z in reversed(ramp)]
export(RAMP_MESH,[strip(ramp+floor,LEFT+1,RIGHT-1)],'Metal',0)
(output/'garden_stair.json').write_text(json.dumps({'origin':ORIGIN,'risers':RISERS,'rise_cm':RISE,
    'tread_cm':TREAD,'width_cm':RIGHT-LEFT,'upper_z_cm':TOP_Z,'lower_z_cm':LOW_Z,
    'true_upper_join_cm':TOP_JOIN,'true_lower_join_cm':LOW_JOIN},indent=2)+'\n',encoding='utf-8')
