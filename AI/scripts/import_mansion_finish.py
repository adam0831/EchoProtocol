"""Stage a sourced mansion floor finish with the existing surface master."""
import hashlib
import json
import re
import runpy
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
FACTORY = unreal.AssetToolsHelpers.get_asset_tools()
MASTER = '/Game/Assets/Surfaces/M_Surface_Master'
PARAMETERS = {'diff':('D','BaseColor'),'nor_dx':('N','NormalMap'),'rough':('R','RoughnessMap')}
KINDS = {'stone':'GroundFloorMarble','tile':'BathroomTile','pavers':'TerracePavers'}


def tag(asset, source):
    LIB.set_metadata_tag(asset,'AI_Source',source['source'])
    LIB.set_metadata_tag(asset,'AI_License',source['license'])
    LIB.set_metadata_tag(asset,'AI_Tags',f"mansion, {source['description']}, seamless floor")
    LIB.set_metadata_tag(asset,'AI_Desc',f"住宅地板材質，每次重複 {source['metres']:g} 公尺")
    assert LIB.save_loaded_asset(asset), asset.get_name()


def load_map(row, source, root, folder):
    path = root/row['file']
    payload = path.read_bytes()
    assert hashlib.md5(payload).hexdigest()==row['md5'] and len(payload)==row['bytes']
    suffix, parameter = PARAMETERS[row['channel']]
    name = f"T_Mansion{source['slug']}_{suffix}"
    package = f'{folder}/{name}'
    if not LIB.does_asset_exist(package):
        task = unreal.AssetImportTask()
        task.filename = str(path)
        task.destination_path = folder
        task.destination_name = name
        task.automated = True
        FACTORY.import_asset_tasks([task])
    asset = LIB.load_asset(package)
    assert isinstance(asset,unreal.Texture2D), package
    asset.set_editor_property('srgb',suffix=='D')
    if suffix=='N':
        asset.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
        asset.set_editor_property('flip_green_channel',False)
    elif suffix=='R':
        asset.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
    tag(asset,source)
    return parameter,asset


def main():
    kind = re.search(r'-MansionFinish=(\w+)',unreal.SystemLibrary.get_command_line())[1]
    slug = KINDS[kind]
    root = ROOT/f'SourceArt/PolyHaven/MansionFinishes/{slug}'
    folder = f'/Game/Assets/PolyHaven/MansionFinishes/{slug}'
    source = json.loads((root/'source.json').read_text(encoding='utf-8'))
    assert source['kind']==kind and source['slug']==slug and source['resolution']==[2048,2048]
    assert source['source'].startswith('https://polyhaven.com/a/') and source['license']=='CC0-1.0'
    master = LIB.load_asset(MASTER)
    assert isinstance(master,unreal.Material)
    textures = dict(load_map(row,source,root,folder) for row in source['maps'])
    textures['SecondaryColor'] = textures['BaseColor']
    assert set(textures)<={str(name) for name in EDIT.get_texture_parameter_names(master)}
    name = f'MI_Mansion{slug}'
    path = f'{folder}/{name}'
    instance = LIB.load_asset(path) if LIB.does_asset_exist(path) else FACTORY.create_asset(
        name,folder,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    assert isinstance(instance,unreal.MaterialInstanceConstant)
    EDIT.set_material_instance_parent(instance,master)
    EDIT.update_material_instance(instance)
    for parameter,value in textures.items():
        EDIT.set_material_instance_texture_parameter_value(instance,parameter,value)
    scalars = dict(RealSizeMeters=source['metres'],UseWorldXY=1.0,SecondaryBlend=.04,DirtMaskStrength=.06)
    assert set(scalars)<={str(name) for name in EDIT.get_scalar_parameter_names(master)}
    for parameter,value in scalars.items():
        EDIT.set_material_instance_scalar_parameter_value(instance,parameter,value)
    EDIT.update_material_instance(instance)
    for parameter,value in textures.items():
        assert EDIT.get_material_instance_texture_parameter_value(instance,parameter)==value,parameter
    for parameter,value in scalars.items():
        assert abs(EDIT.get_material_instance_scalar_parameter_value(instance,parameter)-value)<.001,parameter
    tag(instance,source)
    receipt = dict(source=source['source'],license=source['license'],path=instance.get_path_name(),
                   resolution=source['resolution'],parent=master.get_path_name(),parameters=scalars,
                   textures={parameter:asset.get_path_name() for parameter,asset in textures.items()},
                   scope='Material preview only. The room floor pieces are pending.')
    out = AI/f'mansion_{kind}_finish.json'
    pending = out.with_suffix('.tmp')
    pending.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    pending.replace(out)
    unreal.log(f"[MansionFinish] Saved {kind} material at {source['metres']:g} m")


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
