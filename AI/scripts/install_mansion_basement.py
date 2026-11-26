"""Install the current structural milestone in the independent basement review map."""
import json
from pathlib import Path
import re
import runpy
import traceback
import unreal

ROOT=Path(unreal.Paths.project_dir())
AI=ROOT/'AI'
SOURCE=ROOT/'SourceArt/MansionBasement'
MAP='/Game/Maps/L_EchoProtocol_Mansion_Basement'
PACKAGE='/Game/EchoProtocol/Mansion/Basement'
PILOT='/Game/EchoProtocol/Mansion/Pilot'
DOOR_PACK='/Game/Assets/PolyHaven/MansionBasement/Doors'
STAGE=re.search(r'-BasementStage=(floor|wall|drain|door|stair)',unreal.SystemLibrary.get_command_line())[1]
LIB=unreal.EditorAssetLibrary
EDIT=unreal.AssetToolsHelpers.get_asset_tools()
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEVELS=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
STATIC=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
V=unreal.Vector
ROLES={
    'floor':['SM_Mansion_B1_Foundation'],
    'wall':['SM_Mansion_B1_ExteriorWall'],
    'drain':['SM_Mansion_E3_Lining'],
    'door':['SM_Mansion_B1_WideDoorPartition'],
    'stair':['SM_Mansion_B1_StairCore','SM_Mansion_G_ServiceLanding','SM_Mansion_G_ServiceLandingGuard'],
}


def actor(cls,where,label,yaw=0):
    result=ACTORS.spawn_actor_from_class(cls,V(*where),unreal.Rotator(yaw=yaw))
    assert result,label
    result.set_actor_label(label)
    result.set_folder_path('Mansion/Structure/Basement')
    result.tags=['BasementReview']
    return result


def placed(mesh,where,label,yaw=0,tag='Structure'):
    result=actor(unreal.StaticMeshActor,where,label,yaw)
    result.tags=['BasementReview',tag]
    component=result.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(mesh),label
    component.set_collision_profile_name('BlockAll')
    return result


def import_mesh(name, provider=False):
    destination=DOOR_PACK if provider else PACKAGE
    task=unreal.AssetImportTask()
    task.filename=str(SOURCE/f'{name}.fbx')
    task.destination_path=destination
    task.destination_name=name
    task.replace_existing=True
    task.automated=True
    task.save=False
    options=unreal.FbxImportUI()
    options.set_editor_property('import_mesh',True)
    options.set_editor_property('import_materials',False)
    options.set_editor_property('import_textures',False)
    options.set_editor_property('automated_import_should_detect_type',False)
    options.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
    options.static_mesh_import_data.set_editor_property('generate_lightmap_u_vs',False)
    options.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
    options.static_mesh_import_data.set_editor_property('combine_meshes',True)
    task.options=options
    EDIT.import_asset_tasks([task])
    mesh=LIB.load_asset(f'{destination}/{name}')
    assert isinstance(mesh,unreal.StaticMesh),name
    body=mesh.get_editor_property('body_setup')
    movable=provider and name.endswith(('Left','Right'))
    if movable and STATIC.get_simple_collision_count(mesh)==0:
        assert STATIC.add_simple_collisions(mesh,unreal.ScriptCollisionShapeType.BOX)>=0
    flag=unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX if movable else unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
    body.set_editor_property('collision_trace_flag',flag)
    concrete=LIB.load_asset('/Game/Assets/PolyHaven/MansionFinishes/Pilot/smooth_concrete_floor/MI_PilotConcrete')
    assert concrete,name
    slots=mesh.get_editor_property('static_materials')
    assert slots,name
    materials={'glass':f'{PILOT}/M_PilotClearGlass','oak':f'{PILOT}/MI_PilotOakUV',
               'metal':'/Game/Assets/PolyHaven/MansionFinishes/Pilot/metal_plate_02/MI_PilotMetal'}
    for i,slot in enumerate(slots):
        target=concrete
        if provider:
            slot_name=str(slot.get_editor_property('material_slot_name')).lower()
            key=next(k for k in materials if k in slot_name)
            target=LIB.load_asset(materials[key])
            assert target, (name,key)
        mesh.set_material(i,target)
    source='https://polyhaven.com/a/modular_urban_apartments_facade' if provider else 'Faultline/MansionBasement'
    LIB.set_metadata_tag(mesh,'AI_Source',source)
    LIB.set_metadata_tag(mesh,'AI_License','CC0-1.0' if provider else 'Project original')
    LIB.set_metadata_tag(mesh,'AI_Tags','mansion, basement, fitted entrance' if provider else 'mansion, basement, authored structure')
    LIB.set_metadata_tag(mesh,'AI_Desc','Native-scale source door part' if provider else 'Basement structure made from the checked outline in centimetres')
    assert LIB.save_loaded_asset(mesh)
    return mesh


def lights():
    sun=actor(unreal.DirectionalLight,(0,0,700),'Daylight for structural review')
    sun.set_actor_rotation(unreal.Rotator(pitch=-52,yaw=38),False)
    c=sun.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_editor_property('atmosphere_sun_light',True)
    c.set_editor_property('intensity',6.5)
    c.set_editor_property('use_temperature',True)
    c.set_editor_property('temperature',5850.)
    actor(unreal.SkyAtmosphere,(0,0,0),'Review sky')
    sky=actor(unreal.SkyLight,(0,0,400),'Review sky fill')
    c=sky.get_component_by_class(unreal.SkyLightComponent)
    c.set_editor_property('real_time_capture',True)
    c.set_editor_property('intensity',.7)
    if STAGE in ('drain','door','stair'):
        # Temporary look-development lighting for the review map.
        for x in (3890,4370,4850):
            wash=actor(unreal.RectLight,(x,1560,-151),f'E3 review bounce {x}')
            wash.set_actor_rotation(unreal.Rotator(pitch=-90),False)
            light=wash.get_component_by_class(unreal.RectLightComponent)
            light.set_editor_property('intensity',22.)
            light.set_editor_property('source_width',70.)
            light.set_editor_property('source_height',28.)
            light.set_editor_property('attenuation_radius',525.)
    if STAGE=='stair':
        light=actor(unreal.RectLight,(2675,1680,-48),'Stair review bounce')
        light.set_actor_rotation(unreal.Rotator(pitch=-90),False)
        c=light.get_component_by_class(unreal.RectLightComponent)
        c.set_editor_property('intensity',240.)
        c.set_editor_property('source_width',110.)
        c.set_editor_property('source_height',55.)
        c.set_editor_property('use_temperature',True)
        c.set_editor_property('temperature',4950.)


def install():
    if LIB.does_asset_exist(MAP):
        assert LEVELS.load_level(MAP),MAP
    else:
        assert STAGE=='floor' and LEVELS.new_level(MAP,is_partitioned_world=False),MAP
    world=EDITOR.get_editor_world()
    ws=world.get_world_settings()
    ws.set_editor_property('default_game_mode',unreal.load_class(None,'/Script/Faultline.EchoTraversalMode'))
    ws.set_editor_property('kill_z',-850.)
    records=json.loads((SOURCE/'geometry.json').read_text(encoding='utf-8'))
    live_roles=list(ROLES)[:list(ROLES).index(STAGE)+1]
    for a in ACTORS.get_all_level_actors():
        if 'BasementReview' in [str(t) for t in a.tags]:
            assert ACTORS.destroy_actor(a),a.get_name()
    for role in live_roles:
        for name in ROLES[role]:
            refresh=role==STAGE or (role=='wall' and STAGE=='drain')
            mesh=None if refresh else LIB.load_asset(f'{PACKAGE}/{name}')
            mesh=mesh or import_mesh(name)
            result=placed(mesh,records[name]['origin_cm'],name)
            size=result.get_actor_scale3d()
            assert (size.x,size.y,size.z)==(1,1,1)
    if 'door' in live_roles:
        for part,yaw,y in (('Frame',90,1150),('Left',0,1075),('Right',180,1225)):
            name=f'SM_Mansion_WideDoor{part}'
            asset=LIB.load_asset(f'{DOOR_PACK}/{name}') or import_mesh(name,provider=True)
            instance=placed(asset,(2400,y,-360),name,yaw,'ProviderWideDoor')
            if part!='Frame':
                instance.get_component_by_class(unreal.StaticMeshComponent).set_mobility(unreal.ComponentMobility.MOVABLE)
    if STAGE=='stair':
        pilot=json.loads((ROOT/'SourceArt/MansionPilot/geometry.json').read_text(encoding='utf-8'))
        modules=[r for r in pilot if r['name'].startswith('SM_Pilot_Lower_')]
        assert len(modules)==10
        for r in modules:
            asset=LIB.load_asset(f"{PILOT}/{r['name']}")
            assert asset,r['name']
            x,y,z=r['origin_cm']
            placed(asset,(2800-y,1370+x-400,z),r['name'].replace('Pilot_Lower','Mansion_Service'),90,'Stair')
    start={'stair':(2687,1110,-267),'drain':(3180,1560,-267),'door':(2050,1150,-267)}
    yaw={'stair':90,'drain':0,'door':0}
    actor(unreal.PlayerStart,start.get(STAGE,(3130,1550,-267)),
          'Basement player start',yaw.get(STAGE,180))
    n=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.PlayerStart)
    assert len(n)==1,[a.get_name() for a in n]
    lights()
    assert LEVELS.save_current_level()
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    unreal.log(f'[MansionBasement] Saved stage {STAGE}')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
