"""Fit closed, native-scale paving to the saved Unreal Landscape in centimetres."""

import argparse
import array
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy


parser = argparse.ArgumentParser()
parser.add_argument('stage', choices=('drive','walk','helipad'))
parser.add_argument('source', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
args.output.mkdir(parents=True,exist_ok=True)
spec = json.loads((args.source/'estate_grade.json').read_text(encoding='utf-8'))
heights = array.array('H')
with (args.source/'estate_grade.r16').open('rb') as stream:
    heights.fromfile(stream,spec['vertices']**2)
if sys.byteorder!='little':
    heights.byteswap()

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system = 'METRIC'
receipt = dict(stage=args.stage,parts=[])


def elevation(x,y):
    ox,oy = spec['origin_cm']
    step = spec['spacing_cm']
    u,v = (x-ox)/step,(y-oy)/step
    i,j = math.floor(u),math.floor(v)
    f,g = u-i,v-j
    row = spec['vertices']
    a,b,c,d = (heights[k] for k in (j*row+i,j*row+i+1,(j+1)*row+i,(j+1)*row+i+1))
    height = a*(1-f)*(1-g)+b*f*(1-g)+c*(1-f)*g+d*f*g
    return (height-32768)*spec['z_scale']/128


def axis(start,end,spacing,extra=()):
    count = math.ceil((end-start)/spacing)
    return sorted({*([start+(end-start)*i/count for i in range(count+1)]),*extra})


def rect(limits):
    west,south,east,north = limits
    return lambda x,y:west<x<east and south<y<north


def finish(name,vertices,tiles,origin,depth,bevel,probes,category):
    """Extrude the shaped top along its boundary, sharing vertices at each seam."""
    size = len(vertices)
    faces = [tuple(indices) for indices,_ in tiles]
    slots = [material for _,material in tiles]
    faces += [tuple(i+size for i in reversed(indices)) for indices,_ in tiles]
    slots += [0]*len(tiles)
    uses = {}
    for polygon,_ in tiles:
        for a,b in zip(polygon,polygon[1:]+polygon[:1]):
            key = tuple(sorted((a,b)))
            if key in uses:
                uses[key] = None
            else:
                uses[key] = (a,b)
    for edge in uses.values():
        if edge:
            a,b = edge
            faces.append((b,a,a+size,b+size))
            slots.append(0)
    ox,oy,oz = origin
    points = vertices+[(x,y,z-depth) for x,y,z in vertices]
    data = bpy.data.meshes.new(name)
    data.from_pydata([((x-ox)/100,-(y-oy)/100,(z-oz)/100) for x,y,z in points],[],faces)
    obj = bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    used = sorted(set(slots))
    for i in used:
        mat = bpy.data.materials.get(f'Surface_{i}') or bpy.data.materials.new(f'Surface_{i}')
        data.materials.append(mat)
    for i,p in enumerate(data.polygons):
        p.material_index = used.index(slots[i])
    mesh = bmesh.new()
    mesh.from_mesh(data)
    assert all(e.is_manifold for e in mesh.edges),name
    bmesh.ops.recalc_face_normals(mesh,faces=list(mesh.faces))
    mesh.to_mesh(data)
    mesh.free()
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new('Paving arris','BEVEL')
    modifier.width = bevel/100
    modifier.segments = 2
    modifier.limit_method = 'ANGLE'
    modifier.angle_limit = .88
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    uvmap = data.uv_layers.new(name='Metres')
    for polygon in data.polygons:
        normal = polygon.normal
        uvaxes = (0,1) if abs(normal.z)>.75 else ((1,2) if abs(normal.x)>abs(normal.y) else (0,2))
        for corner in polygon.loop_indices:
            p = data.vertices[data.loops[corner].vertex_index].co
            uvmap.data[corner].uv = (p[uvaxes[0]],p[uvaxes[1]])
    bpy.ops.export_scene.fbx(filepath=str(args.output/f'{name}.fbx'),use_selection=True,
                             axis_forward='-Y',axis_up='Z',object_types={'MESH'},bake_anim=False,
                             mesh_smooth_type='FACE')
    receipts = [[round(x,3),round(y,3),round(z,4)] for x,y,z in probes]
    receipt['parts'].append(dict(name=name,origin=origin,depth=depth,category=category,probes=receipts))


def grid(name,areas,origin,depth,category,raise_top=2.0,holes=(),marks=(),bevel=.32,spacing=35,joint=0):
    include = [rect(box) for box in areas]
    omit = [rect(box) for box in holes]
    marked = [rect(box) for box in marks]
    xs = sorted({p for box in (*areas,*holes,*marks) for p in (box[0],box[2])})
    ys = sorted({p for box in (*areas,*holes,*marks) for p in (box[1],box[3])})
    joints_x = list(range(xs[0]+joint,xs[-1],joint)) if joint else []
    joints_y = list(range(ys[0]+joint,ys[-1],joint)) if joint else []
    xs = sorted({*xs,*[line+offset for line in joints_x for offset in (-.65,0,.65)]})
    ys = sorted({*ys,*[line+offset for line in joints_y for offset in (-.65,0,.65)]})
    xs = sorted({x for a,b in zip(xs,xs[1:]) for x in axis(a,b,spacing)})
    ys = sorted({y for a,b in zip(ys,ys[1:]) for y in axis(a,b,spacing)})
    offset = raise_top if callable(raise_top) else lambda x,y:raise_top
    def top(x,y):
        distance = min((abs(x-value) for value in joints_x),default=100.)
        distance = min(distance,min((abs(y-value) for value in joints_y),default=100.))
        return elevation(x,y)+offset(x,y)-.34*max(0,1-distance/.65)
    vertices,tiles,probes,indices = [],[],[],{}
    for j,(b,d) in enumerate(zip(ys,ys[1:])):
        for i,(a,c) in enumerate(zip(xs,xs[1:])):
            x,y = (a+c)*.5,(b+d)*.5
            if not any(f(x,y) for f in include) or any(f(x,y) for f in omit):
                continue
            face = []
            for u,v in ((a,b),(c,b),(c,d),(a,d)):
                if (u,v) not in indices:
                    indices[u,v] = len(vertices)
                    vertices.append((u,v,top(u,v)))
                face.append(indices[u,v])
            # Export the exact support height used by the triangle seam.
            if j%3==1 and (i%3==1 or len(xs)<=5):
                probes.append((x,y,(vertices[face[0]][2]+vertices[face[2]][2])*.5))
            tiles.append((tuple(face),int(any(f(x,y) for f in marked))))
    finish(name,vertices,tiles,origin,depth,bevel,probes,category)


def strip(name,centres,width,category):
    """Miter a ground-fitting path between surveyed route points."""
    sides = []
    for a,b in zip(centres,centres[1:]):
        dx,dy = b[0]-a[0],b[1]-a[1]
        length = math.hypot(dx,dy)
        sides.append((-dy/length,dx/length))
    offsets = [sides[0]]
    for a,b in zip(sides,sides[1:]):
        factor = 1+sum(x*y for x,y in zip(a,b))
        offsets.append(tuple((x+y)/factor for x,y in zip(a,b)))
    offsets.append(sides[-1])
    stations = []
    for i,(a,b) in enumerate(zip(centres,centres[1:])):
        for t in axis(0,1,28/math.dist(a,b))[:-1]:
            xy = tuple(a[k]+(b[k]-a[k])*t for k in (0,1))
            directions = tuple(offsets[i][k]+(offsets[i+1][k]-offsets[i][k])*t for k in (0,1))
            stations.append((xy,directions))
    stations.append((centres[-1],offsets[-1]))
    vertices,tiles,probes = [],[],[]
    width_divisions = 6
    for (x,y),(dx,dy) in stations:
        for j in range(width_divisions+1):
            side = width*(j/width_divisions-.5)
            a,b = x+dx*side,y+dy*side
            vertices.append((a,b,elevation(a,b)+2.15))
    for i in range(len(stations)-1):
        for j in range(width_divisions):
            a = i*(width_divisions+1)+j
            b = a+width_divisions+1
            tiles.append(((a,b,b+1,a+1),0))
            if i%4==0 and j in (1,4):
                probes.append(tuple((vertices[a][k]+vertices[b+1][k])*.5 for k in range(3)))
    origin = [round(centres[0][0]/10)*10,round(centres[0][1]/10)*10,0]
    finish(name,vertices,tiles,origin,19,.28,probes,category)


if args.stage=='drive':
    grid('SM_Mansion_DrivePaving',[(700,-3950,1300,-800)],(700,-3950,0),22,'asphalt',raise_top=2.1)
    grid('SM_Mansion_ForecourtPaving',[(100,-800,2200,0)],(100,-800,0),24,'court',raise_top=2.16)
    for name,x in [('West',680),('East',1300)]:
        def curb_height(_,y):
            return 2.15+15*max(0,min(1,(y+3630)/120,(-875-y)/105))
        grid('SM_Mansion_'+name+'DriveCurb',[(x,-3630,x+20,-875)],(x,-3630,0),27,'curb',
             raise_top=curb_height,bevel=1.15,spacing=23)
elif args.stage=='walk':
    grid('SM_Mansion_GardenTerrace',[(400,2800,2900,3500)],(400,2800,0),24,'terrace',joint=175)
    strip('SM_Mansion_PoolGardenPath',[(-1950,3130),(-1710,3130),(-90,3130),(160,3110),(400,3110)],160,'gravel')
    strip('SM_Mansion_HelipadFootpath',[(2670,3500),(2670,3590),(3000,3700),(3450,3900),
                                       (3900,4200),(4050,4400),(4170,4400)],150,'gravel')
    strip('SM_Mansion_ServiceFootpath',[(3922,1150),(4320,1140),(4610,1055),(4850,1020),(5110,993),
                                       (5360,1190),(5640,1475)],126,'gravel')
    pool = (-1600,3300,-200,3800)
    grid('SM_Mansion_PoolDeck',[(-1710,3210,-90,3920)],(-1710,3210,0),22,'terrace',holes=(pool,),joint=140)
    grid('SM_Mansion_PoolCoping',[pool],(-1600,3300,0),24,'coping',
         raise_top=5.0,holes=((-1570,3330,-230,3770),),bevel=.65,spacing=18)
elif args.stage=='helipad':
    pad = (4200,3800,6000,5600)
    marking = ((4975,4510,5025,4890),(5175,4510,5225,4890),(5025,4668,5175,4732))
    grid('SM_Mansion_HelipadDeck',[pad],(4200,3800,0),24,'helipad',marks=marking,spacing=30)
    grid('SM_Mansion_HelipadEdge',[(4170,3770,6030,5630)],(4170,3770,0),21,'edge',
         raise_top=1.82,holes=(pad,),bevel=.50,spacing=27)

(args.output/f'{args.stage}.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
