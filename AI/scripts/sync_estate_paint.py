"""Save the settled editable landscape paint after the real renderer updates it."""

import unreal
from pathlib import Path
import json


WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert WORLD.get_name()=='L_EchoProtocol_Mansion_Landscape'
MAP = '/Game/Maps/'+WORLD.get_name()
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
UPDATE_GRADE = '-EstateRegrade' in unreal.SystemLibrary.get_command_line()
V = unreal.Vector
elapsed = 0.
applied = False


def tick(delta):
    global elapsed,applied
    elapsed += delta
    if not applied and elapsed>=5.:
        command = 'Faultline.EstateRegrade' if UPDATE_GRADE else 'Faultline.EstatePaint'
        unreal.SystemLibrary.execute_console_command(WORLD,command)
        applied = True
        elapsed = 0.
    if applied and elapsed>=5.:
        unreal.unregister_slate_post_tick_callback(callback)
        try:
            if UPDATE_GRADE:
                start, = [actor for actor in SCENE.get_all_level_actors() if isinstance(actor,unreal.PlayerStart)]
                pos = start.get_actor_location()
                hit = unreal.SystemLibrary.line_trace_single_by_profile(
                    WORLD,V(pos.x,pos.y,4800),V(pos.x,pos.y,-1800),'Pawn',False,[],
                    unreal.DrawDebugTrace.NONE,True)
                assert hit
                updated = [pos.x,pos.y,round(hit.to_tuple()[5].z+92.,3)]
                start.set_actor_location(V(*updated),False,False)
            assert unreal.EditorLoadingAndSavingUtils.save_map(WORLD,MAP),'Landscape save failed'
            if UPDATE_GRADE:
                layout = Path(unreal.Paths.project_dir())/'AI/landscape_staging_receipt.json'
                receipt = json.loads(layout.read_text(encoding='utf-8'))
                receipt['start_cm'] = updated
                layout.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
            unreal.log('[EstatePaint] Saved the six editable ground layers')
        finally:
            unreal.SystemLibrary.quit_editor()


callback = unreal.register_slate_post_tick_callback(tick)
