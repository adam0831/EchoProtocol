"""Restore the official wire opacity missing from the provider's JPEG glTF."""
from pathlib import Path

import unreal

root = Path(unreal.Paths.project_dir())
folder = '/Game/Assets/PolyHaven/Props/modular_chainlink_fence'
source = root / 'SourceArt/PolyHaven/AssetRecovery/modular_chainlink_fence/textures'
library = unreal.EditorAssetLibrary
editor = unreal.MaterialEditingLibrary
license_url = 'https://polyhaven.com/a/modular_chainlink_fence'

wire_paths = [path for path in library.list_assets(folder, recursive=True) if path.endswith('/modular_chainlink_fence_wire.modular_chainlink_fence_wire')]
assert len(wire_paths) == 1
wire = library.load_asset(wire_paths[0])
parameters = {str(parameter): parameter for parameter in editor.get_texture_parameter_names(wire)}
parameter = parameters['BaseColorTexture']

texture_path = folder + '/T_ChainlinkWire_ColorOpacity'
if not library.does_asset_exist(texture_path):
    task = unreal.AssetImportTask()
    task.filename = str(source / 'T_ChainlinkWire_ColorOpacity.png')
    task.destination_path = folder
    task.automated = True
    task.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
texture = library.load_asset(texture_path)
assert isinstance(texture, unreal.Texture2D)
assert not texture.get_editor_property('compression_no_alpha')
library.set_metadata_tag(texture, 'AI_Source', license_url)
library.set_metadata_tag(texture, 'AI_License', 'CC0-1.0')
assert library.save_loaded_asset(texture)

editor.set_material_instance_texture_parameter_value(wire, parameter, texture)
if editor.get_material_instance_texture_parameter_value(wire, parameter) != texture:
    values = wire.get_editor_property('texture_parameter_values')
    matched = 0
    for value in values:
        if str(value.parameter_info.name) == 'BaseColorTexture':
            value.parameter_value = texture
            matched += 1
    assert matched == 1, 'Expected one glTF base color texture override'
    wire.set_editor_property('texture_parameter_values', values)
editor.update_material_instance(wire)
assert library.save_loaded_asset(wire)
assert editor.get_material_instance_texture_parameter_value(wire, parameter) == texture
unreal.log('[FenceOpacity] Restored official color and opacity on the shared wire material.')
unreal.SystemLibrary.quit_editor()
