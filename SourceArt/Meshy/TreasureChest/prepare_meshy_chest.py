"""Set a floor-ready origin on the original chest; keep scale, UVs and topology."""
from pathlib import Path
import json
import shutil
import sys

import bpy
from mathutils import Matrix, Vector

source = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
destination = source / "ue"
destination.mkdir(exist_ok=True)
fbx, = source.glob("*.fbx")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(fbx))
mesh, = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
world = mesh.matrix_world.copy()
points = [world @ vertex.co for vertex in mesh.data.vertices]
minimum = Vector(tuple(min(point[i] for point in points) for i in range(3)))
maximum = Vector(tuple(max(point[i] for point in points) for i in range(3)))
anchor = Vector(((minimum.x + maximum.x) / 2, (minimum.y + maximum.y) / 2, minimum.z))
mesh.parent = None
mesh.data.transform(Matrix.Translation(-anchor) @ world)
mesh.matrix_world = Matrix.Identity(4)
mesh.name = "SM_Meshy_TreasureChest"
bpy.ops.object.select_all(action="DESELECT")
mesh.select_set(True)
bpy.context.view_layer.objects.active = mesh
bpy.ops.export_scene.fbx(filepath=str(destination / "SM_Meshy_TreasureChest.fbx"),
                        use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                        axis_forward="-Y", axis_up="Z", bake_anim=False)
for extension, suffix in ((".png","D"),("_normal.png","N"),("_roughness.png","R"),("_metallic.png","M")):
    shutil.copyfile(source / (fbx.stem + extension), destination / f"T_Meshy_TreasureChest_{suffix}.png")
shutil.copyfile(source/"inspection.json", destination/"inspection.json")
