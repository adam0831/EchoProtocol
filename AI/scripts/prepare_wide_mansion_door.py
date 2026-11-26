"""Separate the native Poly Haven double door into its frame, leaves and transom panes."""
from collections import defaultdict
import json
from pathlib import Path
import struct
import sys
import bpy

source,out=map(Path,sys.argv[sys.argv.index('--')+1:])
scene=json.loads(source.read_text(encoding='utf-8'))
raw=(source.parent/scene['buffers'][0]['uri']).read_bytes()
out.mkdir(exist_ok=True,parents=True)


def read(index):
    entry=scene['accessors'][index]
    view=scene['bufferViews'][entry['bufferView']]
    fmt={'VEC2':'ff','VEC3':'fff','SCALAR':{5121:'B',5123:'H',5125:'I'}.get(entry['componentType'])}[entry['type']]
    start=view.get('byteOffset',0)+entry.get('byteOffset',0)
    stride=view.get('byteStride',struct.calcsize('<'+fmt))
    return [struct.unpack_from('<'+fmt,raw,start+i*stride) for i in range(entry['count'])]


node=next(n for n in scene['nodes'] if n['name']=='door_centered_large_01')
groups=defaultdict(list)
for primitive in scene['meshes'][node['mesh']]['primitives']:
    material=scene['materials'][primitive['material']]['name']
    pos=[tuple(v*100 for v in p) for p in read(primitive['attributes']['POSITION'])]
    uv=read(primitive['attributes']['TEXCOORD_0'])
    indices=[i[0] for i in read(primitive['indices'])]
    faces=[indices[i:i+3] for i in range(0,len(indices),3)]
    if material.endswith('_glass'):
        groups['Glass'] += [(face,pos,uv,'Glass') for face in faces]
        continue
    coord=[tuple(round(x,2) for x in p) for p in pos]
    neighbours=defaultdict(set)
    for a,b,c in ([coord[i] for i in f] for f in faces):
        neighbours[a].update((b,c))
        neighbours[b].update((a,c))
        neighbours[c].update((a,b))
    pending=set(neighbours)
    category={}
    while pending:
        island={pending.pop()}
        work=list(island)
        while work:
            for p in neighbours[work.pop()] & pending:
                pending.remove(p)
                island.add(p)
                work.append(p)
        low,high=(tuple(op(axis) for axis in zip(*island)) for op in (min,max))
        leaf=148<high[0]-low[0]<152 and 208<high[1]-low[1]<212
        hardware=80<low[1] and high[1]<120 and high[0]-low[0]<25
        kind='Leaf' if leaf else 'Hardware' if hardware else 'Frame'
        for p in island:
            category[p]=kind
    for face in faces:
        kind=category[coord[face[0]]]
        shades='Oak' if kind=='Leaf' else 'Metal'
        group=kind
        if kind in ('Leaf','Hardware'):
            xs=[pos[i][0] for i in face]
            assert max(xs)<=-149.99 or min(xs)>=-150.01,(kind,xs)
            group='Left' if sum(xs)/3<-150 else 'Right'
        groups[group].append((face,pos,uv,shades))

assert set(groups)=={'Left','Right','Frame','Glass'}
groups['Frame'].extend(groups.pop('Glass'))
for label,faces in groups.items():
    name=f'SM_Mansion_WideDoor{label}'
    hinge={'Left':-75,'Right':75}.get(label,0)
    material_names=sorted({shade for _,_,_,shade in faces})
    verts,polys,uvs=[],[],[]
    slot=[]
    for face,pos,uv,shade in faces:
        polys.append(tuple(range(len(verts),len(verts)+3)))
        slot.append(material_names.index(shade))
        for index in face:
            x,z,depth=pos[index]
            verts.append(((x+150-hinge)/100,-(depth+16)/100,z/100))
            u,v=uv[index]
            uvs.append((u,1-v))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],polys)
    for mat in material_names:
        mesh.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    layer=mesh.uv_layers.new(name='Original Poly Haven UV')
    for poly,index in zip(mesh.polygons,slot):
        poly.material_index=index
        for loop in poly.loop_indices:
            layer.data[loop].uv=uvs[mesh.loops[loop].vertex_index]
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(out/f'{name}.fbx'),use_selection=True,axis_forward='-Y',
                             axis_up='Z',object_types={'MESH'},bake_anim=False)
