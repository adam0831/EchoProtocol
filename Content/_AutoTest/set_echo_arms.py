"""Import/verify an approved first-person set and fit it using a Weapons DataTable."""
import json
from pathlib import Path
import unreal

ROOT = Path(unreal.Paths.project_dir())
ART_FOLDER = '/Game/Assets/Sketchfab/KestrelSidearm'
SOURCE = 'https://sketchfab.com/3d-models/heavy-pistol-animated-b7c78c533ced40cd986c44594b778ed6'
LICENSE = 'https://creativecommons.org/licenses/by/4.0/'
ASSETS = unreal.EditorAssetLibrary

def assets():
    if not ASSETS.does_directory_exist(ART_FOLDER):
        return []
    result = []
    for path in ASSETS.list_assets(ART_FOLDER, recursive=True):
        data = ASSETS.find_asset_data(path)
        if data.is_valid() and str(data.asset_class_path.asset_name)!='ObjectRedirector':
            result.append(ASSETS.load_asset(path))
    return result

def import_assets():
    task = unreal.AssetImportTask()
    task.set_editor_property('filename', str(ROOT/'SourceArt/EchoFirstPerson/KestrelSidearm.glb'))
    task.set_editor_property('destination_path', ART_FOLDER)
    task.set_editor_property('automated', True)
    task.set_editor_property('save', True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

def setup(publish=False, aim=False, feedback=False):
    if not assets():
        import_assets()
    records = assets()
    meshes = [a for a in records if isinstance(a,unreal.SkeletalMesh)]
    idle = next((a for a in records if isinstance(a,unreal.AnimSequence) and 'Idle' in a.get_name()),None)
    assert len(meshes)==1 and idle, [(a.get_name(),a.get_class().get_name()) for a in records]
    body=meshes[0]
    for asset, name in ((body, 'SK_KestrelSidearm'), (idle, 'AN_KestrelSidearm_Idle')):
        if asset.get_name()!=name:
            folder=asset.get_path_name().rsplit('/',1)[0]
            assert ASSETS.rename_asset(asset.get_path_name(), f'{folder}/{name}')
    for asset in records:
        for key, value in (
            ('AI_Source', SOURCE),('AI_License', LICENSE),('AI_Creator','DJMaesen'),
            ('AI_Tags','武器, 第一人稱, 手臂, 動畫'),('AI_Desc','第一人稱護臂和虛構遊戲武器模型')
        ):
            ASSETS.set_metadata_tag(asset,key,value)
        ASSETS.save_loaded_asset(asset, True)
    destination='/Game/EchoProtocol/Game' if publish else '/Game/_AutoTest'
    table='DT_Weapons' if publish else 'DT_WeaponsTest'
    path=f'{destination}/{table}'
    data=ASSETS.load_asset(path) if ASSETS.does_asset_exist(path) else None
    if not data:
        factory=unreal.DataTableFactory()
        factory.set_editor_property('struct', unreal.EchoWeaponRow.static_struct())
        data=unreal.AssetToolsHelpers.get_asset_tools().create_asset(table,destination,unreal.DataTable,factory)
    row=dict(Name='Sidearm',DisplayName='Kestrel S1',ViewMesh=body.get_path_name(),Idle=idle.get_path_name(),
             ReadyLocation=dict(X=52,Y=15,Z=-14), ReadyRotation=dict(Pitch=0,Yaw=-90,Roll=0),
             bEnableAim=aim, AimLocation=dict(X=52,Y=0,Z=-9.8), AimRotation=dict(Pitch=0,Yaw=-90,Roll=0))
    if feedback:
        row.update(bEnableFireFeedback=True, FeedbackSeconds=.24, ViewKickDegrees=1.1, ModelKickDegrees=3.3, ModelKickCm=2.6)
    assert unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(data,json.dumps([row]),unreal.EchoWeaponRow.static_struct())
    assert ASSETS.save_loaded_asset(data, False)
