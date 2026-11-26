"""Build the continuous terrain in a copy of the existing mansion map."""

import hashlib
import json
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
SOURCE = ROOT/'SourceArt/PolyHaven/MansionLandscape'
ASSETS = '/Game/Assets/PolyHaven/MansionLandscape'
MAP_NAME = 'L_EchoProtocol_Mansion'
REVIEW_NAME = MAP_NAME+'_Landscape'
REVIEW_PATH = '/Game/Maps/'+REVIEW_NAME
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
LIB = unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
V = unreal.Vector


def texture_path(value):
    return value.get_path_name()


def import_textures():
    inputs = json.loads((SOURCE/'textures.json').read_text(encoding='utf-8'))
    sources = {}
    for layer,row in inputs.items():
        folder = f'{ASSETS}/{layer}'
        assert row['license']=='CC0-1.0' and row['source'].startswith('https://polyhaven.com/a/')
        entry = dict(tile_m=row['tile_m'][0],license=row['license'],source=row['source'],
                     authors=row['authors'])
        for role,source in row['maps'].items():
            raw = SOURCE/source['file']
            assert raw.stat().st_size==source['size']
            assert hashlib.md5(raw.read_bytes()).hexdigest()==source['md5']
            name = raw.stem
            target = f'{folder}/{name}.{name}'
            asset = LIB.load_asset(target) if LIB.does_asset_exist(target) else None
            if asset is None:
                task = unreal.AssetImportTask()
                task.filename = str(raw)
                task.destination_path = folder
                task.destination_name = name
                task.automated = True
                task.save = False
                TOOLS.import_asset_tasks([task])
                objects = task.get_objects()
                assert len(objects)==1, (target,objects)
                asset = objects[0]
            assert isinstance(asset,unreal.Texture2D), target
            if role=='Normal':
                asset.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_NORMALMAP)
                asset.set_editor_property('flip_green_channel',False)
            if role=='Roughness':
                asset.set_editor_property('compression_settings',unreal.TextureCompressionSettings.TC_MASKS)
            asset.set_editor_property('srgb',role=='Color')
            LIB.set_metadata_tag(asset,'AI_Source',row['source'])
            LIB.set_metadata_tag(asset,'AI_License',row['license'])
            LIB.set_metadata_tag(asset,'AI_MetresPerRepeat',str(row['tile_m'][0]))
            assert LIB.save_loaded_asset(asset), target
            entry[role] = texture_path(asset)
        sources[layer] = entry
    assert set(sources)==set(inputs)
    (AI/'landscape_material_sources.json').write_text(json.dumps(sources,indent=2)+'\n',encoding='utf-8')


def height(world,x,y):
    result = unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(x,y,3800),V(x,y,-1800),'Pawn',False,[],unreal.DrawDebugTrace.NONE,True)
    return result.to_tuple()[5].z if result else None


def build():
    initial = EDITOR.get_editor_world()
    assert initial.get_name() in (MAP_NAME,REVIEW_NAME),initial.get_name()
    if initial.get_name()==MAP_NAME:
        assert not LIB.does_asset_exist(REVIEW_PATH), 'Load the existing stage level for a retry'
        assert unreal.EditorLoadingAndSavingUtils.save_map(initial,REVIEW_PATH)
        if EDITOR.get_editor_world().get_name()!=REVIEW_NAME:
            assert LEVEL.load_level(REVIEW_PATH)
    world = EDITOR.get_editor_world()
    assert world.get_name()==REVIEW_NAME
    import_textures()
    unreal.SystemLibrary.execute_console_command(world,'Faultline.EstateImport')
    actors = SCENE.get_all_level_actors()
    landscapes = [actor for actor in actors if isinstance(actor,unreal.Landscape)]
    assert len(landscapes)==1, [actor.get_name() for actor in landscapes]
    stock = json.loads((AI/'mansion_fresh_level.json').read_text(encoding='utf-8'))
    terrain_labels = {row['label'] for row in [stock['ground'],*stock['surroundings'],
                      *stock['service_ground'],*stock['outlet_ground'],*stock['drive_ground']]}
    placed,plants = [],[]
    for actor in actors:
        if not isinstance(actor,unreal.StaticMeshActor):
            continue
        mesh = actor.get_component_by_class(unreal.StaticMeshComponent).get_editor_property('static_mesh')
        position = actor.get_actor_location()
        angle = actor.get_actor_rotation()
        row = dict(actor=actor.get_actor_label(),path=mesh.get_path_name(),
                   position_cm=[position.x,position.y,position.z],
                   yaw=angle.yaw,pitch=angle.pitch,roll=angle.roll)
        group = placed if row['actor'] in terrain_labels else plants
        group.append(row)
        assert SCENE.destroy_actor(actor),row
    assert {row['actor'] for row in placed}==terrain_labels
    starts = [actor for actor in actors if isinstance(actor,unreal.PlayerStart)]
    start, = starts
    pos = start.get_actor_location()
    at = height(world,pos.x,pos.y)
    assert at is not None, 'Landscape collision must support the player start'
    centre = [round(pos.x,3),round(pos.y,3),round(at+92.,3)]
    start.set_actor_location(V(*centre),False,False)
    material = LIB.load_asset(f'{ASSETS}/M_EstateLandscape.M_EstateLandscape')
    assert material
    LIB.set_metadata_tag(material,'AI_Source','https://polyhaven.com/textures')
    LIB.set_metadata_tag(material,'AI_License','CC0-1.0')
    LIB.set_metadata_tag(material,'AI_Tags','estate landscape, continuous ground, world-sized PBR')
    assert LIB.save_loaded_asset(material)
    layout = dict(map=REVIEW_PATH,landscape=landscapes[0].get_actor_label(),ground_meshes_replaced=placed,
                  planting_to_refit=plants,start_cm=centre,kill_z=-1000,
                  scope='Editable ground and paint only. Fit paving, perimeter edges and planting before outdoor handoff.')
    assert LEVEL.save_current_level()
    (AI/'landscape_staging_receipt.json').write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
    runpy_path = AI/'export_asset_manifest.py'
    if runpy_path.is_file():
        import runpy
        runpy.run_path(str(runpy_path),run_name='__main__')
    unreal.log(f'[EstateLandscape] Saved the stage map with one real Landscape and a grounded Player Start.')


try:
    build()
finally:
    unreal.SystemLibrary.quit_editor()
