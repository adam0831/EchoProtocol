"""Model the first native-size, scanned-material entrance structure."""

import argparse
import json
from pathlib import Path
import sys

import bmesh
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from mansion_solid_faces import solid_faces


parser = argparse.ArgumentParser()
parser.add_argument('stage', choices=('floor','north','east','south','west','ceiling','studyfloor','studynorth','studysouth','studywest','studyceiling'))
parser.add_argument('plan', type=Path)
parser.add_argument('output', type=Path)
parser.add_argument('--fit-study-window-pair', action='store_true')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
args.output.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system = 'METRIC'

plan = json.loads(args.plan.read_text(encoding='utf-8'))
ground = plan['rooms']['G']
room = next(row for row in ground['rooms'] if row[0] == 'PUBLIC')
assert room[2:6] == [0, 10, 24, 3] and ground['z'] == 0
x0, y0, x1, y1 = 0, 1000, 2400, 1300
upstairs = round(plan['rooms']['F1']['z']*100)
origin = (x0, y0, 0)
materials = {name:bpy.data.materials.new(name) for name in ('Marble','Concrete','Plaster','Oak')}


def component(name, positions, faces, finish, bevel, floor_finish=False, soffit_finish=False, exterior_side='south'):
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
                axis = 0 if exterior_side == 'west' else 1
                facing = -1 if exterior_side == 'west' else 1
                center = sum(mesh.vertices[i].co[axis] for i in face.vertices)/len(face.vertices)
                face.material_index = 0 if center*facing > .15 else 1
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

order = ['floor','north','east','south','west']
active = [args.stage[5:]] if args.stage.startswith('study') else order[:] if args.stage == 'ceiling' else order[:order.index(args.stage)+1]
pieces, cuts, openings = [], [], []
if args.stage.startswith('study'):
    study, = [row for row in ground['rooms'] if row[0] == 'STUDY']
    assert study[2:6] == [0, 0, 6, 7]
    assert ['FOY', 'STUDY', 'W', 4, 1, 'swing'] in ground['doors']
    origin = (0, 0, 0)
    if args.stage == 'studyfloor':
        # The hidden footing follows the front hall's 2.22 cm setback below the paving.
        # Inside, the finished oak still meets the hall at X590 and Z0.
        pieces = [(-25,-35,-25,590,0,-2.22),(-25,0,-25,590,710,0)]
        name = 'SM_Mansion_StudySlab'
    elif args.stage == 'studynorth':
        # This shared powder-room/coat-room partition is built only once.
        pieces = [(-25,690,-5,590,710,upstairs),
                  (589,694,-4,592,706,upstairs-2)]
        name = 'SM_Mansion_StudyNorth'
    elif args.stage == 'studysouth':
        window, = [row for row in ground['windows'] if row[:2] == ['STUDY','S']]
        center, width = round(window[2]*100), round(window[3]*100)
        assert (center,width) == (270,240)
        low, high = center-width//2, center+width//2
        pieces = [(-25,-35,-8,600,0,upstairs+5),
                  (599,-29,-4,602,-7,upstairs+3)]
        spans = [(low,center-30),(center+30,high)] if args.fit_study_window_pair else [(low,high)]
        cuts = [(a,-36,60,b,1,280) for a,b in spans]
        openings = [[a,b,60,280] for a,b in spans]
        name = 'SM_Mansion_StudySouth'
    elif args.stage == 'studywest':
        window, = [row for row in ground['windows'] if row[:2] == ['STUDY','W']]
        center, width = round(window[2]*100), round(window[3]*100)
        assert (center,width) == (390,260)
        low, high = center-width//2, center+width//2
        pieces = [(-25,0,-5,10,690,upstairs+5),
                  (-20,-2,-4,4,1,upstairs+3),
                  (-20,689,-4,4,692,upstairs-2)]
        # The trim projects past the fitted jamb. Keep a 10 cm bearing at both outer sides.
        spans = [(low+10,center-30),(center+30,high-10)] if args.fit_study_window_pair else [(low,high)]
        cuts = [(-26,a,60,11,b,280) for a,b in spans]
        openings = [[a,b,60,280] for a,b in spans]
        name = 'SM_Mansion_StudyWest'
    else:
        # Bear into the shared east wall to its centerline without projecting into the hall.
        pieces = [(-25,-35,upstairs-25,600,710,upstairs)]
        name = 'SM_Mansion_StudyCeiling'
elif args.stage == 'ceiling':
    # Native 25 cm upper floor slab. It bears into all four walls and meets the hall bridge at Y1000.
    pieces = [(-25,1000,upstairs-25,2410,1310,upstairs)]
    name = 'SM_Mansion_GuestGalleryCeiling'
elif args.stage == 'floor':
    # Match the existing hall edge exactly. No coplanar slab overlap.
    pieces = [(-35,990,-25,2410,1310,0)]
    cuts = [(590,990,-25,1610,1010,0)]
    name = 'SM_Mansion_GuestGallerySlab'
else:
    if 'north' in active:
        pieces.append((-25,1290,-5,2410,1310,380))
    if 'east' in active:
        pieces.append((2390,990,-5,2410,1310,380))
    if 'south' in active:
        pieces += [(-25,990,-5,610,1010,380),(1590,990,-5,2410,1010,380),
                   (605,991,-5,615,999,380),(1585,991,-5,1595,999,380)]
    if 'west' in active:
        pieces.append((-25,990,-5,10,1310,380))
    for row in ground['doors']:
        if row[0] != 'PUBLIC':
            continue
        _,destination,side,center,width,kind = row
        wall = {'N':'north','E':'east','S':'south','W':'west'}[side]
        if wall not in active:
            continue
        low, high = round(center*100-width*50,1), round(center*100+width*50,1)
        opening = dict(side=side,low=low,high=high,top=220,destination=destination)
        openings.append(opening)
        if side in ('N','S'):
            axis = 1300 if side == 'N' else 1000
            cuts.append((low,axis-20,-5,high,axis+20,220))
        else:
            cuts.append((2380,low,-5,2420,high,220))
    name = 'SM_Mansion_GuestGalleryWalls'
nodes, polygons = solid_faces(pieces,cuts)
component('Mansion fitted structural assembly',nodes,polygons,
          ['Concrete','Plaster'] if args.stage in ('ceiling','studyceiling') else
          ['Concrete','Marble'] if args.stage == 'floor' else
          ['Concrete','Oak'] if args.stage == 'studyfloor' else
          ['Concrete','Plaster'] if args.stage in ('studysouth','studywest') else ['Plaster'],
          .12 if args.stage in ('floor','studyfloor') else .2,
          floor_finish=args.stage in ('floor','studyfloor'),soffit_finish=args.stage in ('ceiling','studyceiling'),
          exterior_side='west' if args.stage=='studywest' else 'south')
bpy.ops.object.select_all(action='SELECT')
obj, = bpy.context.selected_objects
obj.name = name
bpy.ops.export_scene.fbx(filepath=str(args.output/f'{name}.fbx'),use_selection=True,
                         axis_forward='-Y',axis_up='Z',object_types={'MESH'},bake_anim=False,
                         mesh_smooth_type='FACE')
data = dict(name=name,origin=origin,active=active,pieces=pieces,cuts=cuts,openings=openings)
(args.output/f'{args.stage}.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
