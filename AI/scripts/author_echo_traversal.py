"""Build an invisible continuous stair collider and a visible roof service ladder."""
import bpy
from pathlib import Path
import sys
target=Path(sys.argv[sys.argv.index("--")+1])
target.mkdir(parents=True,exist_ok=True)

def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

def save(name):
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active=bpy.context.selected_objects[0]
    bpy.ops.object.join()
    bpy.context.scene.cursor.location=(0,0,0)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    bpy.ops.export_scene.fbx(filepath=str(target/f"{name}.fbx"),use_selection=True,
                             axis_forward="-Y",axis_up="Z",bake_anim=False)

for reverse in (False,True):
    clear()
    h0,h1=(4,0) if reverse else (0,4)
    points=[(0,0,-.20),(6.16,0,-.20),(6.16,-1.30,-.20),(0,-1.30,-.20),
            (0,0,h0),(6.16,0,h1),(6.16,-1.30,h1),(0,-1.30,h0)]
    mesh=bpy.data.meshes.new("Ramp collision")
    mesh.from_pydata(points,[],[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)])
    mesh.update()
    obj=bpy.data.objects.new("Ramp collision",mesh)
    bpy.context.collection.objects.link(obj)
    save("SM_Echo_CollisionRamp_"+("Reverse" if reverse else "Forward"))

clear()
for z in range(24,400,28):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.019,depth=.56,location=(0,.60,z/100))
    bpy.context.object.rotation_euler.y=1.57079632679
for x in (-.29,.29):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.026,depth=4.20,location=(x,.60,2.1))
    for z in (.45,1.65,2.85,3.9):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.021,depth=.23,location=(x,.55,z))
        bpy.context.object.rotation_euler.x=1.57079632679
save("SM_Echo_RoofServiceLadder")
