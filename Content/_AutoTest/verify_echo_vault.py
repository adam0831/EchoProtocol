"""Test a native-size approved sofa and an intact wall with W and Space."""

import json
from pathlib import Path
import re
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
LABEL = re.search(r'-EchoGameCheck=(\w+)', unreal.SystemLibrary.get_command_line())[1]
BEFORE = LABEL.endswith('_reference')
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
STATE = {}
RUNS = []
RESTART = False
V = unreal.Vector


def finish(error=None):
    (ROOT / f'AI/test_runs/echo_game_{LABEL}.json').write_text(
        json.dumps(dict(passed=not error, runs=RUNS, error=error), indent=2) + '\n', encoding='utf8')
    if error:
        unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(_dt):
    global RESTART
    try:
        world = EDITOR.get_game_world()
        if RESTART:
            if world is None:
                STATE.clear()
                RESTART = False
                LEVEL.editor_request_begin_play()
            return
        if not world:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now < 1.0:
            return
        pawn = unreal.GameplayStatics.get_player_character(world, 0)
        assert pawn and pawn.get_class().get_name() == 'EchoTraversalCharacter'
        controller = unreal.GameplayStatics.get_player_controller(world, 0)
        move = pawn.get_component_by_class(unreal.CharacterMovementComponent)
        loc = pawn.get_actor_location()
        vaulting = not BEFORE and pawn.is_vaulting()

        def key(name, down):
            prefix = '+' if down else '-'
            unreal.SystemLibrary.execute_console_command(world, f'Input.{prefix}key {name}', controller)

        def phase(name):
            STATE.update(phase=name, at=now)

        if not STATE:
            actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor)
            sofa, = [actor for actor in actors if actor.static_mesh_component.static_mesh
                     and actor.static_mesh_component.static_mesh.get_name() == 'SM_MansionModernSofa']
            sofa.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            sofa.set_actor_rotation(unreal.Rotator(yaw=0), True)
            center, half = sofa.get_actor_bounds(False)
            assert 90 < half.x < 110 and 30 < half.y < 44 and 35 < half.z < 43,(center,half)
            offset = V(900,440,half.z) - center
            assert sofa.set_actor_location(sofa.get_actor_location() + offset, False, True)
            assert pawn.set_actor_location(V(900,440-half.y-77,93), False, True)
            controller.set_control_rotation(unreal.Rotator(yaw=90))
            STATE.update(far=440+half.y, max_height=0., ended_vault=False, started_vault=False)
            phase('settle')
            return
        elapsed = now-STATE['at']
        current = STATE['phase']
        assert elapsed < 4,(current, loc)
        if current == 'settle' and elapsed > .25:
            key('W',True)
            phase('approach')
        elif current == 'approach' and elapsed > .13:
            key('SpaceBar', True)
            phase('cross')
        elif current == 'cross':
            STATE['max_height'] = max(STATE['max_height'],loc.z-92.15)
            if vaulting and not STATE['started_vault']:
                STATE['started_vault'] = True
                STATE['started_at'] = elapsed
            if STATE['started_vault'] and not vaulting and not STATE['ended_vault']:
                STATE['ended_vault'] = True
                STATE['duration_s'] = round(elapsed-STATE['started_at'],3)
            if elapsed > .80 and move.is_moving_on_ground():
                key('W',False)
                key('SpaceBar',False)
                if BEFORE:
                    assert STATE['max_height'] < 50 and loc.y < STATE['far'], (loc,STATE)
                else:
                    assert STATE['ended_vault'] and STATE['max_height'] > 52,(loc,STATE)
                    assert loc.y > STATE['far']+42 and abs(loc.z-92.15)<6,(loc,STATE)
                STATE['crossed'] = loc.y > STATE['far']+42
                move.stop_movement_immediately()
                assert pawn.set_actor_location(V(1225,145,93),False,True)
                controller.set_control_rotation(unreal.Rotator(yaw=-90))
                phase('settle_wall')
        elif current == 'settle_wall' and elapsed > .25:
            key('W',True)
            phase('wall_approach')
        elif current == 'wall_approach' and elapsed > .13:
            key('SpaceBar',True)
            phase('wall_jump')
        elif current == 'wall_jump':
            assert not vaulting and loc.y > 20,loc
            if elapsed > .80:
                key('W',False)
                key('SpaceBar',False)
                RUNS.append(dict(run=len(RUNS)+1,crossed=STATE['crossed'], blocked_by_wall=True,
                    peak_feet_cm=round(STATE['max_height'],1),duration_s=STATE.get('duration_s',0.)))
                if len(RUNS)==5:
                    finish()
                else:
                    RESTART=True
                    LEVEL.editor_request_end_play()
    except Exception:
        finish(traceback.format_exc())


TOKEN = unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
