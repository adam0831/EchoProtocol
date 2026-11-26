"""Update reload options on a copy of the sidearm table, or publish tested settings."""
import json
from pathlib import Path
import traceback

import unreal


PRODUCTION = '/Game/EchoProtocol/Game/DT_Weapons'
FIXTURE = '/Game/_AutoTest/DT_WeaponsTest'
FOLDER = '/Game/Assets/Sketchfab/KestrelSidearm/Reload'
LIB = unreal.EditorAssetLibrary
TABLES = unreal.DataTableFunctionLibrary


def setup(partial, empty, publish=False):
    source = LIB.load_asset(PRODUCTION)
    rows = json.loads(TABLES.export_data_table_to_json_string(source))
    sidearm, = (row for row in rows if row['Name'] == 'Sidearm')
    changes = {'EnableReloadWithRounds': partial, 'EnableReloadEmpty': empty}
    for name in ('ReloadWithRounds', 'ReloadEmpty'):
        clip = LIB.load_asset(f'{FOLDER}/AN_KestrelSidearm_{name}')
        assert isinstance(clip, unreal.AnimSequence), name
        changes[name] = clip.get_path_name()
    for field, value in changes.items():
        actual, = (key for key in sidearm if key.casefold() in (field.casefold(), 'b' + field.casefold()))
        sidearm[actual] = value
    target = source if publish else (LIB.load_asset(FIXTURE) if LIB.does_asset_exist(FIXTURE)
                                      else LIB.duplicate_asset(PRODUCTION, FIXTURE))
    assert isinstance(target, unreal.DataTable)
    assert TABLES.fill_data_table_from_json_string(target, json.dumps(rows), unreal.EchoWeaponRow.static_struct())
    assert json.loads(TABLES.export_data_table_to_json_string(target)) == rows
    assert LIB.save_loaded_asset(target, only_if_is_dirty=False)
    if publish:
        path = Path(unreal.Paths.project_dir()) / 'AI/test_runs/echo_reload_settings.json'
        path.write_text(json.dumps(sidearm, indent=2), encoding='utf-8')
        unreal.log('[EchoReload] Published both reload settings.')


if __name__ == '__main__' and '-EchoPublishReload' in unreal.SystemLibrary.get_command_line():
    try:
        setup(True, True, publish=True)
    except Exception:
        unreal.log_error(traceback.format_exc())
    finally:
        unreal.SystemLibrary.quit_editor()
