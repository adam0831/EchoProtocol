from pathlib import Path
import json
import traceback
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
settings = world.get_world_settings()
report = {}
for key in ('navigation_system_config', 'navigation_system_config_override', 'enable_navigation_system'):
    try:
        report[key] = str(settings.get_editor_property(key))
    except Exception:
        report[key] = traceback.format_exc()

try:
    nav = unreal.NavigationSystemV1.get_navigation_system(world)
    report['nav'] = str(nav)
    report['actors'] = [(a.get_name(), a.get_class().get_name()) for a in actors.get_all_level_actors()
                        if isinstance(a,(unreal.NavMeshBoundsVolume,unreal.NavigationData))]
    if nav:
        report['nav_properties'] = {}
        for key in ('auto_create_navigation_data','generate_navigation_only_around_navigation_invokers', 'supported_agents'):
            try:
                report['nav_properties'][key] = str(nav.get_editor_property(key))
            except Exception:
                pass
except Exception:
    report['nav_error'] = traceback.format_exc()

unreal.log(json.dumps(report, indent=2))
(Path(unreal.Paths.project_dir())/'AI/test_runs/echo_navigation_diagnostic.json').write_text(json.dumps(report,indent=2),encoding='utf8')
unreal.SystemLibrary.quit_editor()
