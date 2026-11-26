"""Import the new guard pose and the linked licensed presentation mesh."""
from pathlib import Path
import traceback

import unreal


LIB = unreal.EditorAssetLibrary
ROOT = Path(unreal.Paths.project_dir())
FOLDER = '/Game/Assets/Sketchfab/EstateGuard/Response'
BODY = '/Game/Assets/Sketchfab/EstateGuard/EstateGuard/SkeletalMeshes/SK_EstateGuard'


def import_item(source, bone_set, anim_only):
    pipeline = unreal.InterchangeGenericAssetsPipeline()
    shared = pipeline.get_editor_property('common_skeletal_meshes_and_animations_properties')
    shared.set_editor_property('skeleton', bone_set)
    shared.set_editor_property('import_only_animations', anim_only)
    shared.set_editor_property('add_curve_metadata_to_skeleton', False)
    pipeline.get_editor_property('animation_pipeline').set_editor_property('import_animations', anim_only)
    parameters = unreal.ImportAssetParameters()
    parameters.set_editor_property('is_automated', True)
    parameters.set_editor_property('override_pipelines', [unreal.SoftObjectPath(pipeline.get_path_name())])
    manager = unreal.InterchangeManager.get_interchange_manager_scripted()
    data = unreal.InterchangeManager.create_source_data(str(ROOT/'SourceArt/EstateGuard/Response'/source))
    assert manager.import_asset(FOLDER, data, parameters), source


def install():
    skeleton = LIB.load_asset(BODY).get_editor_property('skeleton')
    targets = (
        ('EstateGuard_AlertPose.glb', 'AN_EstateGuard_AlertPose', unreal.AnimSequence,
         'https://sketchfab.com/3d-models/realistic-male-police-officer-5378137d69c34df3bedf334af58a7950', 'Realistic 3d', True),
        ('EstateGuard_HeldProp.glb', 'SK_EstateGuardHeldProp', unreal.SkeletalMesh,
         'https://sketchfab.com/3d-models/heavy-pistol-animated-b7c78c533ced40cd986c44594b778ed6', 'DJMaesen', False),
    )
    for source, target, asset_type, url, creator, anim_only in targets:
        path = f'{FOLDER}/{target}'
        if not LIB.does_asset_exist(path):
            before = set(LIB.list_assets(FOLDER, recursive=True))
            import_item(source, skeleton, anim_only)
            imported = [LIB.load_asset(p) for p in set(LIB.list_assets(FOLDER, recursive=True))-before]
            assets = [a for a in imported if isinstance(a,asset_type)]
            assert len(assets)==1, [a.get_name() for a in imported]
            assert LIB.rename_asset(assets[0].get_path_name(),path)
            for asset in imported:
                for key, value in (('AI_Source',url),('AI_Creator',creator),('AI_License','CC-BY-4.0')):
                    LIB.set_metadata_tag(asset,key,value)
                assert LIB.save_loaded_asset(asset,False)
        assert LIB.load_asset(path).get_editor_property('skeleton') == skeleton, path
    material = LIB.load_asset(f'{FOLDER}/talon')
    assert isinstance(material, unreal.Material)
    if not material.get_editor_property('used_with_skeletal_mesh'):
        material.set_editor_property('used_with_skeletal_mesh', True)
        unreal.MaterialEditingLibrary.recompile_material(material)
        assert LIB.save_loaded_asset(material, False)
    unreal.log('[EchoGuard] Saved the alert pose and held display mesh.')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
