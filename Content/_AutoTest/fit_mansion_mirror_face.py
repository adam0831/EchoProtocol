"""Trial a clean reflective shader on just one existing mansion mirror."""

import json
from pathlib import Path
import re

import unreal


ROOT=Path(unreal.Paths.project_dir())
CMD=unreal.SystemLibrary.get_command_line()
ROOM=re.search(r'-MansionMirrorFace=(\w+)',CMD)[1]
INSTALL='-InstallMansionMirrorFace' in CMD
SAVED='-InspectMansionMirrorFace' in CMD
MAP='/Game/Maps/L_EchoProtocol_Mansion_Landscape'
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDIT=unreal.MaterialEditingLibrary
LIB=unreal.EditorAssetLibrary
V=unreal.Vector
WORLD=EDITOR.get_editor_world()
FOLDER='/Game/EchoProtocol/Mansion/Anterooms/Mirrors'
MIRROR_NAME='M_MansionSilverMirror'
TARGETS={
    'G_BATH':((390.2,2380,0),'mansion-guest-bath',(151,2235,165),(143,2442,165)),
    'A_BATH':((290.2,213,380),'mansion-suite-a-bath',(105,252,545),(100,115,545)),
}
target,topic,view1,view2=TARGETS[ROOM]
placed,=[actor for actor in ACTORS.get_all_level_actors() if isinstance(actor,unreal.StaticMeshActor)
         and actor.static_mesh_component.static_mesh
         and actor.static_mesh_component.static_mesh.get_name()=='SM_Mansion_StaffMirror'
         and (actor.get_actor_location()-V(*target)).length()<1.]
component=placed.static_mesh_component
slot,=[i for i,s in enumerate(component.static_mesh.get_editor_property('static_materials'))
       if str(s.material_slot_name)=='Reflective']


def shader():
    path=f'{FOLDER}/{MIRROR_NAME}'
    if INSTALL and LIB.does_asset_exist(path):return LIB.load_asset(path)
    if INSTALL:
        material=unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            MIRROR_NAME,FOLDER,unreal.Material,unreal.MaterialFactoryNew())
    else:
        material=unreal.new_object(unreal.Material,name='M_MansionSilverMirrorPreview')
    assert material
    color=EDIT.create_material_expression(material,unreal.MaterialExpressionVectorParameter,-380,0)
    color.set_editor_property('parameter_name','Mirror Tint')
    color.set_editor_property('default_value',unreal.LinearColor(.83,.86,.88,1))
    EDIT.connect_material_property(color,'',unreal.MaterialProperty.MP_BASE_COLOR)
    for i,(name,value,output) in enumerate((('Metalness',1.,unreal.MaterialProperty.MP_METALLIC),
                                             ('Surface Roughness',.028,unreal.MaterialProperty.MP_ROUGHNESS),
                                             ('Specular',.5,unreal.MaterialProperty.MP_SPECULAR)),1):
        node=EDIT.create_material_expression(material,unreal.MaterialExpressionScalarParameter,-380,i*110)
        node.set_editor_property('parameter_name',name)
        node.set_editor_property('default_value',value)
        EDIT.connect_material_property(node,'',output)
    EDIT.recompile_material(material)
    if INSTALL:
        LIB.set_metadata_tag(material,'AI_Source','Faultline/Mansion/Mirrors')
        LIB.set_metadata_tag(material,'AI_License','Project original reflective glass shader')
        LIB.set_metadata_tag(material,'AI_Desc','A reflective glass surface without diffuse paint or normal-map wobble')
        assert LIB.save_loaded_asset(material)
    return material


old=component.get_material(slot).get_path_name()
test=component.get_material(slot) if SAVED else shader()
if SAVED:assert test.get_name()==MIRROR_NAME
else:component.set_material(slot,test)
files=ROOT/'AI/references'/topic
(files/'mirror_shader_receipt.json').write_text(json.dumps(
    dict(previous=old,current=test.get_path_name(),installed=INSTALL,room=ROOM),indent=2)+'\n',encoding='utf-8')

if INSTALL:
    assert unreal.EditorLoadingAndSavingUtils.save_map(WORLD,MAP)
    unreal.log('[MansionMirrorFace] Saved '+ROOM)
    unreal.SystemLibrary.quit_editor()
else:
    photos=[files/f'mirror_{"finished" if SAVED else "shader_trial"}_{i:02d}.png' for i in (1,2)]
    for p in photos:p.unlink(missing_ok=True)
    camera=ACTORS.spawn_actor_from_class(unreal.CameraActor,V(*view1))
    camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(62.)
    focus=V(target[0]-3.,target[1],target[2]+146.)
    index=0
    step_elapsed=0.
    queued=False

    def tick(dt):
        global index,step_elapsed,queued
        step_elapsed+=dt
        if step_elapsed>65:
            unreal.log_error('[MansionMirrorFace] Capture timed out.')
            unreal.unregister_slate_post_tick_callback(token)
            unreal.SystemLibrary.quit_editor()
            return
        if step_elapsed>(6 if index==0 else 2.5) and not queued:
            camera.set_actor_location(V(*(view1,view2)[index]),False,False)
            camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(camera.get_actor_location(),focus),False)
            unreal.AutomationLibrary.take_high_res_screenshot(1440,810,str(photos[index]),camera,delay=.5)
            queued=True
        if photos[index].is_file():
            index+=1
            step_elapsed=0.
            queued=False
        if index==len(photos):
            unreal.log('[MansionMirrorFace] Captured two views '+ROOM)
            unreal.unregister_slate_post_tick_callback(token)
            unreal.SystemLibrary.quit_editor()

    token=unreal.register_slate_post_tick_callback(tick)
