import json,sys,math
from pathlib import Path
from itertools import product
import bpy,bmesh
OUT=Path(sys.argv[sys.argv.index('--')+1]);OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system='METRIC'
origin=(0,0,0)
materials={n:bpy.data.materials.new(n) for n in ('Oak','Plaster','Concrete','Metal')}
records=[]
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
                face.material_index = int(face.normal.z > .99)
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



def make(name,pieces,cuts=(),finish=('Plaster',),top=False,soffit=False):
    bpy.ops.object.select_all(action='DESELECT')
    points,faces=solid_faces(pieces,cuts)
    obj=component(name,points,faces,list(finish),.15,floor_finish=top,soffit_finish=soffit)
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',object_types={'MESH'},bake_anim=False,mesh_smooth_type='FACE')
    records.append(dict(name=name,pieces=pieces,cuts=cuts,materials=list(finish),origin=[0,0,0]))
    bpy.data.objects.remove(obj,do_unlink=True)

# Replacement bridge: native source stairs need a 3.4 m opening and a north-facing exit.
make('SM_Mansion_UpperBridge',[(1200,-20,355,1600,1000,380)],[(1230,310,355,1570,850,380)],('Concrete','Plaster'),soffit=True)
# Independent 25 cm family-room slab, continuous against the existing gallery slab edge Y1310.
make('SM_Mansion_UpperLoungeFloor',[(1885,1310,355,2415,2315,380)],finish=('Concrete','Oak'),top=True)
# Floor-bearing columns underneath the new room; native 30 cm structure, with separate foundation below.
make('SM_Mansion_UpperLoungeSupport',[(x-15,y-15,-5,x+15,y+15,355) for x in (1900,2400) for y in (1450,1800,2300)],finish=('Concrete',))
make('SM_Mansion_UpperLoungeFoundation',[(1885,1310,-25,2415,2315,0)],finish=('Concrete',))
# Shared gallery north wall includes the family-room doorway; unfinished bedroom connections stay closed.
pieces=[(-25,990,375,2415,1010,705),(-25,1290,375,2415,1310,705),(-25,990,375,10,1310,705),(2385,990,375,2415,1310,705),
        (1885,1290,375,1915,2315,705),(2385,1290,375,2415,2315,705),(1885,2285,375,2415,2315,705)]
cuts=[(1337.5,980,375,1482.5,1020,605),(2030,1280,375,2170,1320,600),
      (-40,1050,440,20,1250,660),(2370,1500,440,2430,1700,660),(2370,1950,440,2430,2150,660),(2050,2270,440,2250,2330,660)]
# Upper bridge's outer walls; stair-facing void stays open behind a fitted guard.
pieces += [(1590,0,375,1610,990,705),(1190,-20,375,1610,15,705)]
cuts += [(1300,-30,440,1500,30,660)]
make('SM_Mansion_UpperWalls',pieces,cuts)
# Exactly 3 m ceiling height; no extra thin textured surface over the solid ceiling.
make('SM_Mansion_UpperCeiling',[(-25,990,680,2415,1310,705),(1885,1310,680,2415,2315,705),(1190,-20,680,1610,990,705)],finish=('Concrete','Plaster'),soffit=True)
# Solid 105 cm parapets and oak coping make the upper open edges safe.
guards=[(1195,15,375,1205,990,485),(1225,310,375,1235,850,485),(1565,310,375,1575,850,485),(1230,305,375,1570,315,485),
        (1230,845,375,1400,855,485),
        (1233,375,185,1567,385,295)]
make('SM_Mansion_UpperGuards',guards,finish=('Plaster',))
make('SM_Mansion_UpperCoping',[(a-1,b-1,f-2,d+1,e+1,f+1) for a,b,c,d,e,f in guards],finish=('Oak',))
(OUT/'structure.json').write_text(json.dumps(records,indent=2))
