"""Install a tested hardscape set in the saved mansion landscape."""

import json
from pathlib import Path
import re
import runpy
import traceback
import unreal

ROOT = Path(unreal.Paths.project_dir())
SOURCE = ROOT/'SourceArt/MansionHardscape'
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
PACKAGE = '/Game/EchoProtocol/Mansion/Hardscape'
STAGE = re.search(r'-HardscapeStage=(drive|walk|helipad)',unreal.SystemLibrary.get_command_line())[1]
LIB = unreal.EditorAssetLibrary
ED = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
V = unreal.Vector

MATERIALS = '/Game/Assets/PolyHaven/MansionFinishes/Hardscape'
COMMERCIAL = '/Game/Assets/PolyHaven/Commercial'
PILOT = '/Game/Assets/PolyHaven/MansionFinishes/Pilot'
REFERENCE_MATERIALS = {
    'court': f'{COMMERCIAL}/concrete_floor/MI_concrete_floor',
    'terrace': f'{COMMERCIAL}/concrete_floor/MI_concrete_floor',
    'curb': f'{COMMERCIAL}/concrete_wall_008/MI_concrete_wall_008',
    'coping': f'{COMMERCIAL}/concrete_wall_008/MI_concrete_wall_008',
    'helipad': f'{COMMERCIAL}/concrete_floor/MI_concrete_floor',
    'marking': f'{PILOT}/white_plaster_02/MI_PilotPlaster',
}


def landing_material(base,role):
    """Use original scan detail with an adjustable grayscale contrast for X1."""
    master_path = f'{MATERIALS}/M_HardscapeLanding'
    master = LIB.load_asset(master_path) if LIB.does_asset_exist(master_path) else None
    textures = {key:ED.get_material_instance_texture_parameter_value(base,key)
                for key in ('BaseColor','NormalMap','RoughnessMap')}
    assert all(textures.values()),role
    if master is None:
        master = TOOLS.create_asset('M_HardscapeLanding',MATERIALS,unreal.Material,unreal.MaterialFactoryNew())

        def node(kind,x,y):
            return ED.create_material_expression(master,kind,x,y)

        def scalar(name,default,x,y):
            item = node(unreal.MaterialExpressionScalarParameter,x,y)
            item.set_editor_property('parameter_name',name)
            item.set_editor_property('default_value',default)
            return item

        def wire(a,b,pin,out=''):
            assert ED.connect_material_expressions(a,out,b,pin),(a,b,pin)

        def output(item,prop,out=''):
            assert ED.connect_material_property(item,out,prop),prop

        coordinates = node(unreal.MaterialExpressionTextureCoordinate,-1300,-280)
        repeat = scalar('RepeatsPerMetre',.5,-1300,-120)
        uv = node(unreal.MaterialExpressionMultiply,-1100,-280)
        wire(coordinates,uv,'A')
        wire(repeat,uv,'B')
        samples = {}
        for i,(name,sampler) in enumerate((
            ('BaseColor',unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
            ('NormalMap',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),
            ('RoughnessMap',unreal.MaterialSamplerType.SAMPLERTYPE_MASKS),
        )):
            item = node(unreal.MaterialExpressionTextureSampleParameter2D,-850,i*230-330)
            item.set_editor_property('parameter_name',name)
            item.set_editor_property('texture',textures[name])
            item.set_editor_property('sampler_type',sampler)
            wire(uv,item,'')
            samples[name] = item
        neutral = node(unreal.MaterialExpressionDesaturation,-590,-330)
        wire(samples['BaseColor'],neutral,'')
        fraction = ED.get_material_expression_input_names(neutral)[1]
        wire(scalar('Neutralize',1.,-800,-485),neutral,fraction)
        contrast = node(unreal.MaterialExpressionMultiply,-320,-330)
        wire(neutral,contrast,'A')
        wire(scalar('ColorGain',.53,-560,-550),contrast,'B')
        color = node(unreal.MaterialExpressionAdd,-80,-330)
        wire(contrast,color,'A')
        wire(scalar('PaintLift',.015,-320,-530),color,'B')
        output(color,unreal.MaterialProperty.MP_BASE_COLOR)
        output(samples['NormalMap'],unreal.MaterialProperty.MP_NORMAL)
        output(samples['RoughnessMap'],unreal.MaterialProperty.MP_ROUGHNESS,'R')
        ED.recompile_material(master)
        LIB.set_metadata_tag(master,'AI_Source','https://polyhaven.com/textures')
        LIB.set_metadata_tag(master,'AI_License','CC0-1.0')
        assert LIB.save_loaded_asset(master)
    name = 'MI_LandingMark' if role=='marking' else 'MI_LandingConcrete'
    path = f'{MATERIALS}/{name}'
    result = LIB.load_asset(path) if LIB.does_asset_exist(path) else None
    if not result:
        result = TOOLS.create_asset(name,MATERIALS,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    ED.set_material_instance_parent(result,master)
    ED.update_material_instance(result)
    for name,texture in textures.items():
        ED.set_material_instance_texture_parameter_value(result,name,texture)
        assert ED.get_material_instance_texture_parameter_value(result,name)==texture,(role,name)
    repeat = ED.get_material_instance_scalar_parameter_value(base,'RealSizeMeters')
    ED.set_material_instance_scalar_parameter_value(result,'RepeatsPerMetre',1/max(.6,repeat))
    ED.set_material_instance_scalar_parameter_value(result,'ColorGain',1.10 if role=='marking' else .53)
    ED.set_material_instance_scalar_parameter_value(result,'PaintLift',.32 if role=='marking' else .015)
    ED.update_material_instance(result)
    slug = 'white_plaster_02' if role=='marking' else 'concrete_floor'
    LIB.set_metadata_tag(result,'AI_Source',f'https://polyhaven.com/a/{slug}')
    LIB.set_metadata_tag(result,'AI_License','CC0-1.0')
    LIB.set_metadata_tag(result,'AI_Tags','Mansion, helipad markings and field')
    assert LIB.save_loaded_asset(result)
    return result


def finish_material(role):
    if role in REFERENCE_MATERIALS:
        material = LIB.load_asset(REFERENCE_MATERIALS[role])
        assert material,role
        return landing_material(material,role) if role in ('helipad','marking') else material
    names = {'asphalt':'Asphalt','gravel':'Gravel','edge':'Rock'}
    scan = json.loads((ROOT/'AI/landscape_material_sources.json').read_text(encoding='utf-8'))[names[role]]
    name = f'MI_Hardscape_{role.capitalize()}'
    asset = LIB.load_asset(f'{MATERIALS}/{name}') if LIB.does_asset_exist(f'{MATERIALS}/{name}') else None
    if not asset:
        asset = TOOLS.create_asset(name,MATERIALS,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    master = LIB.load_asset('/Game/Assets/Surfaces/M_Surface_Master')
    ED.set_material_instance_parent(asset,master)
    ED.update_material_instance(asset)
    for parameter,key in (('BaseColor','Color'),('SecondaryColor','Color'),('NormalMap','Normal'),('RoughnessMap','Roughness')):
        texture = LIB.load_asset(scan[key])
        assert texture,(role,parameter,scan[key])
        ED.set_material_instance_texture_parameter_value(asset,parameter,texture)
        assert ED.get_material_instance_texture_parameter_value(asset,parameter)==texture,(role,parameter)
    scalars = {str(k) for k in ED.get_scalar_parameter_names(master)}
    for k,value in {
        'UseWorldXY':0.,'RealSizeMeters':scan['tile_m'],'Metallic':0.,
        'DirtMaskStrength':.01,'SecondaryBlend':0.,'MacroStrength':.055,'MacroColorStrength':.04,
        'ParallaxStrength':0.,'GrimeStrength':.018,
    }.items():
        if k in scalars:
            ED.set_material_instance_scalar_parameter_value(asset,k,value)
    ED.update_material_instance(asset)
    LIB.set_metadata_tag(asset,'AI_Source',scan['source'])
    LIB.set_metadata_tag(asset,'AI_License',scan['license'])
    LIB.set_metadata_tag(asset,'AI_Tags','Mansion, exterior hardscape, realistic ground')
    assert LIB.save_loaded_asset(asset)
    return asset


def import_piece(row,materials):
    name = row['name']
    task = unreal.AssetImportTask()
    task.filename = str(SOURCE/f'{name}.fbx')
    task.destination_path = PACKAGE
    task.destination_name = name
    task.replace_existing = True
    task.automated = True
    task.save = False
    options = unreal.FbxImportUI()
    options.set_editor_property('import_mesh',True)
    options.set_editor_property('import_materials',False)
    options.set_editor_property('import_textures',False)
    options.set_editor_property('automated_import_should_detect_type',False)
    options.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
    options.static_mesh_import_data.set_editor_property('generate_lightmap_u_vs',False)
    options.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
    options.static_mesh_import_data.set_editor_property('combine_meshes',True)
    task.options = options
    TOOLS.import_asset_tasks([task])
    mesh = LIB.load_asset(f'{PACKAGE}/{name}')
    assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12,name
    body = mesh.get_editor_property('body_setup')
    body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    slots = mesh.get_editor_property('static_materials')
    assert len(slots)==(2 if row['category']=='helipad' else 1),(name,slots)
    for i,slot in enumerate(slots):
        slot_name = str(slot.get_editor_property('material_slot_name'))
        role = 'marking' if row['category']=='helipad' and slot_name.endswith('_1') else row['category']
        mesh.set_material(i,materials[role])
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/MansionHardscape')
    LIB.set_metadata_tag(mesh,'AI_License','Project original')
    LIB.set_metadata_tag(mesh,'AI_Tags','mansion, fitted outdoor hardscape')
    LIB.set_metadata_tag(mesh,'AI_Desc','Native-scale solid paving fitted to the saved estate heightfield')
    assert LIB.save_loaded_asset(mesh)
    actor = ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*row['origin']),unreal.Rotator())
    assert actor
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    actor.set_actor_label(name)
    actor.set_folder_path('Mansion/Hardscape')
    actor.tags = ['MansionHardscape',f'Hardscape_{STAGE}']


def install():
    world = EDITOR.get_editor_world()
    assert world.get_name()==MAP.rsplit('/',1)[1]
    recipe = json.loads((SOURCE/f'{STAGE}.json').read_text(encoding='utf-8'))
    suite = recipe['parts']
    stage_tag = f'Hardscape_{STAGE}'
    for actor in ACTORS.get_all_level_actors():
        if stage_tag in [str(tag) for tag in actor.tags]:
            assert ACTORS.destroy_actor(actor)
    roles = set(row['category'] for row in suite)
    if 'helipad' in roles:
        roles.add('marking')
    materials = {role:finish_material(role) for role in roles}
    for row in suite:
        import_piece(row,materials)
    assert unreal.EditorLoadingAndSavingUtils.save_map(world,MAP)
    if STAGE=='helipad':
        runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    unreal.log(f'[MansionHardscape] Saved {STAGE} with {len(suite)} fitted meshes')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
