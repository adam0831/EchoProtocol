"""Import the estate's original floor plans and enable the verified entry option."""

from pathlib import Path
import re
import shutil
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
PACKAGE = '/Game/EchoProtocol/Game'
DATA = f'{PACKAGE}/DA_EchoBriefing'
LIB = unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
PHASE = re.search(r'-EchoBriefingInstall=(plan|front)', unreal.SystemLibrary.get_command_line())[1]


def create_data():
    if LIB.does_asset_exist(DATA):
        return LIB.load_asset(DATA)
    factory = unreal.DataAssetFactory()
    factory.set_editor_property('data_asset_class', unreal.EchoBriefingData)
    return TOOLS.create_asset('DA_EchoBriefing', PACKAGE, unreal.EchoBriefingData, factory)


def import_page(title, key):
    name = f'T_EchoBriefing_{key}_D'
    path = f'{PACKAGE}/{name}'
    if not LIB.does_asset_exist(path):
        source = ROOT / 'Saved/EchoBriefingImport' / f'{name}.png'
        source.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / 'docs/floorplans' / f'Mansion_{key}.png', source)
        task = unreal.AssetImportTask()
        task.set_editor_property('filename', str(source))
        task.set_editor_property('destination_path', PACKAGE)
        task.set_editor_property('destination_name', name)
        task.set_editor_property('automated', True)
        task.set_editor_property('replace_existing', False)
        task.set_editor_property('save', False)
        TOOLS.import_asset_tasks([task])
    texture = LIB.load_asset(path)
    assert isinstance(texture, unreal.Texture2D), path
    texture.set_editor_property('srgb', True)
    texture.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    texture.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI)
    texture.set_editor_property('never_stream', True)
    LIB.set_metadata_tag(texture,'Source','Original Echo Protocol floor plan in docs/floorplans')
    assert LIB.save_loaded_asset(texture, False)
    page = unreal.EchoBriefingPage()
    page.set_editor_property('title', title)
    page.set_editor_property('image', texture)
    return page


try:
    asset = create_data()
    assert isinstance(asset, unreal.EchoBriefingData), DATA
    if PHASE == 'plan':
        pages = [import_page(title, key) for title, key in (
            ('Basement', 'B1'), ('Ground floor', 'G'), ('Upper floor', 'F1'), ('Roof', 'R'))]
        asset.set_editor_property('pages', pages)
        asset.set_editor_property('ground_page', 1)
    else:
        assert len(asset.get_editor_property('pages')) == 4
        asset.set_editor_property('enable_front_entry', True)
    assert LIB.save_loaded_asset(asset, False)
    unreal.log(f'[EchoBriefing] Saved {PHASE}')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
