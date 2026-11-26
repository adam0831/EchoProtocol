"""Enable one verified operation feature in the mansion's editable data."""
import re
import traceback

import unreal


FOLDER = '/Game/EchoProtocol/Game'
NAME = 'DA_EchoOperation'
LIB = unreal.EditorAssetLibrary


def setup(topic):
    asset = LIB.load_asset(f'{FOLDER}/{NAME}') if LIB.does_asset_exist(f'{FOLDER}/{NAME}') else None
    if not asset:
        factory = unreal.DataAssetFactory()
        factory.set_editor_property('data_asset_class', unreal.EchoOperationData)
        asset = unreal.AssetToolsHelpers.get_asset_tools().create_asset(NAME, FOLDER, unreal.EchoOperationData, factory)
    assert isinstance(asset, unreal.EchoOperationData)
    features = list(asset.get_editor_property('features'))
    if topic not in [str(name) for name in features]:
        features.append(unreal.Name(topic))
        asset.set_editor_property('features', features)
    if topic == 'power':
        circuits = []
        for panel, room in (('P0','PLANT'),('P1','UTILITY'),('P2','CLEAN'),('P3','PLANT_R')):
            circuit = unreal.EchoCircuit()
            circuit.set_editor_property('panel', unreal.Name(panel))
            circuit.set_editor_property('light_tag', unreal.Name(f'MansionRoomLamp_{room}'))
            circuits.append(circuit)
        asset.set_editor_property('circuits', circuits)
    assert LIB.save_loaded_asset(asset, only_if_is_dirty=False)
    unreal.log(f'[EchoOperation] Saved {topic}')


if __name__ == '__main__':
    try:
        setup(re.search(r'-EchoOperationInstall=(\w+)', unreal.SystemLibrary.get_command_line())[1])
    except Exception:
        unreal.log_error(traceback.format_exc())
    finally:
        unreal.SystemLibrary.quit_editor()
