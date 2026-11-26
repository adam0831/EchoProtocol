"""Model the native-scale sample and extract unscaled provider door geometry."""
import bpy
import bmesh
from itertools import pairwise, product
import json
import math
from pathlib import Path
import struct
import sys
from mathutils import Vector

stage = Path(sys.argv[sys.argv.index('--')+1])
output = stage/'meshes'
output.mkdir(exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system = 'METRIC'
bpy.context.scene.unit_settings.scale_length = 1
objects = []
receipt = []


def convert(point):
    x, y, z = point
    return (x/100, -y/100, z/100)


def make_mesh(name, points, faces, material, bevel=0, origin=(0,0,0), uvs=None, tags=()):
    mesh = bpy.data.meshes.new(name)
    local_points = [[c-o for c,o in zip(point,origin)] for point in points]
    mesh.from_pydata([convert(p) for p in local_points], [], [face[::-1] for face in faces])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mat = bpy.data.materials.get(material) or bpy.data.materials.new(material)
    mesh.materials.append(mat)
    if uvs is None:
        data = bmesh.new()
        data.from_mesh(mesh)
        bmesh.ops.remove_doubles(data, verts=list(data.verts), dist=0.00001)
        bmesh.ops.recalc_face_normals(data, faces=list(data.faces))
        bmesh.ops.dissolve_limit(data, angle_limit=0.0001, verts=list(data.verts), edges=list(data.edges))
        assert all(e.is_manifold for e in data.edges), name
        data.to_mesh(mesh)
        data.free()
    bpy.context.view_layer.objects.active = obj
    if bevel:
        modifier = obj.modifiers.new('Soft manufactured edge', 'BEVEL')
        modifier.width = bevel/100
        modifier.segments = 3
        modifier.limit_method = 'ANGLE'
        modifier.angle_limit = 0.5
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    layer = obj.data.uv_layers.new(name='Surface in metres')
    for face in obj.data.polygons:
        normal_axis = max(range(3),key=lambda i:abs(face.normal[i]))
        axes = [i for i in range(3) if i != normal_axis]
        for loop in face.loop_indices:
            vertex = obj.data.loops[loop].vertex_index
            p = obj.data.vertices[vertex].co
            layer.data[loop].uv = uvs[vertex] if uvs is not None else (p[axes[0]], p[axes[1]])
    obj.location = convert(origin)
    objects.append(obj)
    receipt.append({'name':name,'origin_cm':origin,'material':material,'tags':list(tags),
                    'triangles':sum(len(p.vertices)-2 for p in obj.data.polygons)})
    return obj


def box_points(bounds):
    x,y,z,u,v,w = bounds
    return [(x,y,z),(u,y,z),(u,v,z),(x,v,z),(x,y,w),(u,y,w),(u,v,w),(x,v,w)]


BOX_FACES = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]


def volume(name, parts, material, bevel=.25, origin=(0,0,0), tags=()):
    axes = [sorted({b[i] for b in parts} | {b[i+3] for b in parts}) for i in range(3)]
    cells = {}
    for indices in product(*(range(len(axis)-1) for axis in axes)):
        lo = [a[i] for a,i in zip(axes,indices)]
        hi = [a[i+1] for a,i in zip(axes,indices)]
        if any(all(b[i] <= lo[i] and hi[i] <= b[i+3] for i in range(3)) for b in parts):
            cells[indices] = box_points((*lo,*hi))
    points, faces = [], []
    for cell, corners in cells.items():
        for face, offset in zip(BOX_FACES,((0,0,-1),(0,0,1),(0,-1,0),(1,0,0),(0,1,0),(-1,0,0))):
            neighbor = tuple(a+b for a,b in zip(cell,offset))
            if neighbor not in cells:
                faces.append(tuple(range(len(points),len(points)+4)))
                points.extend(corners[i] for i in face)
    return make_mesh(name, points, faces, material, bevel, origin, tags=tags)


def slab(name, bounds, material):
    a,b,c,*_ = bounds
    return volume(name,[bounds],material,.35,(round(a/10)*10,round(b/10)*10,round(c/10)*10),('Slab',))


volume('SM_Pilot_ExteriorWall',[
    (-35,0,-365,0,715,720),
    (-35,680,-365,900,715,720),
    (860,0,-365,900,715,720),
    (-35,-35,-365,80,0,720),(280,-35,-365,900,0,720),
    (80,-35,-365,280,0,40),(80,-35,260,280,0,720),
],'Plaster',.15,(0,0,-360),('ExteriorWall',))

for code, floor, ceiling in [('B1',-360,0),('G',0,380),('U',380,740)]:
    slabs = [(-20,-20,floor-25,400,700,floor),(400,380,floor-25,890,700,floor)]
    if floor == -360:
        slabs.append((400,-20,floor-25,890,380,floor))
    volume(f'SM_Pilot_{code}_Deck',slabs,'Oak' if floor>0 else 'Stone',.18,(0,0,floor),('Slab',))
    bottom, top = floor-5, ceiling-20
    if floor == 0:
        volume('SM_Pilot_G_Partition',[
            (-2,380,bottom,120,400,top),(220,380,bottom,400,400,top),(120,380,220,220,400,top)
        ],'Plaster',.12,(0,380,floor),('InteriorWall',))
        volume('SM_Pilot_G_Skirting',[
            (0,377,0,120,381,8),(220,377,0,397,381,8),(-1,4,0,3,377,8),
            (3,0,0,80,3,8),(280,0,0,395,3,8)
        ],'Oak',.15,(0,0,0),('Trim',))
    # North walkway edges above the open stairwell.
    if floor >= 0:
        volume(f'SM_Pilot_{code}_LandingParapet',[(400,380,floor-1,860,394,floor+105)],
               'Plaster',.45,(400,380,floor),('Guard',))

slab('SM_Pilot_RoofDeck',(-20,-20,715,890,700,740),'Concrete')
volume('SM_Pilot_RoofParapet',[
    (-20,-20,735,890,0,845),(-20,680,735,890,700,845),(-20,0,735,0,680,845),
    (870,0,735,890,680,845)
],'Concrete',.5,(0,0,740),('Guard',))
slab('SM_Pilot_TerraceSlab',(-240,-710,-26,860,-20,-1),'Concrete')
volume('SM_Pilot_TerraceRetainingFoundation',[
    (-245,-715,-385,865,-35,-185),
    (-240,-710,-188,860,-35,-23),
],'Concrete',.35,(-240,-710,-380),('Foundation',))
volume('SM_Pilot_TerraceParapet',[
    (-240,-710,-6,860,-690,104),(-240,-690,-6,-220,-20,104)
],'Concrete',.4,(-240,-710,0),('Guard',))


def stair(code, level, rise, steps):
    half = rise/2
    n = steps//2
    increment = rise/steps
    run = 300
    going = run/(n-1)
    for index,(x,dir,y,z) in enumerate(((400,1,38,level),(700,-1,211,level+half)),1):
        section = [(0,0),(0,increment)]
        for tread in range(1,n):
            section += [(tread*going,tread*increment)]
            if tread<n-1:
                section += [(tread*going,(tread+1)*increment)]
        section += [(run,half-25),(0,-25)]
        points = [(x+u*dir,y+lane,z+h) for lane in (0,150) for u,h in section]
        count=len(section)
        faces = [tuple(range(count)), tuple(range(count,2*count))]
        faces += [(a,b,b+count,a+count) for a,b in pairwise([*range(count),0])]
        make_mesh(f'SM_Pilot_{code}_Flight_{index}',points,faces,'Oak',.35,(x,round(y/10)*10,level),tags=('Flight',code))
        # Vertical metal posts and continuous oak rail guard both open sides.
        posts=[]
        for edge in (y+4,y+146):
            for post in range(30):
                distance = 5+post*10
                world_x = x+dir*distance
                foot = z+min(math.floor(distance/going)+1,n-1)*increment-1
                head = z+increment+(half-2*increment)*distance/run+101.5
                width = 1.65 if post%3==0 else .85
                posts.append((world_x-width,edge-width,foot,world_x+width,edge+width,head))
            joists = [x+dir*distance for distance in (0,run)]
            low = z+increment+99
            high = z+half-increment+99
            corners = [(joists[0],edge-2,low),(joists[1],edge-2,high),(joists[1],edge+2,high),(joists[0],edge+2,low)]
            points2=corners+[(a,b,c+5) for a,b,c in corners]
            make_mesh(f'SM_Pilot_{code}_Rail_{index}_{round(edge)}',points2,BOX_FACES,'Oak',.35,
                      (x,round(y/10)*10,level),tags=('Guard',))
        volume(f'SM_Pilot_{code}_Posts_{index}',posts,'Metal',.2,(x,round(y/10)*10,level),('Guard',))
    slab(f'SM_Pilot_{code}_TurnLanding',(699,37,level+half-25,870,362,level+half),'Oak')
    volume(f'SM_Pilot_{code}_LandingGuard',[(700,32,level+half-1,862,40,level+half+105),
                                            (700,359,level+half-1,862,367,level+half+105)],
           'Plaster',.25,(700,30,level),('Guard',))


stair('Lower',-360,360,20)
stair('Upper',0,380,22)

provider = stage/'facade'
gltf = json.loads((provider/'Facade.gltf').read_text())
raw = (provider/gltf['buffers'][0]['uri']).read_bytes()


def read_accessor(index):
    entry=gltf['accessors'][index]
    view=gltf['bufferViews'][entry['bufferView']]
    fmt={'VEC2':'ff','VEC3':'fff','SCALAR':{5121:'B',5123:'H',5125:'I'}.get(entry['componentType'])}[entry['type']]
    start=view.get('byteOffset',0)+entry.get('byteOffset',0)
    stride=view.get('byteStride',struct.calcsize('<'+fmt))
    return [struct.unpack_from('<'+fmt,raw,start+stride*i) for i in range(entry['count'])]


door = next(node for node in gltf['nodes'] if node['name']=='door_centered_small_02')
data = gltf['meshes'][door['mesh']]['primitives'][0]
positions = read_accessor(data['attributes']['POSITION'])
coords = [tuple(round(x*100,2) for x in p) for p in positions]
uvs = [(u,1-v) for u,v in read_accessor(data['attributes']['TEXCOORD_0'])]
indices = [i[0] for i in read_accessor(data['indices'])]
faces = [indices[i:i+3] for i in range(0,len(indices),3)]
neighbours = {p:set() for p in coords}
for a,b,c in ([coords[i] for i in f] for f in faces):
    neighbours[a].update((b,c))
    neighbours[b].update((a,c))
    neighbours[c].update((a,b))
pending = set(neighbours)
door_groups = {'Frame':set(),'Leaf':set(),'Hardware':set()}
while pending:
    group = {pending.pop()}
    work = list(group)
    while work:
        for p in neighbours[work.pop()] & pending:
            pending.remove(p)
            group.add(p)
            work.append(p)
    width = max(p[0] for p in group)-min(p[0] for p in group)
    height = max(p[1] for p in group)-min(p[1] for p in group)
    category = 'Frame' if width>=99 else 'Leaf' if height>=200 else 'Hardware'
    door_groups[category].update(group)

for kind,group in door_groups.items():
    keep = [i for i,p in enumerate(coords) if p in group]
    translate = {old:new for new,old in enumerate(keep)}
    own_faces = [tuple(translate[i] for i in reversed(f)) for f in faces if f[0] in translate]
    points = [(170+positions[i][0]*100+150,390+positions[i][2]*100+16,positions[i][1]*100) for i in keep]
    origin = (125,391,2) if kind!='Frame' else (170,390,0)
    obj = make_mesh(f'SM_Pilot_Door{kind}',points,own_faces,'Oak' if kind=='Leaf' else 'Metal',
                    origin=origin,tags=('Provider','Door',kind),uvs=[uvs[i] for i in keep])
    receipt[-1]['source'] = 'https://polyhaven.com/a/modular_urban_apartments_facade'

for obj in objects:
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    original = obj.location.copy()
    obj.location = (0,0,0)
    bpy.ops.export_scene.fbx(filepath=str(output/f'{obj.name}.fbx'), use_selection=True, axis_forward='-Y',axis_up='Z',
                             global_scale=1.0,bake_anim=False,object_types={'MESH'},add_leaf_bones=False)
    obj.location = original

(stage/'geometry.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(f'MANSION PILOT: {len(receipt)} meshes exported')
