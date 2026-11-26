"""Build measured cinema fittings with rounded cases and real mounting surfaces."""

from math import cos, sin, tau
from pathlib import Path
import sys

import bmesh
import bpy


args = sys.argv[sys.argv.index('--') + 1:]
OUT = Path(args[0])
bpy.ops.wm.read_factory_settings(use_empty=True)
parts = []


def finish(obj, slot):
    mesh = obj.data
    mesh.materials.append(bpy.data.materials.get(slot) or bpy.data.materials.new(slot))
    uv = mesh.uv_layers.new(name='Metres')
    for face in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        u, v = [i for i in range(3) if i != axis]
        for loop in face.loop_indices:
            point = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = point[u], point[v]
    parts.append(obj)


def case(label, point, dimensions, bevel, slot):
    x, y, z = point
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x/100, -y/100, z/100))
    obj = bpy.context.object
    obj.name = label
    obj.scale = tuple(value/100 for value in dimensions)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = obj.modifiers.new('Rounded edges', 'BEVEL')
    mod.width = bevel/100
    mod.segments = 3
    bpy.ops.object.modifier_apply(modifier=mod.name)
    finish(obj, slot)


def turned(label, axis, center, profiles, slot):
    sides = 40
    vertices = []
    for along, radius in profiles:
        for i in range(sides):
            u,v = radius*cos(i*tau/sides), radius*sin(i*tau/sides)
            offset = (along,u,v) if axis == 0 else (u,v,along)
            x,y,z = [p+d for p,d in zip(center,offset)]
            vertices.append((x/100,-y/100,z/100))
    faces = [tuple(reversed(range(sides)))]
    for row in range(0, len(vertices)-sides, sides):
        for i in range(sides):
            j = (i+1)%sides
            faces.append((row+i,row+j,row+sides+j,row+sides+i))
    faces.append(tuple(range(len(vertices)-sides,len(vertices))))
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(vertices,[],faces)
    edit = bmesh.new()
    edit.from_mesh(mesh)
    assert all(edge.is_manifold for edge in edit.edges), label
    bmesh.ops.recalc_face_normals(edit,faces=list(edit.faces))
    edit.to_mesh(mesh)
    edit.free()
    mesh.update()
    obj = bpy.data.objects.new(label,mesh)
    bpy.context.collection.objects.link(obj)
    for face in mesh.polygons:
        face.use_smooth = len(face.vertices) == 4
    finish(obj,slot)


def write_fbx(name):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
    obj.name = obj.data.name = name
    OUT.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(OUT/f'{name}.fbx'),use_selection=True,axis_forward='-Y',axis_up='Z',
                             object_types={'MESH'},bake_anim=False,mesh_smooth_type='FACE')


def projector():
    case('Ceiling plate', (0,0,-.9), (15,16,2), .35, 'Steel')
    turned('Short drop column',2,(0,0,0),((-16,2.8),(-15,3.2),(-2.1,3.2),(-1.5,3.4)),'Steel')
    case('Pivot support', (0,0,-16.3), (8,10,3), .55, 'Steel')
    case('Mount saddle', (0,0,-18), (17,23,2.2), .56, 'Steel')
    case('Moulded enclosure', (0,0,-27.4), (36,45,17.2), 3.1, 'Housing')
    case('Rear connector bed', (18,2,-28), (2,28,5), .4, 'Steel')
    turned('Lens bezel',0,(-17.7,-4,-28),((.5,6.9),(-.7,7.1),(-2.3,6.94),(-3.5,6.1),
           (-3.5,4.66),(-2.86,4.35),(-.4,4.3)), 'Steel')
    turned('Blue coated optics',0,(-17.7,-4,-28),((-.4,4.38),(-2.82,4.38),(-3.13,3.8),
           (-3.3,2.7),(-3.45,.85)), 'Optic')
    for i in range(9):
        case(f'Air vent rib {i+1}', (-12.8+i*2.4,22.35,-27.3), (1.1,.82,7.45), .17, 'Steel')
    case('Short power lead', (7,0,-12), (1.15,1.15,24.2), .35, 'Housing')
    write_fbx('SM_Mansion_CinemaProjector')


def speaker():
    case('Countersunk mounting flange', (-.4,0,0), (1.2,26.8,37.6), .38, 'Steel')
    case('Rounded surround cabinet', (-3.8,0,0), (6.8,24.2,35.2), 1.55, 'Housing')
    case('Recessed fabric baffle', (-7.15,0,0), (.6,20.5,31.4), .19, 'Fabric')
    for name, z, size in (('Woofer',-5.,7.8),('Tweeter',9.4,3.1)):
        turned(name+' surround',0,(-7.35,0,z),((.45,size),(-.28,size),(-.65,size*.92),
               (-.7,size*.82),(-.24,size*.77)), 'Steel')
        turned(name+' cone',0,(-7.45,0,z),((.34,size*.8),(-.2,size*.75),(.04,size*.43),
               (-.35,size*.27),(-.45,size*.14)), 'Fabric')
    for n in range(21):
        case(f'Grille bar {n+1}', (-8.15,0,14.5-n*1.45), (.56,21.7,.32), .11, 'Steel')
    for edge in (-10.8,10.8):
        case('Grille frame', (-7.8,edge,0), (1.16,.65,31.7), .15, 'Housing')
    write_fbx('SM_Mansion_CinemaSurroundSpeaker')


def uplight():
    case('Wall plate', (-.7,0,4.7), (2.1,56,10.4), .38, 'Steel')
    case('Shallow tray', (-7.35,0,1.2), (14,55,3.7), 1., 'Housing')
    case('Glare shield', (-14,0,4.6), (1.7,55,7.4), .47, 'Housing')
    case('Diffuser', (-7.2,0,4.6), (9.2,52,1.55), .32, 'Lens')
    for y in (-26.65,26.65):
        case('Tray end cap', (-7.3,y,4.3), (13.8,1.32,7.5), .32, 'Steel')
    write_fbx('SM_Mansion_CinemaCeilingWash')


{'projector': projector, 'speakers': speaker, 'ceilingfill': uplight}[args[1] if len(args)>1 else 'projector']()
