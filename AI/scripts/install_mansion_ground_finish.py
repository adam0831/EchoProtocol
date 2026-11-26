"""Apply the current paint recipe using the real Windows renderer."""

import re
import traceback

import unreal


STAGE = re.search(r'-EstatePaintStage=(lawn|garden|hills)',unreal.SystemLibrary.get_command_line())[1]
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = EDITOR.get_editor_world()
elapsed = 0.
applied = False
busy = False


def tick(delta):
    global elapsed,applied,busy
    if busy:
        return
    busy = True
    try:
        elapsed += delta
        if not applied and elapsed>=4:
            assert world.get_name()==MAP.rsplit('/',1)[1]
            assert len(unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Landscape))==1
            unreal.SystemLibrary.execute_console_command(world,'Faultline.EstateSurfaceTint')
            unreal.SystemLibrary.execute_console_command(world,'Faultline.EstatePaint')
            applied = True
            elapsed = 0.
        if applied and elapsed>=6:
            assert unreal.EditorLoadingAndSavingUtils.save_map(world,MAP)
            unreal.log(f'[GroundFinish] Saved {STAGE}')
            stop()
    except Exception:
        unreal.log_error(traceback.format_exc())
        stop()
    finally:
        busy = False


def stop():
    unreal.unregister_slate_post_tick_callback(callback)
    unreal.SystemLibrary.quit_editor()


callback = unreal.register_slate_post_tick_callback(tick)
