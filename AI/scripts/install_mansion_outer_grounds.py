"""Update the single estate Landscape in the Windows editor and save it."""

from pathlib import Path
import re
import runpy
import traceback

import unreal

STAGE = re.search(r'-OuterStage=(helipad|storm|hills)',unreal.SystemLibrary.get_command_line())[1]
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = EDITOR.get_editor_world()
elapsed = 0.
applied = False
busy = False


def add_helipad_start():
    existing = unreal.GameplayStatics.get_all_actors_of_class(world,unreal.PlayerStart)
    if any(str(actor.get_editor_property('player_start_tag'))=='X1' for actor in existing):
        return
    start = ACTORS.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(5100,4700,65),unreal.Rotator(yaw=244))
    assert start
    start.set_actor_label('X1 helipad review start')
    start.set_folder_path('Mansion/Helipad')
    start.set_editor_property('player_start_tag','X1')


def add_drain_returns():
    project = Path(unreal.Paths.project_dir())
    functions = runpy.run_path(str(project/'AI/scripts/fit_mansion_ditch_crossing.py'),
                               run_name='mansion_approach_components')
    mesh = functions['structure_mesh']('SM_Mansion_E3_PortalReturns')
    for actor in ACTORS.get_all_level_actors():
        if 'EstateDrainReturn' in [str(tag) for tag in actor.tags]:
            assert ACTORS.destroy_actor(actor)
    result = functions['place'](mesh,unreal.Vector(5090,1560,-360),unreal.Rotator(),
                                'E3 headwall returns','EstateDrainReturn')
    result.tags=['EstateBasement','EstateDrainReturn']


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
            if STAGE=='helipad':
                add_helipad_start()
            rim_source = Path(unreal.Paths.project_dir())/'SourceArt/MansionBasement/SM_Mansion_E3_PortalReturns.fbx'
            if STAGE=='storm' and rim_source.is_file():
                add_drain_returns()
            unreal.SystemLibrary.execute_console_command(world,'Faultline.EstateRegrade')
            applied = True
            elapsed = 0.
        if applied and elapsed>=5:
            assert unreal.EditorLoadingAndSavingUtils.save_map(world,MAP)
            unreal.log(f'[OuterGround] Saved {STAGE}')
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
