"""Prepare a local game copy while preserving the original Meshy export."""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

source, destination, mode = sys.argv[sys.argv.index("--")+1:]
source = Path(source).resolve()
destination = Path(destination).resolve()
destination.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
if source.suffix.lower()==".fbx":
    bpy.ops.import_scene.fbx(filepath=str(source))
else:
    bpy.ops.import_scene.gltf(filepath=str(source))
objects=[o for o in bpy.context.scene.objects if o.type=="MESH"]
rigs=[o for o in bpy.context.scene.objects if o.type=="ARMATURE"]
assert objects
original=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objects)
report=dict(original_triangles=original,original_armatures=len(rigs),mode=mode)
if rigs:
    assert mode=="static","The supplied character already has a rig; preserve its original skeleton."
    report.update(dict(use_original=True,triangles=original))
else:
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.data.transform(obj.matrix_world)
        obj.parent=None
        obj.matrix_world=Matrix.Identity(4)
        obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    mesh=bpy.context.object
    mesh.name=destination.stem
    limit=48000 if mode=="adventurer" else 60000
    if original>limit:
        modifier=mesh.modifiers.new("Game copy optimization","DECIMATE")
        modifier.ratio=limit/original
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    points=[vertex.co for vertex in mesh.data.vertices]
    minimum=Vector(tuple(min(p[i] for p in points) for i in range(3)))
    maximum=Vector(tuple(max(p[i] for p in points) for i in range(3)))
    center=Vector(((minimum.x+maximum.x)/2,(minimum.y+maximum.y)/2,minimum.z))
    mesh.data.transform(Matrix.Translation(-center))
    dimensions=maximum-minimum
    if mode=="spy" and not 1.6 <= dimensions.z <= 2.0:
        # Meshy export dimensions are normalized; set the fictional human's file units once.
        factor=1.80/dimensions.z
        mesh.data.transform(Matrix.Scale(factor,4))
        report["unit_normalization_factor"]=factor
        dimensions*=factor
    mesh.data.validate(clean_customdata=False)
    mesh.data.update()
    report.update(triangles=sum(len(p.vertices)-2 for p in mesh.data.polygons),
                  size_cm=[round(n*100,2) for n in dimensions],uv_layers=len(mesh.data.uv_layers),use_original=False)

    if mode=="static":
        bpy.ops.export_scene.fbx(filepath=str(destination),use_selection=True,object_types={"MESH"},
                                 axis_forward="-Y",axis_up="Z",apply_unit_scale=True,bake_anim=False)
    else:
        h=dimensions.z
        armature=bpy.data.armatures.new(destination.stem+"_Rig")
        rig=bpy.data.objects.new(destination.stem+"_Rig",armature)
        bpy.context.scene.collection.objects.link(rig)
        mesh.select_set(False)
        rig.select_set(True)
        bpy.context.view_layer.objects.active=rig
        bpy.ops.object.mode_set(mode="EDIT")

        def bone(name, start, end, parent=None, deform=True):
            result=armature.edit_bones.new(name)
            result.head=start
            result.tail=end
            result.use_deform=deform
            if parent:
                result.parent=armature.edit_bones[parent]
            return result

        bone("root",(0,0,0),(0,0,.1),deform=False)
        bone("body",(0,0,h*.27),(0,0,h*.72),"root")
        if mode=="adventurer":
            for side, sign in (("L",1),("R",-1)):
                samples=[v.co for v in mesh.data.vertices if sign*v.co.x>.08 and v.co.y<-.13 and v.co.z<h*.13]
                assert samples,side
                foot=sum(samples,Vector())/len(samples)
                bone("foot_"+side,(foot.x,foot.y,h*.06),(foot.x,foot.y,h*.25),"root")
        else:
            # The generated person stands with hands in pockets. Keep that pose.
            neck_points=[v.co for v in mesh.data.vertices if .81*h<v.co.z<.84*h and abs(v.co.x)<.12*dimensions.x]
            neck_y=sum(p.y for p in neck_points)/max(1,len(neck_points))
            bone("neck",(0,neck_y,h*.81),(0,neck_y,h*.86),"body")
            bone("head",(0,neck_y,h*.86),(0,neck_y,h*.99),"neck")
        bpy.ops.object.mode_set(mode="OBJECT")
        mesh.parent=rig
        skin=mesh.modifiers.new("Game character rig","ARMATURE")
        skin.object=rig
        skin.use_deform_preserve_volume=True
        groups={b.name:mesh.vertex_groups.new(name=b.name) for b in armature.bones if b.use_deform}

        def smooth(value):
            x=max(0.0,min(1.0,value))
            return x*x*(3.0-2.0*x)

        for v in mesh.data.vertices:
            x,y,z=v.co
            side="L" if x>0 else "R"
            weights={"body":1.0}
            if mode=="adventurer":
                strength=smooth((h*.29-z)/(h*.18))*smooth((-y-.06)/.15)*smooth((abs(x)-.05)/.09)
                weights={"body":1.0-strength,"foot_"+side:strength}
            elif z>h*.79:
                head=smooth((z-h*.84)/(h*.035))
                neck=smooth((z-h*.79)/(h*.045))*(1-head)
                weights={"body":1-head-neck,"neck":neck,"head":head}
            for name,w in weights.items():
                if w>0:
                    groups[name].add([v.index],w,"REPLACE")

        def translation(pose_bone, offset):
            pose_bone.location=pose_bone.bone.matrix_local.to_quaternion().inverted()@Vector(offset)

        def world_rotation(pose_bone,axis,angle):
            basis=pose_bone.bone.matrix_local.to_quaternion()
            pose_bone.rotation_quaternion=basis.inverted()@Quaternion(Vector(axis),angle)@basis

        def clip(name,frames,walking=False,looking=False):
            action=bpy.data.actions.new(name)
            anim=rig.animation_data_create()
            anim.action=action
            for frame in range(1,frames+1):
                phase=2*math.pi*(frame-1)/(frames-1)
                for pb in rig.pose.bones:
                    pb.rotation_mode="QUATERNION"
                    pb.rotation_quaternion=Quaternion()
                    pb.location=Vector((0,0,0))
                if mode=="adventurer":
                    bounce=.017*(1-math.cos(phase*2)) if walking else .002*(1-math.cos(phase))
                    translation(rig.pose.bones["root"],(0,0,bounce))
                    for side,offset in (("L",0),("R",math.pi)):
                        t=(phase+offset)%(2*math.pi)/(2*math.pi)
                        if walking and t<.5:
                            stride=-.11+.44*t
                            rise=0
                        elif walking:
                            q=2*t-1
                            stride=.11-.22*smooth(q)
                            rise=.07*math.sin(math.pi*q)
                        else:
                            stride=rise=0
                        translation(rig.pose.bones["foot_"+side],(0,stride,rise-bounce))
                else:
                    if looking:
                        turn=math.sin(phase)
                        world_rotation(rig.pose.bones["head"],(0,0,1),math.radians(26)*turn)
                        world_rotation(rig.pose.bones["neck"],(0,0,1),math.radians(7)*turn)
                for pb in rig.pose.bones:
                    pb.keyframe_insert("rotation_quaternion",frame=frame)
                    pb.keyframe_insert("location",frame=frame)
            track=anim.nla_tracks.new()
            track.name=name
            track.strips.new(name,1,action)
            anim.action=None
            track.mute=True

        bpy.context.scene.render.fps=30
        if mode=="adventurer":
            clip("MeshyAdventurer_Idle",61)
            clip("MeshyAdventurer_Walk",43,walking=True)
        else:
            clip("MeshySpy_LookAround",151,looking=True)
        for track in rig.animation_data.nla_tracks:
            track.mute=False
        bpy.context.scene.frame_set(1)
        bpy.ops.object.select_all(action="DESELECT")
        mesh.select_set(True)
        rig.select_set(True)
        bpy.context.view_layer.objects.active=rig
        # The FBX archives provide separate PBR maps; the spy GLB keeps its embedded material.
        options={"export_materials":"EXPORT"} if mode=="spy" else {"export_materials":"NONE"}
        bpy.ops.export_scene.gltf(filepath=str(destination),use_selection=True,export_animations=True,
                                  export_animation_mode="NLA_TRACKS",export_frame_range=False,**options)
        report["animations"]=[a.name for a in bpy.data.actions]

(destination.parent/"preparation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
print(json.dumps(report,indent=2))
