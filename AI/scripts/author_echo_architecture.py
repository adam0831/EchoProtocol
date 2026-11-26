"""Author centimetre-scale facility stair flights and a lobby entrance surround in Blender."""
from mathutils import Vector
from pathlib import Path
import bpy
import sys

output = Path(sys.argv[sys.argv.index("--") + 1])
output.mkdir(parents=True, exist_ok=True)


def reset():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def mat(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def solid(name, centre, size, finish, bevel):
    bpy.ops.mesh.primitive_cube_add(size=1, location=Vector(centre)/100)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = Vector(size)/100
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat(finish))
    modifier = obj.modifiers.new("Machined or cast edge radius", "BEVEL")
    modifier.width = bevel/100
    modifier.segments = 2
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    weighted = obj.modifiers.new("Weighted surface normals", "WEIGHTED_NORMAL")
    weighted.keep_sharp = True
    bpy.ops.object.modifier_apply(modifier=weighted.name)
    # Density of one UV repeat per metre on each physical face.
    mesh = obj.data
    for poly in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(poly.normal[i]))
        indices = [i for i in range(3) if i != axis]
        for loop in poly.loop_indices:
            position = obj.matrix_world @ mesh.vertices[mesh.loops[loop].vertex_index].co
            mesh.uv_layers.active.data[loop].uv = (position[indices[0]], position[indices[1]])
    return obj


def beam(name, a, b, width, depth, finish):
    start, end = Vector(a), Vector(b)
    obj = solid(name, (start+end)/2, (width, depth, (end-start).length), finish, .45)
    obj.rotation_euler = (end-start).to_track_quat("Z", "Y").to_euler()


def export(name):
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.join()
    bpy.context.object.name = name
    bpy.context.scene.cursor.location = (0,0,0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    bpy.ops.export_scene.fbx(filepath=str(output / (name + ".fbx")),
                            use_selection=True, axis_forward="-Y", axis_up="Z",
                            global_scale=1.0, bake_anim=False)


for reverse in (False, True):
    for exterior in (False, True):
        reset()
        order = list(range(22))
        for i in order:
            x = (21-i if reverse else i)*28
            top = round((i+1)*400/22)
            finish = "Steel" if exterior else "Concrete"
            solid("Folded stair pan" if exterior else "Precast tread", (x+14,65,top-8),
                  (28,130,16),finish,0.7)
            leading = x+26 if reverse else x+2
            solid("Stair nosing", (leading,65,top-1.8),(4,130,3.6),"Steel",0.55)
            riser = x+27 if reverse else x+1
            solid("Riser", (riser,65,top-12.5),(2,128,25),finish,.38)
        for y in (-4,134):
            def contact(i, height=0):
                return ((21-i if reverse else i)*28+14, y, round((i+1)*400/22)+height)
            for i in (0,4,8,12,16,20,21):
                x,_,top = contact(i)
                solid("Guard post",(x,y,top+50),(4,4,100),"Steel",.45)
            for h in (48,101):
                beam("Rail section",contact(0,h),contact(21,h),5,5,"Steel")
            for i in range(1,22):
                x,_,top = contact(i)
                solid("Guard infill picket",(x,y,top+48),(2.2,2.2,92),"Steel",.25)
            beam("Stair stringer",contact(0,-18),contact(21,-18),13,8,"Steel")
        export("SM_Echo_" + ("Escape" if exterior else "Stair") + ("DescendingX" if reverse else "AscendingX"))

reset()
for sign in (-1,1):
    solid("Jamb tube",(sign*94,0,108),(8,23,216),"Steel",.9)
    solid("Front architrave",(sign*98,-13,110),(7,4,220),"Steel",.65)
    solid("Rear architrave",(sign*98,13,110),(7,4,220),"Steel",.65)
solid("Steel frame head",(0,0,215),(196,23,10),"Steel",.9)
solid("Front head trim",(0,-13,220),(202,4,7),"Steel",.65)
solid("Rear head trim",(0,13,220),(202,4,7),"Steel",.65)
solid("Flush threshold",(0,0,-.5),(180,27,1),"Steel",.2)
export("SM_Echo_LobbyDoubleDoorFrame")
