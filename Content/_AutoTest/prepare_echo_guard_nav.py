"""Fit invisible gameplay navigation volume around the existing mansion."""

from pathlib import Path
import json

import unreal


MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
V = unreal.Vector
ROOT = Path(unreal.Paths.project_dir())


def prepare_navigation():
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_name() == MAP.split('/')[-1]
    existing = [a for a in actors.get_all_level_actors() if a.actor_has_tag('EchoMansionNavigation')]
    if existing:
        assert len(existing) == 1
        nav_volume = existing[0]
    else:
        nav_volume = actors.spawn_actor_from_class(unreal.NavMeshBoundsVolume, V(1780,1420,250))
        assert nav_volume
        old_origin, old_extent = nav_volume.get_actor_bounds(False)
        assert min(old_extent.x,old_extent.y,old_extent.z)>0, ('Missing brush bounds',old_origin,old_extent)
        desired = V(2150,1830,890)
        nav_volume.set_actor_scale3d(V(desired.x/old_extent.x,desired.y/old_extent.y,desired.z/old_extent.z))
        nav_volume.set_actor_label('Mansion gameplay navigation bounds')
        nav_volume.set_folder_path('Mansion/Gameplay')
        nav_volume.tags = ['EchoMansionNavigation']
        assert not nav_volume.get_actor_enable_collision() or not nav_volume.get_actor_bounds(True)[1].length()
    middle, size = nav_volume.get_actor_bounds(False)
    assert size.x>=2100 and size.y>=1800 and size.z>=850, (middle,size)
    return world, nav_volume, middle, size


if __name__ == '__main__':
    import time
    import traceback
    try:
        world, volume, middle, size = prepare_navigation()
        unreal.SystemLibrary.execute_console_command(world,'BUILDPATHS')
        begin = time.monotonic()

        def finish_build(_):
            if time.monotonic() - begin < 4:
                return
            if unreal.NavigationSystemV1.is_navigation_being_built(world) and time.monotonic() - begin < 30:
                return
            unreal.unregister_slate_post_tick_callback(tick)
            try:
                navs = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.RecastNavMesh)
                assert len(navs) == 1, navs
                nav = navs[0]
                nav_system = unreal.NavigationSystemV1.get_navigation_system(world)
                projected = [nav_system.project_point_to_navigation(world,V(x,y,z),nav,None,V(85,85,125))
                             for x,y,z in ((710,1150,30),(1380,1150,30),(1940,1150,30),(900,650,30))]
                assert all(p is not None for p in projected), projected
                assert unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)
                (ROOT/'AI/test_runs/echo_guard_navigation_fit.json').write_text(json.dumps(
                    dict(actor=volume.get_actor_label(), center=[middle.x,middle.y,middle.z], extent=[size.x,size.y,size.z],
                         projected=[str(p) for p in projected]),indent=2),encoding='utf8')
                unreal.log('[EchoGuard] Mansion navigation fitted')
            except Exception:
                unreal.log_error(traceback.format_exc())
            finally:
                unreal.SystemLibrary.quit_editor()

        tick = unreal.register_slate_post_tick_callback(finish_build)
    except Exception:
        unreal.log_error(traceback.format_exc())
        unreal.SystemLibrary.quit_editor()
