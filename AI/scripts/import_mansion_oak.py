"""Stage the measured source oak floor without assigning it to the mansion map."""
import hashlib
import json
import runpy
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
SOURCE = ROOT/'SourceArt/PolyHaven/MansionFinishes/BedroomOak'
FOLDER = '/Game/Assets/PolyHaven/MansionFinishes/BedroomOak'
MASTER = '/Game/Assets/Surfaces/M_Surface_Master'
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
FACTORY = unreal.AssetToolsHelpers.get_asset_tools()
PARAMETERS = {'diff':('D','BaseColor'),'nor_dx':('N','NormalMap'),'rough':('R','RoughnessMap')}


def tag(asset, source):
    LIB.set_metadata_tag(asset,'AI_Source',source['source'])
    LIB.set_metadata_tag(asset,'AI_License',source['license'])
    LIB.set_metadata_tag(asset,'AI_Tags','oak, bedroom flooring, mansion, finished wood')
    LIB.set_metadata_tag(asset,'AI_Desc','臥室用霧面橡木板，每次重複 1.2 公尺')
    assert LIB.save_loaded_asset(asset)


def load_map(row, source):
    path = SOURCE/row['file']
    payload = path.read_bytes()
    assert hashlib.md5(payload).hexdigest()==row['md5'] and len(payload)==row['bytes']
    suffix, parameter = PARAMETERS[row['channel']]
    name = f'T_MansionBedroomOak_{suffix}'
    package = f'{FOLDER}/{name}'
    if not LIB.does_asset_exist(package):
        task = unreal.AssetImportTask()
        task.filename = str(path)
        task.destination_path = FOLDER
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
    source = json.loads((SOURCE/'source.json').read_text(encoding='utf-8'))
    assert source['id']=='oak_wood_planks' and source['metres']==1.2 and source['resolution']==2048
    master = LIB.load_asset(MASTER)
    assert isinstance(master,unreal.Material)
    texture_names = {str(name) for name in EDIT.get_texture_parameter_names(master)}
    scalar_names = {str(name) for name in EDIT.get_scalar_parameter_names(master)}
    assert {'BaseColor','NormalMap','RoughnessMap','SecondaryColor'}<=texture_names, texture_names
    assert {'RealSizeMeters','UseWorldXY','SecondaryBlend','DirtMaskStrength'}<=scalar_names, scalar_names
    textures = dict(load_map(row,source) for row in source['maps'])
    textures['SecondaryColor'] = textures['BaseColor']
    name = 'MI_MansionBedroomOak'
    asset_path = f'{FOLDER}/{name}'
    instance = LIB.load_asset(asset_path) if LIB.does_asset_exist(asset_path) else FACTORY.create_asset(
        name,FOLDER,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    assert isinstance(instance,unreal.MaterialInstanceConstant)
    EDIT.set_material_instance_parent(instance,master)
    EDIT.update_material_instance(instance)
    for parameter,value in textures.items():
        EDIT.set_material_instance_texture_parameter_value(instance,parameter,value)
    scalars = dict(RealSizeMeters=source['metres'],UseWorldXY=1.0,SecondaryBlend=.05,DirtMaskStrength=.08)
    for parameter,value in scalars.items():
        EDIT.set_material_instance_scalar_parameter_value(instance,parameter,value)
    EDIT.update_material_instance(instance)
    for parameter,value in textures.items():
        assert EDIT.get_material_instance_texture_parameter_value(instance,parameter)==value, parameter
    for parameter,value in scalars.items():
        assert abs(EDIT.get_material_instance_scalar_parameter_value(instance,parameter)-value)<.001, parameter
    tag(instance,source)
    receipt = dict(source=source['source'],license=source['license'],path=instance.get_path_name(),
                   resolution=source['resolution'],parent=master.get_path_name(),parameters=scalars,
                   textures={parameter:asset.get_path_name() for parameter,asset in textures.items()},
                   scope='Ready to fit once bedroom floor meshes are in the mansion.')
    (AI/'mansion_oak_finish.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    unreal.log('[MansionOak] Saved verified 2K oak with a 1.2 m repeat via M_Surface_Master')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
