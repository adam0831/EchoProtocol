"""Prepare the source artist's ready pose as one metric first-person rig."""
import bpy
from pathlib import Path
from mathutils import Matrix, Vector
import sys

arguments=sys.argv[sys.argv.index('--')+1:]
source,destination=map(Path,arguments)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source.resolve()))
scene=bpy.context.scene
scene.render.fps=24
scene.frame_set(0)
bpy.context.view_layer.update()
armature=next(item for item in scene.objects if item.type=='ARMATURE')
arms=next(item for item in scene.objects if item.type=='MESH' and any(mod.type=='ARMATURE' for mod in item.modifiers))
pose={bone.name:bone.matrix.copy() for bone in armature.pose.bones}
matrix=armature.matrix_world.copy()
props=[]

for obj in tuple(scene.objects):
    if obj.type!='MESH' or obj==arms or not len(obj.data.materials):
        continue
    binding=matrix.inverted()@obj.matrix_world
    mesh=obj.data.copy()
    clone=bpy.data.objects.new('Held_' + obj.name,mesh)
    mesh.transform(binding)
    scene.collection.objects.link(clone)
    clone.parent=armature
    props.append((clone,'visual_'+obj.name.split('_talon')[0],binding))

armature.animation_data_clear()
armature.parent=None
armature.matrix_world=Matrix.Identity(4)
arms.parent=armature
arms.matrix_parent_inverse=Matrix.Identity(4)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=armature
armature.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
root=next(bone for bone in armature.data.edit_bones if not bone.parent)
for obj,name,binding in props:
    node=armature.data.edit_bones.new(name)
    node.head=binding.translation
    node.tail=node.head+Vector((0,0,2))
    node.parent=root
bpy.ops.object.mode_set(mode='OBJECT')

for obj,name,_ in props:
    skin=obj.modifiers.new('Attached visual mesh','ARMATURE')
    skin.object=armature
    vertex_group=obj.vertex_groups.new(name=name)
    vertex_group.add(list(range(len(obj.data.vertices))),1.0,'REPLACE')

armature.select_set(False)
arms.select_set(True)
bpy.context.view_layer.objects.active=arms
for obj,_,_ in props:
    obj.select_set(True)
bpy.ops.object.join()
arms.name='KestrelSidearmView'
armature.name='SidearmRig'

# Bake the source centimetres into the glTF's metres before writing the bones.
metric=Matrix.Scale(.01,4)
arms.data.transform(metric)
armature.data.transform(metric)
for value in pose.values():
    value.translation *= .01

for bone in armature.pose.bones:
    bone.rotation_mode='QUATERNION'
    if bone.name in pose:
        bone.matrix=pose[bone.name]
    elif bone.name.startswith('visual_'):
        bone.matrix=bone.bone.matrix_local
    bpy.context.view_layer.update()

for frame in (1,29):
    for bone in armature.pose.bones:
        bone.keyframe_insert('location',frame=frame)
        bone.keyframe_insert('rotation_quaternion',frame=frame)
        bone.keyframe_insert('scale',frame=frame)
armature.animation_data.action.name='KestrelSidearm_Idle'
scene.frame_start=1
scene.frame_end=29
scene.frame_set(1)
armature.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(destination.resolve()),use_selection=True,export_animations=True,export_animation_mode='ACTIONS')
