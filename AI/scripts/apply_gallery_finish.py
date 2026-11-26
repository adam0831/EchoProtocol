"""Tune gallery-only surface instances and fit light sources in approved fixtures."""
import json
from pathlib import Path
import re
import runpy
import traceback
import unreal
ROOT=Path(unreal.Paths.project_dir())
STAGE=re.search(r'-GalleryStage=(\w+)',unreal.SystemLibrary.get_command_line())[1]
LIB=unreal.EditorAssetLibrary
ED=unreal.MaterialEditingLibrary
TOOLS=unreal.AssetToolsHelpers.get_asset_tools()
SCENE=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
FOLDER='/Game/Assets/PolyHaven/MansionGallery/Finishes'
MASTER='/Game/Assets/Surfaces/M_Surface_Master'
def upgrade():
    master=LIB.load_asset(MASTER)
    if 'FinishColorContrast' in [str(n) for n in ED.get_scalar_parameter_names(master)]:return master
    def node(cls,**props):
        n=ED.create_material_expression(master,getattr(unreal,'MaterialExpression'+cls),1200,0)
        for k,v in props.items():n.set_editor_property(k,v)
        return n
    def scalar(name,value):return node('ScalarParameter',parameter_name=name,default_value=value)
    for prop,name,mean in ((unreal.MaterialProperty.MP_BASE_COLOR,'Color',unreal.LinearColor(.65,.65,.65,1)),
                           (unreal.MaterialProperty.MP_NORMAL,'Normal',unreal.LinearColor(0,0,1,1)),
                           (unreal.MaterialProperty.MP_ROUGHNESS,'Roughness',None)):
        original=ED.get_material_property_input_node(master,prop)
        assert original,prop
        mix=node('LinearInterpolate')
        if mean is None:a=scalar('FinishRoughnessMean',.8)
        else:a=node('VectorParameter',parameter_name='Finish'+name+'Mean',default_value=mean)
        assert ED.connect_material_expressions(a,'',mix,'A')
        output='R' if name=='Roughness' else ''
        assert ED.connect_material_expressions(original,output,mix,'B')
        assert ED.connect_material_expressions(scalar('Finish'+name+'Contrast',1.),'',mix,'Alpha')
        if name=='Normal':
            normalize=node('Normalize')
            assert ED.connect_material_expressions(mix,'',normalize,'VectorInput')
            mix=normalize
        assert ED.connect_material_property(mix,'',prop)
    ED.recompile_material(master)
    assert LIB.save_loaded_asset(master)
    return master
def instance(name,ceiling,study=False):
    master=upgrade()
    source=LIB.load_asset('/Game/Assets/PolyHaven/MansionFinishes/Pilot/white_plaster_02/MI_PilotPlaster')
    folder='/Game/Assets/PolyHaven/MansionStudy/Finishes' if study else FOLDER
    path=f'{folder}/{name}'
    mat=LIB.load_asset(path) if LIB.does_asset_exist(path) else TOOLS.create_asset(name,folder,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    ED.set_material_instance_parent(mat,master)
    ED.update_material_instance(mat)
    for param in ED.get_texture_parameter_names(source):
        ED.set_material_instance_texture_parameter_value(mat,param,ED.get_material_instance_texture_parameter_value(source,param))
    values=dict(RealSizeMeters=2.,UseWorldXY=0.,DirtMaskStrength=0.,SecondaryBlend=0.,
        FinishColorContrast=.10 if ceiling else .16,FinishNormalContrast=.08 if ceiling else .13,
        FinishRoughnessContrast=.12,FinishRoughnessMean=.86 if ceiling else .80)
    if study:
        values.update(FinishColorContrast=.07 if ceiling else .12,
                      FinishNormalContrast=.06 if ceiling else .10,
                      FinishRoughnessMean=.88 if ceiling else .84)
    for key,value in values.items():ED.set_material_instance_scalar_parameter_value(mat,key,value)
    # Slightly warm white paint reflectance; scan variation and micro relief remain present.
    mean=(.69,.68,.655) if study else (.64,.625,.595)
    ED.set_material_instance_vector_parameter_value(mat,'FinishColorMean',unreal.LinearColor(*mean,1))
    ED.update_material_instance(mat)
    LIB.set_metadata_tag(mat,'AI_Source','https://polyhaven.com/a/white_plaster_02')
    LIB.set_metadata_tag(mat,'AI_License','CC0-1.0')
    LIB.set_metadata_tag(mat,'AI_Desc','書房暖白薄層灰泥，保留掃描微紋理' if study else '信義／豪宅畫廊細緻粉刷，保留 Poly Haven 掃描細節，降低斑駁及法線強度')
    assert LIB.save_loaded_asset(mat)
    return mat,values
def surface():
    ceiling=STAGE=='ceilingfinish'
    mat,values=instance('MI_GalleryCeiling' if ceiling else 'MI_GalleryWalls',ceiling)
    count=0
    for a in SCENE.get_all_level_actors():
        if not isinstance(a,unreal.StaticMeshActor):continue
        c=a.static_mesh_component
        mesh=c.static_mesh
        if not mesh:continue
        name=mesh.get_name()
        if (ceiling and name=='SM_Mansion_GuestGalleryCeiling') or (not ceiling and name=='SM_Mansion_GuestGalleryWalls'):
            for i in range(c.get_num_materials()):
                if 'Plaster' in str(mesh.get_editor_property('static_materials')[i].material_slot_name):
                    c.set_material(i,mat);count+=1
        # Finish the shared partition on both room faces, retaining a consistent hall connection.
        if not ceiling and name=='SM_Mansion_FrontHallNorth':
            c.set_material(0,mat);count+=1
    assert count==(1 if ceiling else 2),count
    return dict(material=mat.get_path_name(),values=values,slots=count)

def study_surface():
    ceiling=STAGE=='studyfinishceiling'
    material,values=instance('MI_StudyCeiling' if ceiling else 'MI_StudyWalls',ceiling,study=True)
    names={'SM_Mansion_StudyCeiling'} if ceiling else {
        'SM_Mansion_StudyNorth','SM_Mansion_StudySouth','SM_Mansion_StudyWest','SM_Mansion_FrontHallWest'}
    applied=[]
    for actor in SCENE.get_all_level_actors():
        if not isinstance(actor,unreal.StaticMeshActor):continue
        component=actor.static_mesh_component
        mesh=component.static_mesh
        if not mesh or mesh.get_name() not in names:continue
        for index,slot in enumerate(mesh.get_editor_property('static_materials')):
            if 'Plaster' in str(slot.material_slot_name):
                component.set_material(index,material)
                applied.append([mesh.get_name(),index])
    assert len(applied)==len(names) and {name for name,_ in applied}==names,applied
    return dict(material=material.get_path_name(),values=values,slots=applied)
def lighting():
    for a in SCENE.get_all_level_actors():
        if a.actor_has_tag('GalleryFinishLight'):SCENE.destroy_actor(a)
    mesh=LIB.load_asset('/Game/Assets/PolyHaven/Props/mounted_fluorescent_lights/mounted_fluorescent_lights_1k/StaticMeshes/mounted_fluorescent_lights_a')
    assert mesh and LIB.get_metadata_tag(mesh,'AI_License')=='CC0-1.0'
    bounds=mesh.get_bounding_box()
    placed=[]
    for x in range(150,2400,300):
        a=SCENE.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(x-(bounds.min.x+bounds.max.x)/2,1150-(bounds.min.y+bounds.max.y)/2,355-bounds.max.z))
        a.static_mesh_component.set_static_mesh(mesh)
        a.static_mesh_component.set_collision_profile_name('BlockAll')
        a.set_actor_label(f'Gallery ceiling fixture {x}')
        a.tags=['GalleryFinishLight']
        a.set_folder_path('Mansion/Guest gallery/Lighting')
        l=SCENE.spawn_actor_from_class(unreal.RectLight,unreal.Vector(x,1150,351),unreal.Rotator(pitch=-90,yaw=90))
        l.set_actor_label(f'Gallery fixture light {x}')
        l.set_folder_path('Mansion/Guest gallery/Lighting')
        l.tags=['GalleryFinishLight']
        c=l.get_component_by_class(unreal.RectLightComponent)
        for k,v in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity_units=unreal.LightUnits.LUMENS,
                        intensity=4000.,use_temperature=True,temperature=4000.,source_width=80.,source_height=3.,
                        attenuation_radius=650.,cast_shadows=True).items():c.set_editor_property(k,v)
        placed.append([x,1150,351])
    # Fix exposure globally so entering the gallery does not amplify outside daylight to white.
    p=SCENE.spawn_actor_from_class(unreal.PostProcessVolume,unreal.Vector(1200,1150,170))
    p.set_actor_label('Estate fixed photographic exposure')
    p.tags=['GalleryFinishLight']
    p.set_editor_property('unbound',True)
    p.set_editor_property('priority',100.)
    s=p.get_editor_property('settings')
    for k,v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL,
                    auto_exposure_apply_physical_camera_exposure=True,camera_iso=800.,camera_shutter_speed=60.,
                    depth_of_field_fstop=4.,auto_exposure_bias=0.,bloom_intensity=.10,
                    dynamic_global_illumination_method=unreal.DynamicGlobalIlluminationMethod.LUMEN,
                    reflection_method=unreal.ReflectionMethod.LUMEN).items():
        s.set_editor_property('override_'+k,True)
        s.set_editor_property(k,v)
    p.set_editor_property('settings',s)
    environment=[]
    for a in SCENE.get_all_level_actors():
        if isinstance(a,unreal.DirectionalLight):
            c=a.get_component_by_class(unreal.DirectionalLightComponent)
            environment.append(dict(actor=a.get_actor_label(),old_lux=c.get_editor_property('intensity')))
            c.set_editor_property('intensity',4000.)
            c.set_editor_property('light_source_angle',5.)
            c.set_editor_property('cast_shadows',True)
        if isinstance(a,unreal.ExponentialHeightFog):
            c=a.get_component_by_class(unreal.ExponentialHeightFogComponent)
            environment.append(dict(actor=a.get_actor_label(),old_density=c.get_editor_property('fog_density')))
            c.set_editor_property('fog_density',.001)
            c.set_editor_property('start_distance',4000.)
    return dict(fixtures=8,lumens_each=4000,kelvin=4000,lights=placed,manual_ev100=6.90689,environment=environment)
try:
    record=lighting() if STAGE=='lighting' else study_surface() if STAGE.startswith('study') else surface()
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert unreal.EditorLoadingAndSavingUtils.save_map(world,'/Game/Maps/L_EchoProtocol_Mansion_Landscape')
    (ROOT/f'AI/gallery_{STAGE}_settings.json').write_text(json.dumps(record,indent=2)+'\n')
    runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    unreal.log(f'[MansionGallery] Saved {STAGE}')
except Exception:unreal.log_error(traceback.format_exc())
finally:unreal.SystemLibrary.quit_editor()
