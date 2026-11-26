"""Install the sourced assets and exact-size sample in a separate Unreal map."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import traceback
import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
STAGE = ROOT/'SourceArt/MansionPilot'
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Pilot'
PACKAGES = '/Game/EchoProtocol/Mansion/Pilot'
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
STATIC = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
V = unreal.Vector


def add(cls, point, label, rot=None):
    actor = SCENE.spawn_actor_from_class(cls, V(*point), rot or unreal.Rotator())
    assert actor, label
    actor.set_actor_label(label)
    actor.set_folder_path('Mansion/Pilot')
    return actor


def import_asset(source, package, options=None):
    parent,name = package.rsplit('/',1)
    task = unreal.AssetImportTask()
    task.filename = str(source)
    task.destination_path = parent
    task.destination_name = name
    task.save = False
    task.automated = True
    task.replace_existing = True
    if options:
        task.options = options
    TOOLS.import_asset_tasks([task])
    asset = LIB.load_asset(package)
    assert asset, package
    return asset


def provenance(asset, source, license, tags):
    for key,value in dict(AI_Source=source,AI_License=license,AI_Tags=tags,
                          AI_Desc='豪宅測試段：原尺寸對縫與通行檢查').items():
        LIB.set_metadata_tag(asset,key,value)
    assert LIB.save_loaded_asset(asset), asset.get_path_name()


def material(slot, slug, repeat_m, use_world=False, strength=.01):
    source_dir = STAGE/'textures'/slug
    info = json.loads((source_dir/'source.json').read_text())
    folder = '/Game/Assets/PolyHaven/MansionFinishes/Pilot/'+slug
    master = LIB.load_asset('/Game/Assets/Surfaces/M_Surface_Master')
    params = {}
    for channel,(param,suffix) in {'diff':('BaseColor','D'),'nor_dx':('NormalMap','N'),'rough':('RoughnessMap','R')}.items():
        item = info['maps'][channel]
        source = source_dir/item['file']
        assert sha256(source.read_bytes()).hexdigest()==item['sha256']
        texture = import_asset(source,f'{folder}/T_Pilot{slot}_{suffix}')
        texture.set_editor_property('srgb',suffix=='D')
        if suffix=='N':
            texture.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
            texture.set_editor_property('flip_green_channel',False)
        if suffix=='R':
            texture.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
        provenance(texture,info['source'],info['license'],'mansion, scan, pilot')
        params[param]=texture
    name = 'MI_Pilot'+slot
    instance = LIB.load_asset(f'{folder}/{name}') if LIB.does_asset_exist(f'{folder}/{name}') else TOOLS.create_asset(
        name,folder,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    EDIT.set_material_instance_parent(instance,master)
    EDIT.update_material_instance(instance)
    params['SecondaryColor']=params['BaseColor']
    for key,value in params.items():
        EDIT.set_material_instance_texture_parameter_value(instance,key,value)
    names = {str(x) for x in EDIT.get_scalar_parameter_names(master)}
    for key,value in {
        'RealSizeMeters':repeat_m,'UseWorldXY':float(use_world),'DirtMaskStrength':strength,'SecondaryBlend':.0,
        'MacroStrength':.035,'MacroColorStrength':.025,'MacroRoughnessStrength':.06,'GrimeStrength':.025,
        'Metallic':.38 if slot=='Metal' else 0,
    }.items():
        if key in names:
            EDIT.set_material_instance_scalar_parameter_value(instance,key,value)
    EDIT.update_material_instance(instance)
    for key,value in params.items():
        assert EDIT.get_material_instance_texture_parameter_value(instance,key)==value,key
    provenance(instance,info['source'],info['license'],'mansion, scan, pilot, surface')
    return instance


def glass():
    name='M_PilotClearGlass'
    value=LIB.load_asset(f'{PACKAGES}/{name}') if LIB.does_asset_exist(f'{PACKAGES}/{name}') else TOOLS.create_asset(
        name,PACKAGES,unreal.Material,unreal.MaterialFactoryNew())
    EDIT.delete_all_material_expressions(value)
    value.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT)
    value.set_editor_property('two_sided',True)
    value.set_editor_property('translucency_lighting_mode',unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    for index,(label,amount,prop) in enumerate((
        ('Opacity',.18,unreal.MaterialProperty.MP_OPACITY),
        ('Roughness',.12,unreal.MaterialProperty.MP_ROUGHNESS),
        ('Specular',.58,unreal.MaterialProperty.MP_SPECULAR),
    )):
        expression=EDIT.create_material_expression(value,unreal.MaterialExpressionScalarParameter,-350,index*150)
        expression.set_editor_property('parameter_name',label)
        expression.set_editor_property('default_value',amount)
        assert EDIT.connect_material_property(expression,'',prop)
    expression=EDIT.create_material_expression(value,unreal.MaterialExpressionVectorParameter,-350,-150)
    expression.set_editor_property('parameter_name','Tint')
    expression.set_editor_property('default_value',unreal.LinearColor(.21,.27,.30,1))
    assert EDIT.connect_material_property(expression,'',unreal.MaterialProperty.MP_BASE_COLOR)
    EDIT.recompile_material(value)
    assert LIB.save_loaded_asset(value)
    return value


def add_mesh(mesh, point, label, materials=(), rot=None):
    actor = add(unreal.StaticMeshActor,point,label,rot)
    c = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert c.set_static_mesh(mesh), label
    c.set_collision_profile_name('BlockAll')
    for idx,value in enumerate(materials):
        c.set_material(idx,value)
    return actor


def sourced_prop(manifest,id,target,yaw=0):
    item = next(row for row in manifest if row['id']==id and row['size_cm'] and row['license']=='CC0-1.0')
    mesh = LIB.load_asset(item['path'])
    assert mesh
    bounds=mesh.get_bounding_box()
    p=target[0]-(bounds.min.x+bounds.max.x)/2,target[1]-(bounds.min.y+bounds.max.y)/2,target[2]-bounds.min.z
    a=add_mesh(mesh,p,id,rot=unreal.Rotator(yaw=yaw))
    a.tags=['PilotProvider']
    return a, item


def install():
    if LIB.does_asset_exist(MAP):
        assert LEVELS.load_level(MAP), MAP
    else:
        assert LEVELS.new_level(MAP,is_partitioned_world=False), MAP
    world = EDITOR.get_editor_world()
    assert world.get_name()==MAP.rsplit('/',1)[-1]
    for a in SCENE.get_all_level_actors():
        if 'MansionPilot' in tuple(str(t) for t in a.tags):
            SCENE.destroy_actor(a)
    ws=world.get_world_settings()
    ws.set_editor_property('default_game_mode',unreal.load_class(None,'/Script/Faultline.EchoTraversalMode'))
    ws.set_editor_property('kill_z',-900)
    materials = dict([
        ('Plaster',material('Plaster','white_plaster_02',2.0)),
        ('Concrete',material('Concrete','smooth_concrete_floor',2.0)),
        ('Metal',material('Metal','metal_plate_02',1.5,strength=.04)),
    ])
    for slot,kind in {'Stone':'stone','Oak':'oak'}.items():
        mats=json.loads((AI/f'mansion_{kind}_finish.json').read_text(encoding='utf-8'))
        materials[slot]=LIB.load_asset(mats['path'])
        assert materials[slot], slot
    # Use UVs on stair risers and the door leaf, with textures repeating by metre.
    oak=materials['Oak']
    uv_oak=LIB.load_asset(f'{PACKAGES}/MI_PilotOakUV') if LIB.does_asset_exist(f'{PACKAGES}/MI_PilotOakUV') else TOOLS.create_asset(
        'MI_PilotOakUV',PACKAGES,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    EDIT.set_material_instance_parent(uv_oak,oak)
    EDIT.update_material_instance(uv_oak)
    EDIT.set_material_instance_scalar_parameter_value(uv_oak,'UseWorldXY',0)
    EDIT.update_material_instance(uv_oak)
    assert EDIT.get_material_instance_scalar_parameter_value(uv_oak,'UseWorldXY')==0
    provenance(uv_oak,'https://polyhaven.com/a/oak_wood_planks','CC0-1.0','mansion, pilot, oak joinery')

    records=[]
    for row in json.loads((STAGE/'geometry.json').read_text(encoding='utf-8')):
        name=row['name']
        tags=row['tags']
        source=row.get('source','Faultline/MansionPilot')
        is_provider='Provider' in tags
        dest=('/Game/Assets/PolyHaven/MansionPilot/Facade' if is_provider else PACKAGES) + '/' + name
        options=unreal.FbxImportUI()
        options.set_editor_property('import_mesh',True)
        options.set_editor_property('import_materials',False)
        options.set_editor_property('import_textures',False)
        options.set_editor_property('automated_import_should_detect_type',False)
        options.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
        opt=options.static_mesh_import_data
        opt.set_editor_property('generate_lightmap_u_vs',False)
        opt.set_editor_property('auto_generate_collision',False)
        opt.set_editor_property('combine_meshes',True)
        mesh=import_asset(STAGE/f'meshes/{name}.fbx',dest,options)
        body=mesh.get_editor_property('body_setup')
        assert body, name
        if 'Door' in tags and 'Leaf' in tags:
            if STATIC.get_simple_collision_count(mesh)==0:
                assert STATIC.add_simple_collisions(mesh,unreal.ScriptCollisionShapeType.BOX)>=0
            body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
        else:
            body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        slot = uv_oak if row['material']=='Oak' and not any(t=='Slab' for t in tags) else materials[row['material']]
        for idx,_ in enumerate(mesh.get_editor_property('static_materials')):
            mesh.set_material(idx,slot)
        provenance(mesh,source,'CC0-1.0' if is_provider else 'Project original',
                   'pilot, '+('provider original pieces' if is_provider else 'authored by Faultline'))
        rot=unreal.Rotator(yaw=110) if 'Door' in tags and 'Frame' not in tags else None
        a=add_mesh(mesh,row['origin_cm'],name,rot=rot)
        a.tags=['MansionPilot',*tags]
        if rot is not None:
            a.get_component_by_class(unreal.StaticMeshComponent).set_mobility(unreal.ComponentMobility.MOVABLE)
        size=mesh.get_bounding_box().max-mesh.get_bounding_box().min
        records.append(dict(label=name,asset=mesh.get_path_name(),scale=[1,1,1],
                            size_cm=[round(v,2) for v in (size.x,size.y,size.z)],source=source,
                            material=slot.get_path_name()))

    window=LIB.load_asset('/Game/Assets/Buildings/UrbanApartmentsFacade/SM_UrbanApartmentsFacade_WindowCenteredLarge01')
    bounds=window.get_bounding_box()
    w=add_mesh(window,(180-(bounds.min.x+bounds.max.x)/2,-17-(bounds.min.y+bounds.max.y)/2,35-bounds.min.z),
               'Pilot_PolyHaven_Window')
    w.tags=['MansionPilot','Provider','Window']
    window_component=w.get_component_by_class(unreal.StaticMeshComponent)
    glass_slots=[i for i in range(window_component.get_num_materials()) if
                 'glass' in window_component.get_material(i).get_name().lower()]
    assert glass_slots, [window_component.get_material(i).get_name() for i in range(window_component.get_num_materials())]
    for index in glass_slots:
        window_component.set_material(index,glass())
    # The review window faces the shallow sample terrace.
    start=add(unreal.PlayerStart,(220,180,94),'Pilot start',unreal.Rotator(yaw=8))
    start.tags=['MansionPilot']
    sun=add(unreal.DirectionalLight,(0,0,1500),'Pilot afternoon sun',unreal.Rotator(pitch=-28,yaw=54))
    light=sun.get_component_by_class(unreal.DirectionalLightComponent)
    light.set_editor_property('atmosphere_sun_light',True)
    light.set_editor_property('intensity',10.0)
    light.set_editor_property('use_temperature',True)
    light.set_editor_property('temperature',6100.0)
    sky=add(unreal.SkyLight,(0,0,400),'Pilot sky bounce')
    skylight=sky.get_component_by_class(unreal.SkyLightComponent)
    skylight.set_editor_property('intensity',.75)
    skylight.set_editor_property('real_time_capture',True)
    atm=add(unreal.SkyAtmosphere,(0,0,0),'Pilot sky atmosphere')
    for a in (sun,sky,atm):
        a.tags=['MansionPilot']
    for i,(x,y,z,lux) in enumerate(((220,220,315,350),(745,264,329,180),(751,269,675,210),
                                   (310,200,-48,340),(210,530,310,440),(210,530,690,400))):
        lamp=add(unreal.RectLight,(x,y,z),f'Pilot bounced fill {i+1}',unreal.Rotator(pitch=-90))
        lamp.tags=['MansionPilot']
        light=lamp.get_component_by_class(unreal.RectLightComponent)
        light.set_editor_property('source_width',140)
        light.set_editor_property('source_height',105)
        light.set_editor_property('intensity',lux)
        light.set_editor_property('attenuation_radius',440)
        light.set_editor_property('use_temperature',True)
        light.set_editor_property('temperature',5550 if z>=0 else 4750)

    manifest=json.loads((AI/'asset_manifest.json').read_text(encoding='utf-8'))['assets']
    for id,point,yaw in (
        ('modern_arm_chair_01_1k',(120,610,0),15),
        ('modern_coffee_table_01_1k',(239,566,0),0),
        ('potted_plant_02_1k',(348,593,0),0),
        ('planter_box_02_1k',(24,-205,-1),0),
        ('planter_box_02_1k',(161,-430,-1),0),
        ('planter_box_02_1k',(-109,-448,-1),0),
        ('shrub_04_1k',(-63,-582,-1),0),
    ):
        if not any(r['id']==id and r['size_cm'] and r['license']=='CC0-1.0' for r in manifest):
            continue
        prop, row=sourced_prop(manifest,id,point,yaw)
        prop.tags=['MansionPilot','Provider']
        records.append(dict(label=id,asset=row['path'],source=row['source'],size_cm=row['size_cm'],scale=[1,1,1]))

    assert LEVELS.save_current_level()
    (AI/'mansion_pilot_install.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    unreal.log('[MansionPilot] Installed and saved')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
