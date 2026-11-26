"""Prepare a staged guard pose and a skinned display prop from the licensed game art."""
from pathlib import Path
import sys

source, sidearm, out = map(Path,sys.argv[sys.argv.index('--')+1:])
out.mkdir(parents=True,exist_ok=True)
code = source.read_text(encoding='utf8')
code = code.replace("    hip.keyframe_insert('location',frame=frame)", '''    # Keep the original legs and torso. Pose the arms for a readable silhouette.
    for suffix, elbow, grip in (
            ('R',(-25,-20,133),(-7,-49,142)),
            ('L',(24,-24,131),(-1,-49,139))):
        for prefix in ('upper_arm_','forearm_','hand_'):
            rig.pose.bones[prefix+suffix].rotation_quaternion = Quaternion()
        aim('upper_arm_'+suffix,V(elbow))
        aim('forearm_'+suffix,V(grip))
        aim('hand_'+suffix,V(grip)+V((0,-20,0)))
    hip.keyframe_insert('location',frame=frame)''')
code = code.replace("action('EstateGuard_Walk', 35, True)\naction('EstateGuard_Idle', 76, False)",
    '''action('EstateGuard_AlertPose', 31, False)
source_objects = set(scene.objects)
bpy.ops.import_scene.gltf(filepath=str(licensed_prop))
scene.frame_set(0)
bpy.context.view_layer.update()
prop_objects = set(scene.objects) - source_objects
prop_rig = next(o for o in prop_objects if o.type == 'ARMATURE')
to_prop = prop_rig.matrix_world.inverted()
transforms = [(o, to_prop @ o.matrix_world.copy()) for o in prop_objects
              if o.type == 'MESH' and not any(mod.type == 'ARMATURE' for mod in o.modifiers)
              and o.name.startswith(('base_','slide_','hammer_','clip_','slidecatch_'))]
for track in rig.animation_data.nla_tracks:
    track.mute = False
scene.frame_set(1)
bpy.context.view_layer.update()
hand = rig.pose.bones['hand_R']
grip = hand.head.lerp(hand.tail,.40)
bind = hand.bone.matrix_local @ hand.matrix.inverted() @ Matrix.Translation(grip + V((0,0,1.5)))
props = []
for original, transform in transforms:
    mesh = original.data.copy()
    mesh.transform(bind @ transform)
    copy = bpy.data.objects.new('EstateGuardHeldProp',mesh)
    scene.collection.objects.link(copy)
    props.append(copy)
bpy.ops.object.select_all(action='DESELECT')
for copy in props:
    copy.select_set(True)
bpy.context.view_layer.objects.active=props[0]
bpy.ops.object.join()
held = bpy.context.object
held.name = 'EstateGuardHeldProp'
held.parent = rig
group = held.vertex_groups.new(name='hand_R')
group.add(range(len(held.data.vertices)),1.0,'REPLACE')
skin = held.modifiers.new('Attached to the hand','ARMATURE')
skin.object = rig
bpy.ops.object.select_all(action='DESELECT')''')
code = code.replace("bpy.ops.export_scene.gltf(filepath=str(root/'EstateGuard.glb'), use_selection=True, export_animations=True,\n                          export_animation_mode='NLA_TRACKS', export_frame_range=False)",
    '''bpy.ops.export_scene.gltf(filepath=str(destination/'EstateGuard_AlertPose.glb'), use_selection=True,
                          export_animations=True, export_animation_mode='NLA_TRACKS', export_frame_range=False)
body.select_set(False)
held.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(destination/'EstateGuard_HeldProp.glb'), use_selection=True,
                          export_animations=False)''')
assert "EstateGuard_HeldProp.glb" in code and 'hand.head.lerp' in code
exec(compile(code,str(source),'exec'), {'__file__':str(source),'licensed_prop':sidearm,'destination':out})
