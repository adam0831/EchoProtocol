"""Toggle feedback on the sidearm row without rebuilding the weapon table."""
import json
from pathlib import Path
import traceback

import unreal


PRODUCTION = '/Game/EchoProtocol/Game/DT_Weapons'
FIXTURE = '/Game/_AutoTest/DT_WeaponsTest'
LIB = unreal.EditorAssetLibrary
TABLES = unreal.DataTableFunctionLibrary


def read_rows(table):
    return json.loads(TABLES.export_data_table_to_json_string(table))


def setup(enabled, publish=False):
    source = LIB.load_asset(PRODUCTION)
    assert isinstance(source, unreal.DataTable), PRODUCTION
    rows = read_rows(source)
    sidearm, = (row for row in rows if row['Name'] == 'Sidearm')
    field, = (key for key in sidearm if key.casefold() in ('enablefirefeedback', 'benablefirefeedback'))
    sidearm[field] = enabled
    target = source if publish else (LIB.load_asset(FIXTURE) if LIB.does_asset_exist(FIXTURE)
                                      else LIB.duplicate_asset(PRODUCTION, FIXTURE))
    assert isinstance(target, unreal.DataTable)
    assert TABLES.fill_data_table_from_json_string(target, json.dumps(rows), unreal.EchoWeaponRow.static_struct())
    assert read_rows(target) == rows, 'The weapon table changed beyond the requested settings.'
    assert LIB.save_loaded_asset(target, only_if_is_dirty=False)
    if publish:
        receipt = Path(unreal.Paths.project_dir()) / 'AI/test_runs/echo_game_feedback_settings.json'
        receipt.write_text(json.dumps(sidearm, indent=2) + '\n', encoding='utf-8')
        unreal.log('[EchoFeedback] Published feedback on the existing sidearm row.')


if __name__ == '__main__' and '-EchoPublishFeedback' in unreal.SystemLibrary.get_command_line():
    try:
        setup(True, publish=True)
    except Exception:
        unreal.log_error(traceback.format_exc())
    finally:
        unreal.SystemLibrary.quit_editor()
