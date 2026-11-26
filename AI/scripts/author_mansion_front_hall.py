"""Model the first native-size, scanned-material entrance structure."""

import argparse
from itertools import product
import json
from pathlib import Path
import sys

import bmesh
import bpy


parser = argparse.ArgumentParser()
parser.add_argument('stage', choices=('floor','south','window','east','west','north','ceiling'))
parser.add_argument('plan', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
args.output.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system = 'METRIC'

plan = json.loads(args.plan.read_text(encoding='utf-8'))
ground = plan['rooms']['G']
room = next(row for row in ground['rooms'] if row[0] == 'FOY')
assert room[2:6] == [6, 0, 10, 10] and ground['z'] == 0
x0, y0, x1, y1 = 600, 0, 1600, 1000
upstairs = round(plan['rooms']['F1']['z']*100)
origin = (x0, y0, 0)
materials = {name:bpy.data.materials.new(name) for name in ('Marble','Concrete','Plaster')}


def component(name, positions, faces, finish, bevel, floor_finish=False, soffit_finish=False):
    ox, oy, oz = origin
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([((x-ox)/100, -(y-oy)/100, (z-oz)/100) for x,y,z in positions],[],faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert all(edge.is_manifold for edge in bm.edges), name
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.dissolve_limit(bm, angle_limit=.00001, verts=list(bm.verts), edges=list(bm.edges))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    for slot in dict.fromkeys(finish):
        mesh.materials.append(materials[slot])
    if len(finish) > 1:
        for face in mesh.polygons:
            if floor_finish:
                face.material_index = int(face.normal.z > .99 and all(abs(mesh.vertices[i].co.z) < .0001
                                                                      for i in face.vertices))
            elif soffit_finish:
                face.material_index = int(face.normal.z < -.99)
            else:
                center_y = sum(mesh.vertices[i].co.y for i in face.vertices)/len(face.vertices)
                face.material_index = 0 if center_y > .15 else 1
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new('Rounded stone arris','BEVEL')
    modifier.width = bevel/100
    modifier.segments = 2
    modifier.limit_method = 'ANGLE'
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    uv = mesh.uv_layers.new(name='Metres')
    for face in mesh.polygons:
        axis = max(range(3),key=lambda i:abs(face.normal[i]))
        u,v = (i for i in range(3) if i!=axis)
        for corner in face.loop_indices:
            point = mesh.vertices[mesh.loops[corner].vertex_index].co
            uv.data[corner].uv = (point[u],point[v])
    return obj


def prism(name, profile, width, start, finish, bevel):
    n = len(profile)
    a,b = [(start,*p) for p in profile], [(start+width,*p) for p in profile]
    faces = [tuple(range(n)),tuple(range(n,2*n))]
    for i in range(n):
        j = (i+1)%n
        faces.append((i,j,j+n,i+n))
    return component(name,a+b,faces,finish,bevel,floor_finish=True)


def slab():
    # The downstand reaches into the buried part of the forecourt without touching its exposed top.
    # The source marble already has scanned grout joints. Use one continuous physical walking surface.
    prism('Slab and buried bearing', [(-20,-25),(y1+10,-25),(y1+10,0),
          (0,0),(0,-2.22),(-20,-2.22)],x1-x0+20,x0-10,['Concrete','Marble'],.14)
    return 'SM_Mansion_FrontHallSlab', {}


def south():
    # Reveal positions come from the checked E1 and FOY-window centre lines.
    entrance = next(d for d in ground['doors'] if d[:3] == ['FOY','OUT','S'])
    window = next(w for w in ground['windows'] if w[:2] == ['FOY','S'])
    door_center = round(entrance[3]*100)
    window_center = round(window[2]*100)
    # The installed 212 x 230 cm window uses the same 200 x 220 cm rough opening as the pilot.
    openings = [(door_center-90,door_center+90,-5,250),
                (window_center-100,window_center+100,60,280)]
    # Build the wall as one watertight skin with jambs, heads and sill surfaces.
    xs = sorted({x0,x1,*(p for l,h,_,_ in openings for p in (l,h))})
    zs = sorted({-5,upstairs+5,*(p for _,_,l,h in openings for p in (l,h))})
    points, faces, indices = [], [], {}
    occupied = {}
    for i,j in product(range(len(xs)-1),range(len(zs)-1)):
        x,X,z,Z = xs[i],xs[i+1],zs[j],zs[j+1]
        if any(l<=x and X<=h and b<=z and Z<=t for l,h,b,t in openings):
            continue
        occupied[(i,j)] = [(x,z),(X,z),(X,Z),(x,Z)]
    def face(coords):
        polygon = []
        for point in coords:
            if point not in indices:
                indices[point] = len(points)
                points.append(point)
            polygon.append(indices[point])
        faces.append(polygon)

    for (i,j), rim in occupied.items():
        front = [(x,-35,z) for x,z in rim]
        back = [(x,0,z) for x,z in rim]
        face(front)
        face(back[::-1])
        for k,(di,dj) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
            if (i+di,j+dj) not in occupied:
                end = (k+1)%4
                face([front[k],back[k],back[end],front[end]])
    component('Exterior wall and reveals',points,faces,['Concrete','Plaster'],.3)
    return 'SM_Mansion_FrontHallSouth',dict(openings=openings)


def solid_faces(pieces, cuts):
    """Return the exposed mesh of the union of pieces minus the planned openings."""
    axes = [sorted({position for bounds in (*pieces,*cuts) for position in (bounds[i],bounds[i+3])})
            for i in range(3)]
    cells = {}
    for cell in product(*(range(len(axis)-1) for axis in axes)):
        low = tuple(axis[i] for axis,i in zip(axes,cell))
        high = tuple(axis[i+1] for axis,i in zip(axes,cell))
        point = tuple((a+b)/2 for a,b in zip(low,high))
        def inside(bounds):
            return all(bounds[i] < point[i] < bounds[i+3] for i in range(3))
        if any(map(inside,pieces)) and not any(map(inside,cuts)):
            cells[cell] = (low,high)

    nodes, polygons, ids = [], [], {}
    for cell,(low,high) in cells.items():
        for face_axis,sign in product(range(3),(-1,1)):
            adjacent = list(cell)
            adjacent[face_axis] += sign
            if tuple(adjacent) in cells:
                continue
            u,v = (i for i in range(3) if i != face_axis)
            face = []
            for i,j in ((0,0),(1,0),(1,1),(0,1)):
                p = list(high if sign == 1 else low)
                p[u] = (low,high)[i][u]
                p[v] = (low,high)[j][v]
                p = tuple(p)
                if p not in ids:
                    ids[p] = len(nodes)
                    nodes.append(p)
                face.append(ids[p])
            polygons.append(face)
    return nodes,polygons


def side_wall(side):
    """Join a 20 cm partition into the facade with an inset tongue."""
    wall_x = x0 if side == 'west' else x1
    tongue = (x0+1,x0+10) if side == 'west' else (x1-10,x1-1)
    height = upstairs+5
    pieces = [
        (wall_x-10,0,-5,wall_x+10,y1,height),
        (tongue[0],-20,-5,tongue[1],0,height),
    ]
    opening = None
    if side == 'west':
        door = next(row for row in ground['doors'] if row[:3] == ['FOY','STUDY','W'])
        center = round(100*door[3])
        half_width = round(50*door[4])
        opening = (center-half_width,center+half_width,0,220)
    cuts = [(wall_x-10,opening[0],-5,wall_x+10,opening[1],opening[3])] if opening else []
    nodes,polygons = solid_faces(pieces,cuts)
    name = f'SM_Mansion_FrontHall{side.title()}'
    component(f'{side.title()} hall partition',nodes,polygons,['Plaster'],.22)
    return name,dict(axis_x=wall_x,opening=opening)


def north_wall():
    door = next(row for row in ground['doors'] if row[:3] == ['FOY','PUBLIC','N'])
    center = door[3]*100
    half = round(door[4]*50,1)
    opening = (center-half,center+half,0,220)
    # Stop flush with the next floor so the future bridge can lead straight into its gallery.
    pieces = [
        (x0+10,y1-10,-5,x1-10,y1+10,upstairs),
        (x0-9,y1-9,-5,x0+10,y1-1,upstairs),
        (x1-10,y1-9,-5,x1+9,y1-1,upstairs),
    ]
    cuts = [(opening[0],y1-10,-5,opening[1],y1+10,opening[3])]
    nodes,polygons = solid_faces(pieces,cuts)
    component('North partition and gallery reveal',nodes,polygons,['Plaster'],.22)
    return 'SM_Mansion_FrontHallNorth',dict(axis_y=y1,opening=opening)


def ceiling():
    upper_plan = plan['rooms']['F1']['rooms']
    void = next(row for row in upper_plan if row[0] == 'VOID')
    bridge = next(row for row in upper_plan if row[0] == 'GRAND')
    bx,by,bw,bd = [round(v*100) for v in bridge[2:6]]
    assert bx == round((void[2]+void[4])*100)
    sx,sy,sw,sd = [round(v*100) for v in plan['cores']['grand']]
    bottom = upstairs-25
    # The underside bears into the south, east and north walls. The upper edge
    # stops at the floor-plan boundary for the future upstairs gallery.
    limits = (bx,by-20,bx+bw,by+bd)
    opening = (sx,sy,sx+sw,sy+sd)
    assert bx < sx < sx+sw < bx+bw and by < sy < sy+sd < by+bd
    nodes,polygons = solid_faces(
        [(limits[0],limits[1],bottom,limits[2],limits[3],upstairs)],
        [(opening[0],opening[1],bottom,opening[2],opening[3],upstairs)])
    component('Grand stair bridge slab and plaster soffit',nodes,polygons,['Concrete','Plaster'],.22,
              soffit_finish=True)
    return 'SM_Mansion_FrontHallCeiling',dict(footprint=limits,opening=opening,bottom=bottom,top=upstairs)


builders = {'floor':slab,'south':south,'window':south,'north':north_wall,'ceiling':ceiling}
name,data = side_wall(args.stage) if args.stage in ('east','west') else builders[args.stage]()
bpy.ops.object.select_all(action='SELECT')
obj, = bpy.context.selected_objects
obj.name = name
bpy.ops.export_scene.fbx(filepath=str(args.output/f'{name}.fbx'),use_selection=True,
                         axis_forward='-Y',axis_up='Z',object_types={'MESH'},bake_anim=False,
                         mesh_smooth_type='FACE')
data.update(name=name,origin=origin)
record = 'south' if args.stage == 'window' else args.stage
(args.output/f'{record}.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
