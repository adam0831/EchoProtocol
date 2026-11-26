"""Make original washroom fittings in measured centimetres for the basement."""

import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector


SAMPLES = 48
OUT = Path(sys.argv[sys.argv.index('--') + 1])
STEP = sys.argv[sys.argv.index('--') + 2]
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def build_mesh(label, vertices, faces, finish, smooth=True):
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata([(x / 100, -y / 100, z / 100) for x, y, z in vertices], [], faces)
    edit = bmesh.new()
    edit.from_mesh(mesh)
    assert all(edge.is_manifold for edge in edit.edges), label
    bmesh.ops.recalc_face_normals(edit, faces=list(edit.faces))
    edit.to_mesh(mesh)
    edit.free()
    mesh.update()
    mesh.materials.append(bpy.data.materials.get(finish) or bpy.data.materials.new(finish))
    uv = mesh.uv_layers.new(name='Metres')
    for face in mesh.polygons:
        face.use_smooth = smooth and len(face.vertices) == 4
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        u, v = [i for i in range(3) if i != axis]
        for index in face.loop_indices:
            point = mesh.vertices[mesh.loops[index].vertex_index].co
            uv.data[index].uv = point[u], point[v]
    obj = bpy.data.objects.new(label, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def join_rings(label, rings, finish):
    count = len(rings[0])
    faces = [tuple(reversed(range(count)))]
    for start in range(0, (len(rings) - 1) * count, count):
        for i in range(count):
            j = (i + 1) % count
            faces.append((start + i, start + j, start + count + j, start + count + i))
    faces.append(tuple(range((len(rings) - 1) * count, len(rings) * count)))
    return build_mesh(label, [vertex for ring in rings for vertex in ring], faces, finish)


def outline(width, depth, power):
    def shape(value):
        return math.copysign(abs(value) ** power, value)

    for i in range(SAMPLES):
        angle = 2 * math.pi * i / SAMPLES
        yield width / 2 * shape(math.cos(angle)), depth / 2 * shape(math.sin(angle))


def loft(label, profiles, finish='Ceramic', power=.62):
    return join_rings(label, [[(x + u, y + v, z) for u, v in outline(w, d, power)]
                              for x, y, w, d, z in profiles], finish)


def upright(label, profiles, finish, power=.24):
    return join_rings(label, [[(x + u, y, z + v) for u, v in outline(w, h, power)]
                              for x, y, z, w, h in profiles], finish)


def tube(label, points, radius, finish='Steel'):
    path = [Vector(point) for point in points]
    rings = []
    for i, point in enumerate(path):
        tangent = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        normal = tangent.cross(Vector((1, 0, 0))).normalized()
        side = normal.cross(tangent)
        rings.append([tuple(point + u * normal + v * side) for u, v in outline(radius * 2, radius * 2, 1)])
    return join_rings(label, rings, finish)


def export(name, parts):
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    actor = bpy.context.object
    actor.name = name
    actor.data.name = name
    bpy.ops.export_scene.fbx(filepath=str(OUT / f'{name}.fbx'), use_selection=True,
                             axis_forward='-Y', axis_up='Z', object_types={'MESH'},
                             bake_anim=False, mesh_smooth_type='FACE')


def basin():
    # Rim turns inward into a sloped, recessed bowl. The rear deck seats the tap.
    ceramic = loft('Vitreous bowl', [(0, 18, 48, 31, 72), (0, 19, 52, 35, 73),
        (0, 20, 59, 41, 80), (0, 20.8, 60, 42, 84), (0, 20.8, 58, 40, 85),
        (0, 24, 44, 27, 85), (0, 24, 41, 24, 83), (0, 24, 32, 17, 78),
        (0, 24, 15, 8, 75), (0, 24, 5, 5, 74.8)])
    apron = loft('Wall fixing', [(0, 3, 36, 6.4, 63), (0, 3, 38, 6.4, 65),
                                (0, 3, 44, 6.4, 76), (0, 3, 43, 6.4, 77)], 'Steel', .25)
    drain = loft('Waste', [(0, 24, 4.8, 4.8, 74.7), (0, 24, 4.8, 4.8, 75.35)], 'Steel', 1)
    drain_core = loft('Strainer interior', [(0, 24, 2.1, 2.1, 75.34), (0, 24, 2.1, 2.1, 75.44)], 'Frame', 1)
    trap = tube('Waste trap', [(0, 24, 73), (0, 24, 62), (0, 23, 59), (0, 21, 57),
                              (0, 16, 57), (0, 13, 58), (0, 12, 62), (0, 0, 62)], 1.8)
    tap = tube('Curved tap spout', [(0, 8, 84.9), (0, 8, 98), (0, 9, 101.5), (0, 11, 103.5),
                                  (0, 15, 104), (0, 18, 103), (0, 20, 101), (0, 21, 98)], 1.55)
    foot = loft('Mixer collar', [(0, 8, 5.5, 5.5, 84.9), (0, 8, 5.5, 5.5, 86), (0, 8, 4.4, 4.4, 90)], 'Steel', 1)
    handle = loft('Short mixer handle', [(5.5, 8, 3.6, 3.6, 84.9), (5.5, 8, 3.6, 3.6, 89),
                                         (5.5, 9.2, 3.6, 5.6, 90.4)], 'Steel', .45)
    export('SM_Mansion_StaffBasin', [ceramic, apron, drain, drain_core, trap, tap, foot, handle])


def toilet():
    base = loft('Vitreous pan', [(0, 25, 24, 32, 0), (0, 25, 25, 33, 1),
        (0, 26, 24, 33, 4), (0, 28, 23, 36, 16), (0, 30, 27, 42, 27),
        (0, 31, 35, 53, 36), (0, 31.5, 38, 59, 40), (0, 31.5, 37.8, 59, 42.5)], power=.78)
    seat = loft('Soft-close lid', [(0, 36, 35, 48, 42.45), (0, 36, 37.5, 50, 43.7),
                                  (0, 36, 37, 49, 45.5), (0, 36, 34, 46, 46.1)], power=.82)
    cistern = loft('Close-coupled cistern', [(0, 9.6, 33, 17.8, 42), (0, 9.6, 36, 18.3, 45),
        (0, 9.6, 37, 18.8, 74.5), (0, 9.6, 36.9, 18.8, 76), (0, 9.6, 35.3, 17.5, 77)], power=.25)
    spacer = upright('Cistern wall pad', [(0, 0, 58, 25, 26), (0, .8, 58, 25, 26)], 'Frame')
    button = loft('Dual flush button', [(0, 9.6, 4.8, 4.8, 76.9), (0, 9.6, 4.8, 4.8, 77.35),
                                        (0, 9.6, 4.3, 4.3, 77.55)], 'Steel', 1)
    export('SM_Mansion_StaffToilet', [base, seat, cistern, spacer, button])


def mirror():
    border = upright('Rounded metal surround', [(0, 0, 146, 60, 73), (0, .8, 146, 62, 75),
                     (0, 2.3, 146, 62, 75), (0, 2.8, 146, 61, 74)], 'Frame')
    reflection = upright('Reflective face', [(0, 2.75, 146, 58, 71),
                           (0, 2.95, 146, 58, 71)], 'Reflective')
    export('SM_Mansion_StaffMirror', [border, reflection])


def vanity():
    """Fit a 62 cm vanity around the basin and its existing trap."""
    def panel(name, x, y, width, depth, bottom, top, finish='Oak'):
        corner = .24
        return loft(name, [(x,y,width-corner,depth-corner,bottom),
                           (x,y,width,depth,bottom+corner/2),
                           (x,y,width,depth,top-corner/2),
                           (x,y,width-corner,depth-corner,top)], finish, .16)

    parts = [panel('Left side',-29.5,21,3,42,16,72), panel('Right side',29.5,21,3,42,16,72),
             panel('Shelf bottom',0,21,56,42,16,19),
             panel('Left wall mounting block',-20,.9,15,2.2,45,59,'Steel'),
             panel('Right wall mounting block',20,.9,15,2.2,45,59,'Steel'),
             panel('Left cabinet front',-14.62,43,28.85,2.,20,67.6),
             panel('Right cabinet front',14.62,43,28.85,2.,20,67.6)]
    # A continuous countertop meets the existing basin. Only the hidden waste
    # outlet passes through the small bore in the back of the stone.
    rim=list(outline(62.8,43.4,.12))
    opening=list(outline(7.2,7.2,1))
    rings=[[(x,y+21.7,z) for x,y in rim] if outer else [(x,y+24,z) for x,y in opening]
           for outer,z in ((True,69.1),(True,71.99),(False,71.99),(False,69.1))]
    faces=[]
    for edge in range(4):
        start=edge*SAMPLES
        end=((edge+1)%4)*SAMPLES
        for i in range(SAMPLES):
            j=(i+1)%SAMPLES
            faces.append((start+i,start+j,end+j,end+i))
    parts.append(build_mesh('Continuous stone top with waste bore',sum(rings,[]),faces,'Stone',False))
    for x in (-5.,5.):
        parts.append(tube('Stainless front pull',[(x,43.98,55),(x,46,55),(x,46,62),(x,43.98,62)],.55))
    export('SM_Mansion_BasinVanity', parts)


def soap_dispenser():
    plate = upright('Wall mount', [(0, 0, 118, 7, 13), (0, .9, 118, 7, 13)], 'Frame')
    body = loft('Refillable reservoir', [(0, 3.8, 6.8, 6.3, 111), (0, 3.8, 8, 7.5, 112.5),
        (0, 3.8, 8, 7.5, 122), (0, 3.8, 6.8, 6.2, 123.5)], 'Steel', .4)
    neck = loft('Pump stem', [(0, 4, 1.5, 1.5, 123), (0, 4, 1.5, 1.5, 126.2)], 'Frame', 1)
    pump = loft('Pump head', [(0, 6, 3.2, 7.5, 126), (0, 6.4, 3.5, 8, 127),
                              (0, 6.4, 3.1, 7.7, 128)], 'Steel', .38)
    export('SM_Mansion_StaffSoapDispenser', [plate, body, neck, pump])


def paper_holder():
    plate = upright('Wall mount', [(0, 0, 67, 17, 12), (0, 1.25, 67, 17, 12),
                                   (0, 1.6, 67, 16.6, 11.6)], 'Frame')
    spindle = upright('Paper housing', [(0, 1.5, 67, 16, 11), (0, 5, 67, 16, 11),
        (0, 9, 68, 15.8, 10), (0, 11, 68.5, 15, 8.8)], 'Steel', .38)
    opening = upright('Paper opening', [(0, 10.95, 66, 13, 2.4), (0, 11.07, 66, 13, 2.4)], 'Frame')
    paper = upright('Paper leading edge', [(0, 11.04, 65.8, 10.5, 1.35), (0, 11.11, 65.8, 10.5, 1.35)],
                     'Ceramic')
    export('SM_Mansion_StaffPaperHolder', [plate, spindle, opening, paper])


def shower():
    mixer = upright('Mixer escutcheon', [(0, -.4, 112, 12, 12), (0, 1.2, 112, 12, 12),
                                        (0, 1.8, 112, 11.6, 11.6)], 'Steel', 1)
    handle = upright('Ceramic valve handle', [(0, 1.7, 112, 6, 6), (0, 6.2, 112, 6, 6),
                                             (0, 6.8, 112, 5.5, 5.5)], 'Steel', 1)
    lever = loft('Mixer lever', [(0, 5.4, 2.2, 2.6, 112), (0, 5.4, 2.2, 2.6, 118)], 'Steel')
    bracket = upright('Riser wall fixing', [(0, -.4, 186, 7, 7), (0, 6.8, 186, 6, 6)], 'Steel', 1)
    pipe = tube('Riser and rounded arm', [(0, 6, 114), (0, 6, 207), (0, 6.8, 211), (0, 8.8, 214),
                                         (0, 12, 216), (0, 33, 216), (0, 39, 214), (0, 41, 210)], 1.25)
    head = loft('Rain head', [(0, 41, 24.8, 24.8, 207.5), (0, 41, 26, 26, 208.1),
                              (0, 41, 26, 26, 210.2), (0, 41, 24.6, 24.6, 211)], 'Steel', 1)
    spray = loft('Rubber spray face', [(0, 41, 22.9, 22.9, 207.2),
                                      (0, 41, 23.5, 23.5, 207.6)], 'Frame', 1)
    export('SM_Mansion_ChangingShower', [mixer,handle,lever,bracket,pipe,head,spray])

    def plate(label, x, y, w, d, z, height, corner, finish):
        return loft(label, [(x,y,w-corner,d-corner,z), (x,y,w,d,z+corner*.25),
                            (x,y,w,d,z+height-corner*.25),
                            (x,y,w-corner,d-corner,z+height)], finish, .17)

    bottom = plate('Floor shoe',-55.5,0,111,3.3,-.25,1.75,.34,'Steel')
    wall = plate('Anchored wall channel',-.8,0,2.8,3.8,.9,216,.37,'Steel')
    pane = plate('Safety glass',-56,0,107,1,1.2,214.8,.14,'Glass')
    edge = plate('Glass edge trim',-109.5,0,.95,1.5,1.3,214.6,.2,'Steel')
    export('SM_Mansion_ChangingShowerScreen', [bottom,wall,pane,edge])

    grates = [plate('Drain recess',0,0,66,7,-.28,.52,.22,'Frame')]
    grates.extend(plate(f'Drain blade {n+1}', 0,-2.6+n*1.3,64.7,.62,.20,.16,.08,'Steel') for n in range(5))
    export('SM_Mansion_ChangingShowerDrain', grates)

    east = plate('East shower wall tile',-.70,159.3,1.8,320.2,7.4,213.3,.11,'Tile')
    north = plate('Return shower wall tile',-88.8,319.3,179.3,1.8,7.4,213.3,.11,'Tile')
    export('SM_Mansion_ChangingShowerTile', [east,north])


if STEP == 'primarything':
    basin()
    toilet()
    mirror()
elif STEP == 'smallthings':
    soap_dispenser()
    paper_holder()
elif STEP == 'vanity':
    vanity()
else:
    assert STEP == 'shower', STEP
    shower()
