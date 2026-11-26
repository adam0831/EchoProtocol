"""Install the floor-contact clip on the existing guard skeleton."""
from pathlib import Path
import traceback
import unreal


LIB = unreal.EditorAssetLibrary
ROOT = Path(unreal.Paths.project_dir())
FOLDER = '/Game/Assets/Sketchfab/EstateGuard/Response'
TARGET = f'{FOLDER}/AN_EstateGuard_Fall'

try:
    body = LIB.load_asset('/Game/Assets/Sketchfab/EstateGuard/EstateGuard/SkeletalMeshes/SK_EstateGuard')
    skeleton = body.get_editor_property('skeleton')
    if not LIB.does_asset_exist(TARGET):
        before = set(LIB.list_assets(FOLDER,recursive=True))
        pipeline = unreal.InterchangeGenericAssetsPipeline()
        shared = pipeline.get_editor_property('common_skeletal_meshes_and_animations_properties')
        shared.set_editor_property('skeleton',skeleton)
        shared.set_editor_property('import_only_animations',True)
        shared.set_editor_property('add_curve_metadata_to_skeleton',False)
        pipeline.get_editor_property('animation_pipeline').set_editor_property('import_animations',True)
        args = unreal.ImportAssetParameters()
        args.set_editor_property('is_automated',True)
        args.set_editor_property('override_pipelines',[unreal.SoftObjectPath(pipeline.get_path_name())])
        manager = unreal.InterchangeManager.get_interchange_manager_scripted()
        source = unreal.InterchangeManager.create_source_data(str(ROOT/'SourceArt/EstateGuard/Response/EstateGuard_Fall.glb'))
        assert manager.import_asset(FOLDER,source,args)
        assets = [LIB.load_asset(p) for p in set(LIB.list_assets(FOLDER,recursive=True))-before]
        clip, = (asset for asset in assets if isinstance(asset,unreal.AnimSequence))
        assert LIB.rename_asset(clip.get_path_name(),TARGET)
    clip = LIB.load_asset(TARGET)
    assert clip.get_editor_property('skeleton') == skeleton
    for name,value in (('AI_Source','https://sketchfab.com/3d-models/realistic-male-police-officer-5378137d69c34df3bedf334af58a7950'),
                       ('AI_Creator','Realistic 3d'),('AI_License','CC-BY-4.0')):
        LIB.set_metadata_tag(clip,name,value)
    assert LIB.save_loaded_asset(clip,False)
    unreal.log('[EchoGuard] Saved the floor-contact animation.')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
