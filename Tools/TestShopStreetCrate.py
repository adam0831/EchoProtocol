"""Test the single replacement in an interactive editor and save it after PIE passes."""
from pathlib import Path
import runpy

import unreal

ROOT = Path(unreal.Paths.project_dir())

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert levels.load_level("/Game/Maps/L_Xinyi_ShopStreet")
replacement = runpy.run_path(str(ROOT / "Tools/replace_todo_actors.py"))
tag = unreal.Name("TODO:木箱試換")
actor, = (a for a in actors.get_all_level_actors() if tag in a.tags)
component = actor.get_component_by_class(unreal.StaticMeshComponent)
original = component.get_editor_property("static_mesh")
original_position = actor.get_actor_location()
original_rotation = actor.get_actor_rotation()
if original.get_name() == "SM_BO_Crate_100":
    replacement["replace"](False)
    replacement["replace"](True)
    mesh = component.get_editor_property("static_mesh")
    assert mesh.get_name() == "SM_WoodenCrate01", mesh
    world = editor.get_editor_world()
    unreal.SystemLibrary.execute_console_command(world, "TRANSACTION UNDO")
    assert component.get_editor_property("static_mesh") == original
    assert (actor.get_actor_location() - original_position).length() < 0.01
    unreal.log("[CrateTrial] One editor undo restored the graybox mesh and original location")
    unreal.SystemLibrary.execute_console_command(world, "TRANSACTION REDO")
    assert component.get_editor_property("static_mesh") == mesh
mesh = component.get_editor_property("static_mesh")
assert actor.get_actor_rotation() == original_rotation
transform = component.get_world_transform()
bottom = replacement["anchor"](replacement["world_bounds"](mesh, transform))
assert abs(bottom.z) < 0.1 and abs(bottom.x-1290) < 0.1 and abs(bottom.y-3130) < 0.1, bottom
unreal.log(f"[CrateTrial] World base and center: {bottom}")


waypoints = [(1100, 3260), (1390, 3260), (1390, 3050)]
state = {"elapsed": 0, "stage": -1}


def trace(game_world, profile, start, end, ignore):
    return unreal.SystemLibrary.line_trace_single_by_profile(
        game_world, start, end, unreal.Name(profile), False, ignore, unreal.DrawDebugTrace.NONE, False
    )


def tick(dt):
    try:
        game = editor.get_game_world()
        if not game:
            return
        player = unreal.GameplayStatics.get_player_character(game, 0)
        if not player:
            return
        state["elapsed"] += dt
        if state["elapsed"] < 1:
            return
        stage = state["stage"]
        assert state["elapsed"] < 18, (stage, player.get_actor_location())
        if stage == -1:
            crate = next(a for a in unreal.GameplayStatics.get_all_actors_of_class(game, unreal.StaticMeshActor)
                         if tag in a.tags)
            ground = trace(game, "Pawn", unreal.Vector(1290, 3130, 0.2),
                           unreal.Vector(1290, 3130, -0.2), [player, crate])
            assert ground, "Floor did not intersect the crate base elevation within 2 mm"
            for z in (25, 50, 75):
                start, end = unreal.Vector(1100, 3130, z), unreal.Vector(1410, 3130, z)
                assert trace(game, "Projectile", start, end, [player]), z
                assert not trace(game, "Projectile", start, end, [player, crate]), z
            clear = trace(game, "Projectile", unreal.Vector(1100, 3130, 112),
                          unreal.Vector(1410, 3130, 112), [player])
            assert not clear, clear
            unreal.log("[CrateTrial] Projectile-profile hits at 25/50/75 cm; shot above at 112 cm clear")
            player.set_actor_location(unreal.Vector(1100, 3040, 99), False, True)
            state["stage"] = 0
            return
        location = player.get_actor_location()
        dx, dy = waypoints[stage]
        delta = unreal.Vector(dx-location.x, dy-location.y, 0)
        if delta.length() < 24:
            if stage + 1 < len(waypoints):
                state["stage"] += 1
                return
            unreal.log("[CrateTrial] PASS player character walked around three sides without getting stuck")
            unreal.unregister_slate_post_tick_callback(handle)
            levels.editor_request_end_play()
            return
        player.add_movement_input(delta / delta.length(), 1, True)
    except Exception as exc:
        unreal.log_error(f"[CrateTrial] FAIL {exc!r}")
        unreal.unregister_slate_post_tick_callback(handle)
        levels.editor_request_end_play()


levels.editor_request_begin_play()
handle = unreal.register_slate_post_tick_callback(tick)
