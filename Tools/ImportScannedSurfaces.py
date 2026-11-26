import unreal, json, os
root='D:/Projects/Faultline/SourceArt/PolyHaven'
rows=json.load(open(root+'/manifest.json',encoding='utf-8-sig'))
lib=unreal.MaterialEditingLibrary
assets=unreal.AssetToolsHelpers.get_asset_tools()
mats={}
for aid in ['asphalt_02','concrete_floor','brick_pavement_02']:
    dest='/Game/Materials/Scanned/'+aid
    textures={}
    for row in [r for r in rows if r['asset']==aid]:
        name=os.path.splitext(os.path.basename(row['file']))[0]
        tex=unreal.load_asset(dest+'/'+name)
        if not tex:
            task=unreal.AssetImportTask()
            task.filename=row['file']; task.destination_path=dest; task.automated=True; task.save=True
            assets.import_asset_tasks([task])
            tex=unreal.load_asset(dest+'/'+name)
        if row['map']=='nor_dx':
            tex.set_editor_property('srgb',False)
            tex.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
        elif row['map']=='Rough':
            tex.set_editor_property('srgb',False)
        unreal.EditorAssetLibrary.save_loaded_asset(tex)
        textures[row['map']]=tex
    name='M_'+aid
    mat=unreal.load_asset(dest+'/'+name)
    if True:
        if not mat: mat=assets.create_asset(name,dest,unreal.Material,unreal.MaterialFactoryNew())
        lib.delete_all_material_expressions(mat)
        pos=lib.create_material_expression(mat,unreal.MaterialExpressionWorldPosition,-700,0)
        mask=lib.create_material_expression(mat,unreal.MaterialExpressionComponentMask,-500,0)
        mask.set_editor_property('r',True); mask.set_editor_property('g',True); mask.set_editor_property('b',False); mask.set_editor_property('a',False)
        lib.connect_material_expressions(pos,'',mask,'Input')
        div=lib.create_material_expression(mat,unreal.MaterialExpressionDivide,-350,0)
        div.set_editor_property('const_b',200.0)
        lib.connect_material_expressions(mask,'',div,'A')
        for i,(key,prop,sampler) in enumerate([('Diffuse',unreal.MaterialProperty.MP_BASE_COLOR,unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),('nor_dx',unreal.MaterialProperty.MP_NORMAL,unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),('Rough',unreal.MaterialProperty.MP_ROUGHNESS,unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)]):
            node=lib.create_material_expression(mat,unreal.MaterialExpressionTextureSample,0,i*240)
            node.set_editor_property('texture',textures[key]); node.set_editor_property('sampler_type',sampler)
            lib.connect_material_expressions(div,'',node,'Coordinates')
            lib.connect_material_property(node,'RGB' if key!='Rough' else 'R',prop)
        lib.recompile_material(mat)
        unreal.EditorAssetLibrary.save_loaded_asset(mat)
    mats[aid]=mat
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sub.get_all_level_actors():
    n=a.get_actor_label()
    comp=a.get_component_by_class(unreal.StaticMeshComponent)
    if comp:
        if n=='Plaza | playable ground': comp.set_material(0,mats['brick_pavement_02'])
        elif n in ['West avenue','East avenue','North cross street','South cross street']: comp.set_material(0,mats['asphalt_02'])
        elif n.startswith('Cover planter'): comp.set_material(0,mats['concrete_floor'])
    if isinstance(a,unreal.PlayerStart):
        tags=list(a.tags)
        for tag in ['BLUE','RED']:
            if unreal.Name(tag) not in tags: tags.append(unreal.Name(tag))
        a.tags=tags
    if n=='Faultline | starter rifle': a.set_actor_location(unreal.Vector(-4750,-6000,0),False,False)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log('[ScannedArt] Imported 9 textures, applied 3 CC0 materials; fixed spawn tags and pickup approach')

