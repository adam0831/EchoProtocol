"""Configure fitted mansion guard routes for Windows play tests."""
from pathlib import Path
import unreal

ROOT = Path(unreal.Paths.project_dir())
ASSETS = unreal.EditorAssetLibrary
SERIES = ('patrol', 'post', 'sight', 'hearing', 'curious', 'search')
V = unreal.Vector
MODEL_FOLDER = '/Game/Assets/Sketchfab/EstateGuard'
AUTHOR = 'Realistic 3d'
SOURCE = 'https://sketchfab.com/3d-models/realistic-male-police-officer-5378137d69c34df3bedf334af58a7950'
LICENSE = 'https://creativecommons.org/licenses/by/4.0/'

def route(name, points, heading, is_post=False):
    result = unreal.EchoGuardRoute()
    result.set_editor_property('name', name)
    result.set_editor_property('points', [V(*point) for point in points])
    result.set_editor_property('initial_heading', heading)
    result.set_editor_property('post', is_post)
    return result

def get_guard_assets():
    def find():
        assets = [ASSETS.load_asset(path) for path in ASSETS.list_assets(MODEL_FOLDER, recursive=True)]
        mesh = next((asset for asset in assets if isinstance(asset, unreal.SkeletalMesh)), None)
        walking = next((asset for asset in assets if isinstance(asset, unreal.AnimSequence) and 'Walk' in asset.get_name()), None)
        idle = next((asset for asset in assets if isinstance(asset, unreal.AnimSequence) and 'Idle' in asset.get_name()), None)
        return mesh, walking, idle, assets
    mesh, walking, idle, assets = find()
    if not (mesh and walking and idle):
        task = unreal.AssetImportTask()
        task.set_editor_property('filename', str(ROOT/'SourceArt/EstateGuard/EstateGuard.glb'))
        task.set_editor_property('destination_path', MODEL_FOLDER)
        task.set_editor_property('automated', True)
        task.set_editor_property('replace_existing', True)
        task.set_editor_property('save', True)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        mesh, walking, idle, assets = find()
    assert mesh and walking and idle, [(asset.get_name(),asset.get_class().get_name()) for asset in assets if asset]
    box = mesh.get_bounds()
    height_cm = box.box_extent.z*2
    assert 175 <= height_cm <= 189, height_cm
    names = {
        mesh: 'SK_EstateGuard',
        idle: 'AN_EstateGuard_Idle',
        walking: 'AN_EstateGuard_Walk',
    }
    for asset in assets:
        if isinstance(asset, unreal.Texture):
            names[asset] = 'T_EstateGuard_D'
        elif isinstance(asset, unreal.MaterialInterface) and 'Masked' not in asset.get_name():
            names[asset] = 'MI_EstateGuard' if isinstance(asset, unreal.MaterialInstance) else 'M_EstateGuard'
    for asset, name in names.items():
        if asset.get_name() != name:
            folder = asset.get_path_name().rsplit('/',1)[0]
            assert ASSETS.rename_asset(asset.get_path_name(), f'{folder}/{name}')

    for asset in assets:
        if asset:
            ASSETS.set_metadata_tag(asset, 'AI_Source', SOURCE)
            ASSETS.set_metadata_tag(asset, 'AI_License', LICENSE)
            ASSETS.set_metadata_tag(asset, 'AI_Creator', AUTHOR)
            ASSETS.set_metadata_tag(asset, 'AI_OriginalId', 'EstateGuard')
            ASSETS.set_metadata_tag(asset, 'AI_Tags', 'character, guard, uniform, human')
            ASSETS.set_metadata_tag(asset, 'AI_Desc', '宅邸警衛，授權模型與專案製作的待機和步行動畫')
            ASSETS.save_loaded_asset(asset, True)
    return mesh, walking, idle


def setup(topic, previous=False, appearance=False, published=False):
    folder = '/Game/EchoProtocol/Game' if published else '/Game/_AutoTest'
    name = 'DA_EchoGuardSettings' if published else 'DA_EchoGuardRouteTest'
    settings = ASSETS.load_asset(f'{folder}/{name}') if ASSETS.does_asset_exist(f'{folder}/{name}') else None
    if not settings:
        factory = unreal.DataAssetFactory()
        factory.set_editor_property('data_asset_class', unreal.EchoGuardSettings)
        settings = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, unreal.EchoGuardSettings, factory)
    settings.set_editor_property('features', list(SERIES[:SERIES.index(topic)+(0 if previous else 1)]))
    settings.set_editor_property('routes', [
        route('Gallery', ((710,1150,1),(1380,1150,1),(1940,1150,1),(1380,1150,1)), 0),
        route('Hall', ((900,650,1),), -90, True),
    ])
    settings.set_editor_property('search_offsets', [V(-130,100,0),V(110,-100,0)])
    settings.set_editor_property('wood_floor_tags', ['MansionStudyFloor'])
    settings.set_editor_property('investigate_seconds', 8.0)
    if appearance or published:
        body, walk, idle = get_guard_assets()
        settings.set_editor_property('body', body)
        settings.set_editor_property('walk', walk)
        settings.set_editor_property('idle', idle)
        settings.set_editor_property('body_heading', -90)
    assert ASSETS.save_loaded_asset(settings, False)
