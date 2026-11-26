"""Import the licensed animation clips on the existing sidearm skeleton."""
import json
from pathlib import Path
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
FOLDER = '/Game/Assets/Sketchfab/KestrelSidearm/Reload'
BODY = '/Game/Assets/Sketchfab/KestrelSidearm/KestrelSidearm/SkeletalMeshes/SK_KestrelSidearm'
CLIPS = {'ReloadWithRounds': 1.8333, 'ReloadEmpty': 2.7083}
LIB = unreal.EditorAssetLibrary
SOURCE = 'https://sketchfab.com/3d-models/heavy-pistol-animated-b7c78c533ced40cd986c44594b778ed6'


def install():
    body = LIB.load_asset(BODY)
    assert isinstance(body, unreal.SkeletalMesh)
    skeleton = body.get_editor_property('skeleton')
    paths = {name: f'{FOLDER}/AN_KestrelSidearm_{name}' for name in CLIPS}
    if not all(LIB.does_asset_exist(path) for path in paths.values()):
        pipeline = unreal.InterchangeGenericAssetsPipeline()
        shared = pipeline.get_editor_property('common_skeletal_meshes_and_animations_properties')
        shared.set_editor_property('skeleton', skeleton)
        shared.set_editor_property('import_only_animations', True)
        shared.set_editor_property('add_curve_metadata_to_skeleton', False)
        animation = pipeline.get_editor_property('animation_pipeline')
        animation.set_editor_property('import_animations', True)
        parameters = unreal.ImportAssetParameters()
        parameters.set_editor_property('is_automated', True)
        parameters.set_editor_property('override_pipelines', [unreal.SoftObjectPath(pipeline.get_path_name())])
        manager = unreal.InterchangeManager.get_interchange_manager_scripted()
        source = unreal.InterchangeManager.create_source_data(str(ROOT / 'SourceArt/EchoFirstPerson/KestrelSidearmMotion.glb'))
        assert manager.import_asset(FOLDER, source, parameters)
        for asset_path in LIB.list_assets(FOLDER, recursive=True):
            asset = LIB.load_asset(asset_path)
            if not isinstance(asset, unreal.AnimSequence):
                continue
            for name, path in paths.items():
                if asset.get_name().endswith(name) and not LIB.does_asset_exist(path):
                    assert LIB.rename_asset(asset.get_path_name(), path), path

    result = {}
    for name, duration in CLIPS.items():
        clip = LIB.load_asset(paths[name])
        assert isinstance(clip, unreal.AnimSequence), paths[name]
        assert clip.get_editor_property('skeleton') == skeleton
        assert clip.get_editor_property('number_of_sampled_frames') > 25
        seconds = clip.get_editor_property('sequence_length')
        assert abs(seconds - duration) <= .10, (name, seconds)
        for key, value in (('AI_Source', SOURCE), ('AI_License', 'CC-BY-4.0'),
                           ('AI_Creator', 'DJMaesen'), ('AI_Desc', '已授權的第一人稱遊戲換匣動畫')):
            LIB.set_metadata_tag(clip, key, value)
        assert LIB.save_loaded_asset(clip, only_if_is_dirty=False)
        result[name] = dict(path=clip.get_path_name(), seconds=seconds,
                            frames=clip.get_editor_property('number_of_sampled_frames'))
    (ROOT / 'AI/test_runs/echo_reload_clips.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    unreal.log('[EchoReload] Saved two animations on the existing sidearm skeleton.')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
