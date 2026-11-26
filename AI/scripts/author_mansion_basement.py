"""Author the Option C basement structure at the dimensions in the checked plan."""
import bmesh
import bpy
from itertools import product
import json
from pathlib import Path
import sys

plan_path, output = map(Path, sys.argv[sys.argv.index('--')+1:])
plan = json.loads(plan_path.read_text(encoding='utf-8'))
output.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.context.scene.unit_settings.system = 'METRIC'
z = plan['basement_finish_z_cm']
t = plan['slab_thickness_cm']
w = plan['wall_thickness_cm']
outline = plan['inside_wall_outline_cm']
x0, y0 = outline[0]
x1, _ = outline[1]
_, y1 = outline[2]
lx, ly, ux, uy = plan['intentional_cutouts']['lightwell_cm']
drain = plan['intentional_cutouts']['drain_entry']
dl, dh = drain['clear_y_cm']
assert uy==y1 and drain['wall_x_cm']==x1
receipt = {}


def footprint(offset, bottom, top):
    return [
        (x0-offset,y0-offset,bottom,x1+offset,ly+offset,top),
        (x0-offset,ly+offset,bottom,lx+offset,y1+offset,top),
        (ux-offset,ly+offset,bottom,x1+offset,y1+offset,top),
    ]


def solid(name, pieces, origin, cuts=(), bevel=.22, grade=None):
    axes=[sorted({part[i] for part in [*pieces,*cuts]} |
                 {part[i+3] for part in [*pieces,*cuts]}) for i in range(3)]

    def contained(lo, hi, part):
        return all(part[i]<=lo[i] and hi[i]<=part[i+3] for i in range(3))

    cells={}
    for key in product(*(range(len(axis)-1) for axis in axes)):
        lo=[xs[j] for xs,j in zip(axes,key)]
        hi=[xs[j+1] for xs,j in zip(axes,key)]
        if any(contained(lo,hi,a) for a in pieces) and not any(contained(lo,hi,a) for a in cuts):
            x,y,z0=lo
            X,Y,Z=hi
            cells[key] = [(x,y,z0),(X,y,z0),(X,Y,z0),(x,Y,z0),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
    sides=[((0,3,2,1),(0,0,-1)),((4,5,6,7),(0,0,1)),((0,1,5,4),(0,-1,0)),
           ((1,2,6,5),(1,0,0)),((2,3,7,6),(0,1,0)),((3,0,4,7),(-1,0,0))]
    points,faces=[],[]
    index_by_position={}
    for cell,corners in cells.items():
        for indices,step in sides:
            if tuple(a+b for a,b in zip(cell,step)) in cells:
                continue
            face=[]
            for i in reversed(indices):
                p=corners[i]
                if p not in index_by_position:
                    index_by_position[p]=len(points)
                    points.append(p)
                face.append(index_by_position[p])
            faces.append(face)
    assert faces, name
    ox,oy,oz=origin
    data=bpy.data.meshes.new(name)
    data.from_pydata([((x-ox)/100,-(y-oy)/100,(zz-oz+(grade(x) if grade else 0))/100)
                     for x,y,zz in points],[],faces)
    merged=bmesh.new()
    merged.from_mesh(data)
    assert all(edge.is_manifold for edge in merged.edges),(
        name,[(tuple(edge.verts[0].co),tuple(edge.verts[1].co),len(edge.link_faces))
              for edge in merged.edges if not edge.is_manifold][:12])
    bmesh.ops.recalc_face_normals(merged,faces=list(merged.faces))
    bmesh.ops.dissolve_limit(merged,angle_limit=.00001,verts=list(merged.verts),edges=list(merged.edges))
    assert all(edge.is_manifold for edge in merged.edges),(
        name,[(tuple(edge.verts[0].co),tuple(edge.verts[1].co),len(edge.link_faces))
              for edge in merged.edges if not edge.is_manifold][:12])
    merged.to_mesh(data)
    merged.free()
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    material=bpy.data.materials.get('Concrete') or bpy.data.materials.new('Concrete')
    obj.data.materials.append(material)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    modifier=obj.modifiers.new('Soft construction edges','BEVEL')
    modifier.width=bevel/100
    modifier.limit_method='ANGLE'
    modifier.segments=3
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    uv=obj.data.uv_layers.new(name='Metre UV')
    for face in obj.data.polygons:
        axis=max(range(3),key=lambda i:abs(face.normal[i]))
        u,v=(i for i in range(3) if i!=axis)
        for loop in face.loop_indices:
            p=obj.data.vertices[obj.data.loops[loop].vertex_index].co
            uv.data[loop].uv=(p[u],p[v])
    bpy.ops.export_scene.fbx(filepath=str(output/f'{name}.fbx'),use_selection=True,
                             axis_forward='-Y',axis_up='Z',object_types={'MESH'},bake_anim=False)
    receipt[name]={'origin_cm':origin,'triangles':sum(len(f.vertices)-2 for f in obj.data.polygons)}


# The slab reaches halfway into the 40 cm wall and the wall bites five cm into the slab.
solid('SM_Mansion_B1_Foundation',footprint(w//2,z-t,z),(0,400,z))
bottom,top=plan['wall_base_z_cm'],plan['wall_top_z_cm']
solid('SM_Mansion_B1_ExteriorWall',footprint(w,bottom,top),(0,400,z),[
    *footprint(0,bottom,top),
    (x1,dl,bottom,x1+w,dh,z+drain['clear_height_cm']),
])

# E3 exits onto an open concrete apron before the mapped ditch turns north.
# The buried join overlaps the original slab below the walking surface.
x_start, x_portal, x_mouth = 3640, 5110, 5300
clear_h = drain['clear_height_cm']
lining = 30
def e3_grade(x):
    return -5*max(0,x-x_start)/(x_mouth-x_start)


solid('SM_Mansion_E3_Lining',[
    (3618,dl,z-25,3620,dh,z-2),
    (3620,dl-lining,z-25,x_portal,dh+lining,z),
    (3639,dl-lining,z-3,x_portal,dl,z+clear_h+25),
    (3639,dh,z-3,x_portal,dh+lining,z+clear_h+25),
    (3639,dl,z+clear_h,x_portal,dh,z+clear_h+25),
    (x_portal,dl-lining,z-25,x_mouth,dh+70,z),
    (5090,dl-55,z-5,x_portal,dl,z+clear_h+45),
    (5090,dh,z-5,x_portal,dh+55,z+clear_h+45),
    (5090,dl,z+clear_h+25,x_portal,dh,z+clear_h+45),
],(3620,1560,z),grade=e3_grade)

solid('SM_Mansion_B1_WideDoorPartition',[
    (2390,1000,z-5,2410,1060,-20),
    (2390,1240,z-5,2410,1300,-20),
    (2390,1060,-110,2410,1240,-20),
],(2400,1150,z))

# The water-only pipe bears on a sloped strip below the bore invert.
solid('SM_Mansion_DitchPipeBedding',[
    (4780,2330,-411.5,5170,2390,-389.5),
    (4790,2320,-418,5160,2400,-401),
],(4780,2360,-390),grade=lambda x:(x-4800)*.02)

# The first E2 façade bay. The concrete landing feathers into the service path.
solid('SM_Mansion_E2_Landing',[
    (3400,1000,-25,3670,1300,0),
    (3670,1000,-25,3920,1300,0),
],(3400,1000,0),grade=lambda x:-max(x-3670,0)*8.35/250)
solid('SM_Mansion_E2_FacadeBay',[
    (3400,990,-5,3620,1010,305),
    (3400,1290,-5,3620,1310,305),
    (3580,1010,-5,3620,1060,305),
    (3580,1240,-5,3620,1290,305),
    (3580,1060,250,3620,1240,305),
    (3385,985,300,3635,1315,325),
],(3400,1000,0))

# The service stair is rotated into the 4.00 x 5.50 m core in the master drawing.
# Wide footings overlap the finished floor. The reverse flight meets a landing at ground level.
solid('SM_Mansion_B1_StairCore',[
    (2390,1300,z-5,2420,1860,105),
    (2780,1300,z-5,2810,1860,105),
    (2390,1830,z-5,2810,1860,105),
    # A shallow grade beam covers the outer half-cell at the terrain cut.
    (2340,1300,-27,2405,1910,-2),
    (2795,1300,-27,2860,1480,-2),
    (2795,1480,-27,2820,1790,-2),
    (2795,1790,-27,2860,1910,-2),
    (2405,1845,-27,2795,1910,-2),
    (2400,1300,z-5,2430,1320,5),
    (2770,1300,z-5,2800,1320,5),
    (2400,1300,-115,2800,1320,0),
],(2400,1300,z))
# The landing spans between the walls and leaves the return flight clear at the final riser.
solid('SM_Mansion_G_ServiceLanding',[(2415,1210,-25,2785,1370,0)],(2400,1210,0),bevel=.12)
solid('SM_Mansion_G_ServiceLandingGuard',[
    (2415,1210,-5,2430,1225,105),(2595,1210,-5,2785,1225,105),
    (2415,1225,-5,2430,1370,105),
    (2770,1225,-5,2785,1370,105),(2595,1355,-5,2785,1370,105),
],(2410,1210,0))
(output/'geometry.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
