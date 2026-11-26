"""Combine native Poly Haven frame jambs and cut-to-length header sections, without scaling."""
import json
import math
from pathlib import Path
import sys
import bmesh
import bpy
from mathutils import Vector

out=Path(sys.argv[sys.argv.index('--')+1])
out.mkdir(exist_ok=True,parents=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath='D:/Projects/Faultline/SourceArt/MansionPilot/meshes/SM_Pilot_DoorFrame.fbx')
source=next(o for o in bpy.context.scene.objects if o.type=='MESH')
bpy.context.view_layer.objects.active=source
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
# The provider's separate exterior sill is 2 cm high. Keep its jamb feet,
# but remove the sill island for a flush indoor passage.
bm=bmesh.new()
bm.from_mesh(source.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
pending=set(bm.verts)
removed=0
while pending:
    work=[pending.pop()]
    island=set(work)
    while work:
        for edge in work.pop().link_edges:
            for v in edge.verts:
                if v in pending:
                    pending.remove(v)
                    island.add(v)
                    work.append(v)
    if max(v.co.z for v in island)<.021 and max(v.co.x for v in island)-min(v.co.x for v in island)>.8:
        bmesh.ops.delete(bm,geom=list(island),context='VERTS')
        removed+=1
assert removed==1,removed
bm.to_mesh(source.data)
bm.free()
source.hide_set(True)

def cut(a,b,shift):
    bm=bmesh.new()
    bm.from_mesh(source.data)
    for plane,inner,outer in ((a,True,False),(b,False,True)):
        if plane is not None:
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                plane_co=(plane,0,0),plane_no=(1,0,0),clear_inner=inner,clear_outer=outer,dist=.000001)
    for v in bm.verts:
        v.co.x += shift
    mesh=bpy.data.meshes.new('Source frame section')
    bm.to_mesh(mesh)
    bm.free()
    obj=bpy.data.objects.new('Native frame section',mesh)
    bpy.context.collection.objects.link(obj)
    for m in source.data.materials:
        mesh.materials.append(m)
    return obj

widths=(100,120,140,175,180,185)
for width in widths:
    extra=(width-100)/200
    pieces=[cut(None,-.35,-extra),cut(.35,None,extra)]
    left,right=-.35-extra,.35+extra
    cursor=left
    while cursor<right-.00001:
        length=min(.7,right-cursor)
        pieces.append(cut(-.35,-.35+length,cursor+.35))
        cursor+=length
    bpy.ops.object.select_all(action='DESELECT')
    for obj in pieces:
        obj.select_set(True)
    bpy.context.view_layer.objects.active=pieces[0]
    bpy.ops.object.join()
    obj=pieces[0]
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(obj.data)
    bm.free()
    obj.name=f'SM_PH_GalleryFrame_{width}'
    hit,point,_,_=obj.ray_cast(Vector((0,0,.05)),Vector((0,0,-1)))
    assert not hit,('raised threshold remained',width,point)
    for direction in (-1,1):
        hit,point,_,_=obj.ray_cast(Vector((0,0,1.1)),Vector((direction,0,0)))
        assert hit and abs(abs(point.x)-(width-10)/200)<.0001,(width,point)
    for index in range(math.ceil((width-10)/5)):
        x=-(width-10)/200+.01+index*.05
        if x>=(width-10)/200:
            break
        hit,point,_,_=obj.ray_cast(Vector((x,0,2.0)),Vector((0,0,1)))
        assert hit and 2.09<point.z<2.12,('open header join',width,x,point)
    bpy.ops.export_scene.fbx(filepath=str(out/f'{obj.name}.fbx'),use_selection=True,
        axis_forward='-Y',axis_up='Z',object_types={'MESH'},bake_anim=False,mesh_smooth_type='FACE')
    bpy.data.objects.remove(obj,do_unlink=True)

spec=json.loads(Path('D:/Projects/Faultline/SourceArt/MansionGuestGallery/west.json').read_text())
openings=spec['openings']+[dict(side='S',low=907.5,high=1092.5,top=220,destination='FOY')]
record=dict(source='https://polyhaven.com/a/modular_urban_apartments_facade',license='CC0-1.0',
            original='SM_Pilot_DoorFrame',method='Unscaled original jambs and repeated cut header sections. Original UVs retained. Separate 2 cm exterior sill removed for flush indoor floors.',openings=openings)
(out/'frames.json').write_text(json.dumps(record,indent=2)+'\n')
print('Exported six unscaled frame widths, with the original exterior sill removed.')
