"""Import user-dropped Meshy files; never place them automatically in a level."""
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import time
import traceback
import zipfile

import unreal

ROOT = Path(unreal.Paths.project_dir()).resolve()
INBOX = ROOT / 'AI/meshy'
INDEX = INBOX / 'import_index.json'
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
KNOWN = {'Anxious_Adventurer': 'Adventurer', 'Gilded_Clockwork_Owl': 'ClockworkOwl', 'Observer_Spy': 'ObserverSpy'}
RUNNING = False


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def load_index():
    return json.loads(INDEX.read_text(encoding='utf8')) if INDEX.exists() else {}


def save_index(index):
    tmp = INDEX.with_suffix('.tmp')
    tmp.write_text(json.dumps(index, ensure_ascii=False, indent=2)+'\n', encoding='utf8')
    tmp.replace(INDEX)


def archive_extract(path, directory):
    directory.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() != '.zip':
        dest = directory/path.name
        if not dest.exists(): shutil.copy2(path, dest)
        return dest
    with zipfile.ZipFile(path) as z:
        names = set()
        for entry in z.infolist():
            name = Path(entry.filename.replace('\\', '/')).name
            if Path(name).suffix.lower() not in ('.fbx','.glb','.png','.jpg','.jpeg'): continue
            if name.lower() in names: raise ValueError('Archive contains ambiguous repeated file names')
            names.add(name.lower())
            dest = directory/name
            if dest.exists() and dest.stat().st_size == entry.file_size: continue
            with z.open(entry) as src, dest.open('wb') as output: shutil.copyfileobj(src, output)
    models = [p for p in directory.iterdir() if p.suffix.lower() in ('.glb','.fbx')]
    if len(models)!=1: raise ValueError('Expected exactly one model per archive')
    return models[0]


def tag(asset, source, hash_value, license_note, size=None):
    for key,value in {'AI_Source':'Meshy user-authorized export', 'AI_OriginalName':source.name,
                      'AI_OriginalId':'meshy/'+hash_value, 'AI_License':license_note,'AI_Creator':'Meshy',
                      'AI_Tags':'meshy, user supplied, game asset','AI_Desc':asset.get_name()}.items():
        LIB.set_metadata_tag(asset,key,value)
    if size: LIB.set_metadata_tag(asset,'AI_SizeCm',json.dumps(size))
    if isinstance(asset,unreal.Texture2D): asset.set_editor_property('max_texture_size',2048)
    if not LIB.save_loaded_asset(asset,False): raise RuntimeError('Could not save '+asset.get_path_name())


def import_file(file, folder, name, options=None):
    path = folder+'/'+name
    if not LIB.does_asset_exist(path):
        job = unreal.AssetImportTask()
        job.filename = str(file)
        job.destination_path = folder
        job.destination_name = name
        job.automated=True
        job.replace_existing=False
        job.save=False
        if options: job.options=options
        TOOLS.import_asset_tasks([job])
    asset=LIB.load_asset(path)
    if not asset: raise RuntimeError('Failed import: '+path)
    return asset


def material_for(source, folder, slug, skin):
    paths = {suffix: source.with_name(source.stem+end+'.png') for suffix,end in [('D',''),('N','_normal'),('M','_metallic'),('R','_roughness')]}
    if not paths['D'].exists(): return None
    name='M_Meshy_'+slug
    mat=LIB.load_asset(folder+'/'+name) if LIB.does_asset_exist(folder+'/'+name) else TOOLS.create_asset(name,folder,unreal.Material,unreal.MaterialFactoryNew())
    mat.set_editor_property('used_with_skeletal_mesh',skin)
    EDIT.delete_all_material_expressions(mat)
    definitions=[('D','MP_BASE_COLOR','RGB',True,'TC_DEFAULT','SAMPLERTYPE_COLOR'),
                 ('N','MP_NORMAL','RGB',False,'TC_NORMALMAP','SAMPLERTYPE_NORMAL'),
                 ('M','MP_METALLIC','R',False,'TC_MASKS','SAMPLERTYPE_MASKS'),
                 ('R','MP_ROUGHNESS','R',False,'TC_MASKS','SAMPLERTYPE_MASKS')]
    for i,(suffix,channel,output,srgb,compression,sampler) in enumerate(definitions):
        if not paths[suffix].exists(): continue
        tex=import_file(paths[suffix],folder,'T_Meshy_'+slug+'_'+suffix)
        tex.set_editor_property('srgb',srgb)
        tex.set_editor_property('compression_settings',getattr(unreal.TextureCompressionSettings,compression))
        if suffix=='N': tex.set_editor_property('flip_green_channel',True)
        sample=EDIT.create_material_expression(mat,unreal.MaterialExpressionTextureSampleParameter2D,-500,i*200)
        sample.set_editor_property('parameter_name',suffix)
        sample.set_editor_property('texture',tex)
        sample.set_editor_property('sampler_type',getattr(unreal.MaterialSamplerType,sampler))
        if not EDIT.connect_material_property(sample,output,getattr(unreal.MaterialProperty,channel)): raise RuntimeError(channel)
    EDIT.recompile_material(mat)
    name='MI_Meshy_'+slug
    inst=LIB.load_asset(folder+'/'+name) if LIB.does_asset_exist(folder+'/'+name) else TOOLS.create_asset(name,folder,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    EDIT.set_material_instance_parent(inst,mat)
    EDIT.update_material_instance(inst)
    return inst


def import_glb(model, folder):
    pipeline=unreal.InterchangeGenericAssetsPipeline()
    pipeline.get_editor_property('animation_pipeline').set_editor_property('import_animations',True)
    params=unreal.ImportAssetParameters()
    params.set_editor_property('is_automated',True)
    params.set_editor_property('override_pipelines',[unreal.SoftObjectPath(pipeline.get_path_name())])
    manager=unreal.InterchangeManager.get_interchange_manager_scripted()
    if not manager.import_asset(folder,unreal.InterchangeManager.create_source_data(str(model)),params): raise RuntimeError('GLB import failed')


def rename_asset(asset, path):
    if asset.get_path_name().split('.')[0]==path: return asset
    if LIB.does_asset_exist(path): return LIB.load_asset(path)
    if not LIB.rename_asset(asset.get_path_name(),path): raise RuntimeError('Rename failed '+path)
    return LIB.load_asset(path)


def process(path, hash_value):
    slug=next((v for k,v in KNOWN.items() if k in path.name),None) or re.sub('[^a-zA-Z0-9_]+','_',path.stem)[:80]+'_'+hash_value[:8]
    if 'One_original_low_poly_treasure_chest' in path.name and LIB.does_asset_exist('/Game/Assets/Meshy/Props/TreasureChest/SM_Meshy_TreasureChest'):
        return {'state':'imported','folder':'/Game/Assets/Meshy/Props/TreasureChest','existing':True}
    folder='/Game/Assets/Meshy/Inbox/'+slug
    stage=ROOT/'SourceArt/Meshy/Inbox'/slug
    source=archive_extract(path,stage/'Original')
    prepared=stage/'Prepared'
    prepared.mkdir(exist_ok=True)
    mode='adventurer' if slug=='Adventurer' else 'spy' if slug=='ObserverSpy' else 'static'
    copy=prepared/(slug+('.glb' if mode!='static' else '.fbx'))
    report_path=prepared/'preparation.json'
    if mode=='static' and source.suffix.lower()=='.glb' and not report_path.exists():
        # GLB has its own embedded PBR material. Do not convert it to FBX and discard maps.
        report_path.write_text(json.dumps({'use_original':True,'mode':'static','preserves_embedded_material':True}),encoding='utf8')
    if not report_path.exists():
        config=json.loads((INBOX/'settings.json').read_text(encoding='utf8'))
        result=subprocess.run([config['blender'],'-b','--python',str(ROOT/'AI/scripts/meshy_inbox_prepare.py'),'--',str(source),str(copy),mode],capture_output=True,text=True,timeout=900,creationflags=0x08000000)
        (prepared/'prepare.log').write_text(result.stdout+result.stderr,encoding='utf8')
        if result.returncode or not report_path.exists(): raise RuntimeError('Model preparation failed; see '+str(prepared/'prepare.log'))
    report=json.loads(report_path.read_text(encoding='utf8'))
    if report.get('use_original'): copy=source
    if not copy.exists(): raise RuntimeError('Missing processed model '+str(copy))
    if copy.suffix.lower()=='.glb':
        if not any(LIB.does_asset_exist(folder+'/'+prefix+'Meshy_'+slug) for prefix in ['SK_','SM_']): import_glb(copy,folder)
    else:
        options=unreal.FbxImportUI()
        options.set_editor_property('automated_import_should_detect_type',bool(report.get('use_original')))
        options.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
        options.set_editor_property('import_materials',False)
        options.set_editor_property('import_textures',False)
        options.static_mesh_import_data.set_editor_property('combine_meshes',True)
        import_file(copy,folder,'SM_Meshy_'+slug,options)
    assets=[LIB.load_asset(p) for p in LIB.list_assets(folder,recursive=True)]
    meshes=[a for a in assets if isinstance(a,(unreal.StaticMesh,unreal.SkeletalMesh))]
    if len(meshes)!=1: raise RuntimeError('Expected one mesh: '+str([m.get_name() for m in meshes]))
    mesh=meshes[0]
    skeletal=isinstance(mesh,unreal.SkeletalMesh)
    mesh=rename_asset(mesh,folder+('/SK_Meshy_' if skeletal else '/SM_Meshy_')+slug)
    mat=material_for(source,folder,slug,skeletal)
    if mat:
        if skeletal:
            items=mesh.get_editor_property('materials')
            for item in items: item.set_editor_property('material_interface',mat)
            mesh.set_editor_property('materials',items)
        else:
            for i,_ in enumerate(mesh.get_editor_property('static_materials')): mesh.set_material(i,mat)
    license_note='Meshy generated model; account-specific license not verified'
    sidecar=path.with_suffix('.license.json')
    if sidecar.exists(): license_note=json.loads(sidecar.read_text(encoding='utf8'))['license']
    animations=[]
    for p in LIB.list_assets(folder,recursive=True):
        asset=LIB.load_asset(p)
        if not asset or str(asset.get_class().get_name())=='ObjectRedirector': continue
        if isinstance(asset,unreal.AnimSequence):
            animations.append(asset.get_path_name())
        tag(asset,path,hash_value,license_note,report.get('size_cm') if asset==mesh else None)
    result={'state':'imported','folder':folder,'mesh':mesh.get_path_name(),'animations':animations,'license':license_note,'preparation':report}
    credits=ROOT/'CREDITS.md'
    marker='Meshy import '+hash_value
    if credits.exists() and marker not in credits.read_text(encoding='utf-8-sig'):
        with credits.open('a',encoding='utf8') as f: f.write(f'\n- {marker}: `{path.name}` → `{mesh.get_path_name()}`; {license_note}. Generated with Meshy.\n')
    unreal.log('[MeshyInbox] Imported '+path.name)
    return result


def scan(only=None):
    global RUNNING
    if RUNNING: return
    RUNNING=True
    try:
        INBOX.mkdir(exist_ok=True)
        index=load_index()
        for path in sorted(INBOX.iterdir()):
            if path.suffix.lower() not in ('.zip','.glb','.fbx') or not path.is_file(): continue
            if only and only not in path.name: continue
            stat=path.stat()
            if time.time()-stat.st_mtime<10: continue
            key=path.name
            old=index.get(key,{})
            if old.get('size')==stat.st_size and old.get('mtime_ns')==stat.st_mtime_ns and old.get('state') in ('imported','failed'): continue
            hash_value=digest(path)
            try:
                duplicate=next((r for name,r in index.items() if name!=key and r.get('sha256')==hash_value and r.get('state')=='imported'),None)
                row=dict(duplicate,existing=True) if duplicate else process(path,hash_value)
            except Exception:
                row={'state':'failed','error':traceback.format_exc()}
                unreal.log_error(row['error'])
            index[key]=dict(row,size=stat.st_size,mtime_ns=stat.st_mtime_ns,sha256=hash_value)
            save_index(index)
        # Rebuild the manifest after any successful update. Importing assets does not alter maps.
        if any(r.get('state')=='imported' for r in index.values()):
            import runpy
            runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'))['export_manifest']()
        return index
    finally: RUNNING=False

