"""Author fitted gym equipment at life size."""

from mathutils import Vector
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy


args = sys.argv[sys.argv.index('--')+1:]
OUT = Path(args[0])
OUT.mkdir(parents=True,exist_ok=True)
LAYER = {}


def metres(point):
    x,y,z = point
    return Vector((x/100,-y/100,z/100))


def add_part(name,finish,bevel,radial=False):
    actor = bpy.context.object
    actor.name = name
    if finish not in LAYER:
        LAYER[finish] = bpy.data.materials.new(finish)
    actor.data.materials.append(LAYER[finish])
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if radial:
        for face in actor.data.polygons:
            face.use_smooth = len(face.vertices)==4
    finish_edges = actor.modifiers.new('Manufactured edges','BEVEL')
    finish_edges.width = bevel/100
    finish_edges.segments = 3
    bpy.ops.object.modifier_apply(modifier=finish_edges.name)
    return actor


def block(name,point,size,finish,bevel=.3):
    bpy.ops.mesh.primitive_cube_add(size=1,location=metres(point))
    bpy.context.object.dimensions = tuple(axis/100 for axis in size)
    return add_part(name,finish,bevel)


def bar(name,start,end,radius,finish,sides=28):
    a,b = metres(start),metres(end)
    line = b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides,radius=radius/100,depth=line.length,location=(a+b)/2)
    actor = bpy.context.object
    actor.rotation_euler = line.to_track_quat('Z','Y').to_euler()
    return add_part(name,finish,min(radius*.17,.3),sides>6)


def save(name):
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    obj = bpy.context.object
    obj.name = obj.data.name = name
    uv = obj.data.uv_layers.active
    for face in obj.data.polygons:
        normal = max(range(3),key=lambda axis:abs(face.normal[axis]))
        u,v = [axis for axis in range(3) if axis!=normal]
        for loop in face.loop_indices:
            point = obj.data.vertices[obj.data.loops[loop].vertex_index].co
            uv.data[loop].uv = point[u],point[v]
    bpy.ops.export_scene.fbx(filepath=str(OUT/f'{name}.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',
                             object_types={'MESH'},bake_anim=False,mesh_smooth_type='FACE')
    bpy.ops.object.delete(use_global=False)


def weights():
    for y in (-46,46):
        block('Tubular foot', (0,y,3.35), (49,7,5.5),'Steel',1.04)
        for x in (-20,20):
            block('Non-slip foot shoe', (x,y,1.25),(9,8,2.5),'Rubber',.53)
        bar('Seat stand', (0,y,5), (0,y*.87,36.7),3.3,'Steel')
    block('Long frame', (0,0,35), (10,108,5.3),'Steel',.77)
    block('Plywood pad plate', (0,0,38), (33.5,117,2.2),'Steel',.68)
    block('Rounded foam bench cushion', (0,0,41), (33,122,5.2),'Padding',1.18)
    block('Tail carry grip', (0,63,36), (15,8,4),'Rubber',.88)
    save('SM_Mansion_GymFlatBench')

    for y in (-67,67):
        for x in (-18,18):
            block('Rack foot cap',(x,y,1.15),(10,12,2.3),'Rubber',.47)
            bar('Rack upright',(x,y,2.05),(x*.84,y,88),2.2,'Steel')
        block('Rack spreader',(0,y,8),(37,4,4.7),'Steel',.4)
    for level in (44,84):
        width = 34 if level==44 else 29
        block('Formed dumbbell cradle', (0,0,level), (width,142,4),'Steel',.54)
        block('Rubber cradle liner', (0,0,level+2.1), (width-1.2,140,.64),'Rubber',.17)
        for edge in (-1,1):
            block('Cradle rim',(edge*(width*.5-.4),0,level+4),(2,143,4.5),'Steel',.47)
        for row in range(5):
            cy=-52+row*26
            radius=(6 if level==44 else 4.3)+row*.23
            height=level+2.42+radius*.866
            bar('Steel dumbbell grip',(-11,cy,height),(11,cy,height),1.3,'Chrome')
            for sign in (-1,1):
                bar('Hex weight', (7.1*sign,cy,height), (13*sign,cy,height),radius,'Rubber',6)
    save('SM_Mansion_GymWeightRack')


def gym_mirror():
    for y in (-101,0,101):
        block('Backed mirror panel',(1.,y,181),(.82,100,148),'Reflective',.11)
        for z in (106,256):
            block('Aluminium retaining rail',(.78,y,z),(2,101,2.1),'Frame',.43)
        for edge in (-49.8,49.8):
            block('Aluminium edge trim',(.8,y+edge,181),(2.04,.96,150),'Frame',.2)
        for z in (119,245):
            block('Countersunk wall mounting strip',(.24,y,z),(.84,86,2.2),'Frame',.11)
    save('SM_Mansion_GymTrainingMirror')


def treadmill():
    for x in (-34,34):
        block('Moulded side housing',(x,-6,13),(10,176,14),'Steel',1.8)
        block('Non-slip foot rail',(x,-10,21),(9,153,2.2),'Rubber',.63)
        for y in (-75,74):
            block('Wide isolation foot',(x,y,3.35),(11,12,6.7),'Rubber',.75)
        bar('Bent console support',(x,72,17),(x,63,115),4.6,'Steel')
        bar('Rail support elbow',(x,63,103),(x*.88,49,100),4.5,'Steel')
        bar('Sleeved handrail',(x*.88,51,100),(x*.88,13,98),3.9,'Padding')
    block('Lower frame cross-member',(0,-76,9),(70,9,5.6),'Steel',.9)
    block('Drive motor cover',(0,79,15.5),(78,31,24),'Steel',4.8)
    block('Supported belt deck',(0,-12,14.5),(66,152,6),'Steel',.68)
    block('Running belt',(0,-12,18.6),(55,150,4),'Rubber',.64)
    bar('Rear roller',(-28,-86,17),(28,-86,17),5.1,'Chrome')
    block('Rear roller guard',(0,-91,13.7),(72,12,13.8),'Steel',2.2)
    block('Console crossbar',(0,60,114),(69,10,9.8),'Steel',1.65)
    bar('Console stalk',(0,61,115),(0,67,134),5.1,'Steel')
    block('Moulded console frame',(0,66,135),(51,16,9.8),'Steel',2.5)
    block('Off-state glass screen',(0,67,140),(37,12,1.7),'Display',.47)
    block('Inset control panel',(0,49,116),(31,14,6.5),'Steel',1.36)
    for x in (-8,0,8):
        block('Control key',(x,46,119),(5.6,4.2,1.7),'Padding',.45)
    save('SM_Mansion_GymTreadmill')


def treatment_table():
    for x in (-27,27):
        for y in (-68,68):
            block('Non-slip end cap',(x,y,1),(7.7,8.2,2),'Rubber',.33)
            block('Wooden table leg',(x,y,32.4),(6.4,7.2,62.5),'Oak',.56)
        block('Oak side apron',(x,0,61.5),(3.4,143.3,10),'Oak',.95)
        block('Oak rack stretcher',(x,0,28.5),(3.9,141,5),'Oak',.52)
    for y in (-68,68):
        block('Apron end rail',(0,y,63),(56,4.3,8),'Oak',.8)
    for n in range(9):
        block('Slatted linen shelf',(0,-59+n*14.8,30),(56,7.7,2.5),'Oak',.36)
    block('Rounded tabletop edge',(0,0,68.5),(74,185,4.7),'Oak',1.55)
    block('Padded treatment top',(0,0,75),(74.4,185.8,9.2),'Linen',3.4)
    for x in (-10,10):
        bar('Face-rest pin',(x,89,72),(x,110,72),1.9,'Chrome')
    # The cradle supports the sides of the head while leaving its center open.
    points=[(14*sin(radians(n)),108-13*cos(radians(n)),76.1) for n in range(30,331,10)]
    curve=bpy.data.curves.new('Face-rest upholstery','CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=.037
    curve.bevel_resolution=4
    curve.use_fill_caps=True
    spline=curve.splines.new('POLY')
    spline.points.add(len(points)-1)
    for point,position in zip(spline.points,points):point.co=(*metres(position),1.)
    obj=bpy.data.objects.new('Padded face-rest',curve)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.convert(target='MESH')
    bpy.context.object.data.materials.append(LAYER['Linen'])
    save('SM_Mansion_SpaTreatmentTable')


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    {'primarything':weights,'mirror':gym_mirror,'cardio':treadmill,
     'treatment':treatment_table}[args[1] if len(args)>1 else 'primarything']()
