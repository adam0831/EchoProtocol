"""Bake a stable floor-contact pose for the existing digital character."""
from pathlib import Path
import sys

source, destination = map(Path, sys.argv[sys.argv.index('--')+1:])
destination.parent.mkdir(parents=True,exist_ok=True)
code = source.read_text(encoding='utf8')
code = code.replace("    hip.keyframe_insert('location',frame=frame)", '''    progress = min(1.0,(frame-1)/19.0)
    blend = progress*progress*(3.0-2.0*progress)
    root_bone = rig.pose.bones['root']
    post_rotate(root_bone,axis_angle((1,0,0),-math.radians(88.0)*blend))
    root_bone.location = V((0,0,0))
    bpy.context.view_layer.update()
    evaluation = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    posed = evaluation.to_mesh()
    lower = min((evaluation.matrix_world@vert.co).z for vert in posed.vertices)
    evaluation.to_mesh_clear()
    rise = max(0.0,0.8-lower) * blend
    root_bone.location = root_bone.bone.matrix_local.to_quaternion().inverted() @ V((0,0,rise))
    root_bone.keyframe_insert('location',frame=frame)
    hip.keyframe_insert('location',frame=frame)''')
code = code.replace("action('EstateGuard_Walk', 35, True)\naction('EstateGuard_Idle', 76, False)",
                    "action('EstateGuard_Fall', 31, False)")
code = code.replace("str(root/'EstateGuard.glb')","str(output)")
assert 'root_bone.location' in code and "action('EstateGuard_Fall'" in code
exec(compile(code,str(source),'exec'),{'__file__':str(source),'output':destination})
