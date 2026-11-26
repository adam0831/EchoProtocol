"""Restore readable ceilings and far walls after the directional-only trial."""
import json
from pathlib import Path

import unreal

root = Path(unreal.Paths.project_dir())
out = root / 'AI/references'
scene = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_name() == 'L_EchoProtocol_Operations'
V = unreal.Vector
descriptions = ('Reception and security', 'Glazed meeting room', 'Open office','Daylit workstations',
                'Server hall', 'Break room', 'Stacked restrooms', 'Passenger / freight lobby',
                'Network operations control','Mechanical plant','Loading dock','Delivery staging')
changes = []
for actor in scene.get_all_level_actors():
    label = actor.get_actor_label()
    if isinstance(actor, unreal.RectLight) and label.startswith('Fixture lamp') and any(group in label for group in descriptions):
        rect = actor.get_component_by_class(unreal.RectLightComponent)
        rect.set_editor_property('barn_door_angle',85.0)
        rect.set_editor_property('barn_door_length',4.0)
        factor = .74 if 'Server hall' in label else .80
        rect.set_editor_property('intensity',float(rect.get_editor_property('intensity'))*factor)
        loc = actor.get_actor_location()
        fill = scene.spawn_actor_from_class(unreal.PointLight,loc-V(0,0,12))
        assert fill
        fill.set_actor_label(label.replace('Fixture lamp','Fixture diffuse',1))
        fill.set_folder_path(str(actor.get_folder_path()))
        fill.tags=actor.tags
        lamp=fill.get_component_by_class(unreal.PointLightComponent)
        lamp.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
        lamp.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS)
        power=32.0 if 'Stacked restrooms' in label else 24.0 if 'Network operations control' in label else 55.0 if 'Reception and security' in label else 47.0
        lamp.set_editor_property('intensity',power)
        lamp.set_editor_property('use_temperature',True)
        lamp.set_editor_property('temperature',float(rect.get_editor_property('temperature')))
        lamp.set_editor_property('source_radius',25.0)
        lamp.set_editor_property('soft_source_radius',20.0)
        lamp.set_editor_property('source_length',55.0)
        lamp.set_editor_property('attenuation_radius',875.0)
        lamp.set_editor_property('specular_scale',.12)
        lamp.set_editor_property('cast_shadows',True)
        changes.append(dict(actor=label,mode='fixture diffuse fill',candela=power,location=[loc.x,loc.y,loc.z]))
    elif isinstance(actor,unreal.PointLight) and 'Stair ' in label and label.startswith('Fixture lamp'):
        lamp=actor.get_component_by_class(unreal.PointLightComponent)
        lamp.set_editor_property('intensity',145.0)
        lamp.set_editor_property('temperature',4800.0)
        lamp.set_editor_property('specular_scale',.4)
        changes.append(dict(actor=label,mode='stair source',candela=145,temperature=4800))
    elif label=='Echo manual exposure' and isinstance(actor,unreal.PostProcessVolume):
        settings=actor.get_editor_property('settings')
        settings.set_editor_property('override_local_exposure_shadow_contrast_scale',True)
        settings.set_editor_property('local_exposure_shadow_contrast_scale',.82)
        settings.set_editor_property('override_local_exposure_highlight_contrast_scale',True)
        settings.set_editor_property('local_exposure_highlight_contrast_scale',.88)
        actor.set_editor_property('settings',settings)
        changes.append(dict(actor=label,mode='tonal contrast',shadows=.82,highlights=.88))
assert len(changes)>20
assert level.save_current_level()
(out/'fixture_round_03.json').write_text(json.dumps(changes,indent=2)+'\n',encoding='utf-8')
unreal.log(f'[RoomLighting] Saved round 03 with {len(changes)} fixture adjustments')
unreal.SystemLibrary.quit_editor()
