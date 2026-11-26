"""Rig the CC BY uniformed character, keeping the published geometry and UVs."""
import math
from pathlib import Path
import bpy
from mathutils import Matrix, Quaternion, Vector

root = Path(__file__).resolve().parent
V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(next(root.glob('5378*.glb'))))
scene = bpy.context.scene
scene.render.fps = 30
objects = [obj for obj in scene.objects if obj.type == 'MESH']
for obj in objects:
    obj.data.transform(Matrix.Translation(V((0, 0, 1.484))) @ obj.matrix_world)
    obj.parent = None
    obj.matrix_world = Matrix.Identity(4)
    obj.select_set(True)
bpy.context.view_layer.objects.active = objects[0]
bpy.ops.object.join()
body = bpy.context.object
body.name = 'EstateGuardBody'

armature = bpy.data.armatures.new('EstateGuardSkeleton')
rig = bpy.data.objects.new('EstateGuard', armature)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
body.select_set(False)
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')

def joint(name, head, tail, parent=None, deform=True):
    bone = armature.edit_bones.new(name)
    bone.head = head
    bone.tail = tail
    bone.use_deform = deform
    if parent:
        bone.parent = armature.edit_bones[parent]
    return bone

joint('root', (0, 0, 0), (0, 0, 8), deform=False)
joint('hips', (0, 0, 88), (0, 0, 105), 'root')
joint('spine', (0, 0, 105), (0, 0, 133), 'hips')
joint('chest', (0, 0, 133), (0, 0, 151), 'spine')
joint('neck', (0, 0, 151), (0, 0, 162), 'chest')
joint('head', (0, 0, 162), (0, 0, 181), 'neck')
for side,sign in (('L',1),('R',-1)):
    shoulder = (20*sign, 0, 145)
    elbow = (48*sign, 0, 143)
    wrist = (71*sign, -1, 142)
    hip = (10*sign, 1, 88)
    knee = (10*sign, -1, 50)
    ankle = (10*sign, 1, 9)
    toe = (11*sign, -14, 4)
    joint(f'upper_arm_{side}',shoulder,elbow,'chest')
    joint(f'forearm_{side}',elbow,wrist,f'upper_arm_{side}')
    joint(f'hand_{side}',wrist,(91*sign,-4,142),f'forearm_{side}')
    joint(f'thigh_{side}',hip,knee,'hips')
    joint(f'shin_{side}',knee,ankle,f'thigh_{side}')
    joint(f'foot_{side}',ankle,toe,f'shin_{side}')

bpy.ops.object.mode_set(mode='OBJECT')
body.parent = rig
skin = body.modifiers.new('Character skin', 'ARMATURE')
skin.object = rig
skin.use_deform_preserve_volume = True

def segment_weights(value, pairs):
    for left, right in zip(pairs, pairs[1:]):
        a, name_a = left
        b, name_b = right
        if value < b:
            t = max(0, min(1, (value-a)/(b-a)))
            t = t*t*(3-2*t)
            return [(name_a,1-t),(name_b,t)]
    return [(pairs[-1][1],1)]

groups = {bone.name: body.vertex_groups.new(name=bone.name) for bone in armature.bones if bone.use_deform}
for vertex in body.data.vertices:
    x, _, z = vertex.co
    side = 'L' if x > 0 else 'R'
    if z > 131 and abs(x)>20:
        weights = segment_weights(abs(x), [(20,'chest'),(28,f'upper_arm_{side}'),(43,f'upper_arm_{side}'),
                                           (54,f'forearm_{side}'),(68,f'forearm_{side}'),(76,f'hand_{side}')])
    elif z < 91:
        weights = segment_weights(z, [(8,f'foot_{side}'),(15,f'shin_{side}'),(45,f'shin_{side}'),
                                      (55,f'thigh_{side}'),(81,f'thigh_{side}'),(91,'hips')])
    else:
        weights = segment_weights(z, [(92,'hips'),(115,'spine'),(136,'chest'),(150,'chest'),(157,'neck'),(163,'head')])
    for name, weight in weights:
        if weight > 0.0:
            groups[name].add([vertex.index], weight,'REPLACE')

def axis_angle(axis, angle):
    return Quaternion(V(axis),angle)

def post_rotate(bone, rotation):
    basis = bone.bone.matrix_local.to_quaternion()
    bone.rotation_quaternion = basis.inverted() @ rotation @ basis

def aim(name, target):
    bone = rig.pose.bones[name]
    bpy.context.view_layer.update()
    rest_world = bone.matrix.to_quaternion()
    delta = (bone.tail-bone.head).normalized().rotation_difference((target-bone.head).normalized())
    bone.rotation_quaternion = rest_world.inverted() @ delta @ rest_world

def pose(frame, moving, phase):
    for bone in rig.pose.bones:
        bone.rotation_mode = 'QUATERNION'
        bone.rotation_quaternion = Quaternion()
        bone.location = V((0,0,0))
    hip = rig.pose.bones['hips']
    hip_bob = 1.3 * (1.0-math.cos(phase*2.0)) if moving else 0.18*math.sin(phase)
    hip_forward = 0.4 * math.sin(phase*2.0) if moving else 0.0
    hip.location = hip.bone.matrix_local.to_quaternion().inverted() @ V((0,hip_forward,-3.5+hip_bob))
    post_rotate(rig.pose.bones['chest'],axis_angle((0,0,1), .06*math.sin(phase) if moving else 0))
    for side,sign,offset in (('L',1,0),('R',-1,math.pi)):
        leg_phase=(phase+offset)%(2*math.pi)
        rotation = axis_angle((1,0,0), .23*math.sin(leg_phase) if moving else 0)
        relaxed = axis_angle((0,1,0), math.radians(79)*sign)
        post_rotate(rig.pose.bones[f'upper_arm_{side}'],rotation @ relaxed)
        post_rotate(rig.pose.bones[f'forearm_{side}'],axis_angle((0,0,1), sign*-.10))

        progress=leg_phase/(2*math.pi)
        if moving and progress < .5:
            y = -33+132*progress
            lift = 0
        elif moving:
            t=2*progress-1
            y = 33-66*(t*t*(3-2*t))
            lift = 8.3*math.sin(t*math.pi)
        else:
            y,lift=1,0
        thigh = rig.pose.bones[f'thigh_{side}']
        shin = rig.pose.bones[f'shin_{side}']
        bpy.context.view_layer.update()
        ankle = V((sign*10, y, 9+lift))
        direction = ankle-thigh.head
        distance = min(direction.length, thigh.length+shin.length-.18)
        heading = direction.normalized()
        knee_along = (thigh.length**2-shin.length**2+distance**2)/(2*distance)
        depth = math.sqrt(max(0, thigh.length**2-knee_along**2))
        forward = V((0,-1,0))
        perpendicular = (forward-heading*forward.dot(heading)).normalized()
        knee = thigh.head + heading*knee_along + perpendicular*depth
        aim(f'thigh_{side}',knee)
        aim(f'shin_{side}',ankle)
        aim(f'foot_{side}',ankle+V((sign,-15,-5)))
    hip.keyframe_insert('location',frame=frame)
    for bone in rig.pose.bones:
        bone.keyframe_insert('rotation_quaternion', frame=frame)

def action(name, frames, moving):
    rig.animation_data_create()
    clip = bpy.data.actions.new(name)
    rig.animation_data.action = clip
    for i in range(frames):
        pose(i+1,moving, 2*math.pi*i/(frames-1))
    track = rig.animation_data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 1, clip)
    rig.animation_data.action = None
    track.mute = True

action('EstateGuard_Walk', 35, True)
action('EstateGuard_Idle', 76, False)
for obj in (body,rig):
    obj.location *= .01
rig.scale = (.01,)*3
for track in rig.animation_data.nla_tracks:
    track.mute = False
scene.frame_set(1)
body.select_set(True)
rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(root/'EstateGuard.glb'), use_selection=True, export_animations=True,
                          export_animation_mode='NLA_TRACKS', export_frame_range=False)
