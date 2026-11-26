"""Match the photo studies' light distribution using the existing mounted fixtures."""
import json
from pathlib import Path

import unreal

root = Path(unreal.Paths.project_dir())
output = root / 'AI/references'
assert (output/'README.md').is_file()
assert all((output/room/'compare_01.png').is_file() for room in
           ('lobby','office','server-hall','stairwell','roof','exterior'))
assert any((root/'AI/backups').glob('echowell-before-room-reference-pass-*/L_EchoProtocol_Operations.umap'))
scene = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_name() == 'L_EchoProtocol_Operations'
build = json.loads((root/'AI/echowell_build.json').read_text(encoding='utf-8'))
fixtures = [row for row in build['placements'] if row['key']=='fluorescent']
V = unreal.Vector
profile = {
    'Reception and security':(690,4700),
    'Public vestibule':(510,4550),
    'Visitor waiting':(525,4500),
    'Open office':(650,4900),
    'Daylit workstations':(650,4900),
    'Server hall · hot/cold aisles':(705,5400),
    'Glazed meeting room':(575,4600),
    'Break room / kitchenette':(615,4500),
    'Stacked restrooms':(435,4900),
    'Passenger / freight lobby':(550,4800),
    'Network operations control':(350,4850),
    'Mechanical plant':(605,4800),
    'Loading dock':(690,5100),
    'Delivery staging':(580,4900),
}
changes = []


def select_fixture(label, position):
    visual_name = label.replace('Fixture lamp','Ceiling fixture',1)
    matches = [row for row in fixtures if row['label']==visual_name]
    return min(matches,key=lambda row:(V(*row['position_cm'])-position).length()) if matches else None


def installed_emitter(actor):
    label = actor.get_actor_label()
    at = actor.get_actor_location()
    folder = str(actor.get_folder_path())
    fixture = select_fixture(label,at)
    assert fixture and (V(*fixture['position_cm'])-at).length() < 25, label
    old = actor.get_component_by_class(unreal.PointLightComponent)
    temp = 4750 if folder.endswith('/B1') else 4800
    if 'Stair ' in label and 'landing' in label:
        old.set_editor_property('intensity',112.0)
        old.set_editor_property('temperature',temp)
        old.set_editor_property('source_length',72.0)
        old.set_editor_property('source_radius',15.0)
        old.set_editor_property('attenuation_radius',680.0)
        changes.append(dict(actor=label,location=fixture['position_cm'],type='landing',temperature=temp,candela=112))
        return
    room = label.split(' · ',1)[-1]
    lumens, kelvin = profile.get(room,(535, temp))
    new = scene.spawn_actor_from_class(unreal.RectLight,at,unreal.Rotator(yaw=90,pitch=-90))
    assert new
    new.set_actor_label(label)
    new.set_folder_path(folder)
    new.tags = actor.tags
    light = new.get_component_by_class(unreal.RectLightComponent)
    light.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
    light.set_editor_property('intensity_units',unreal.LightUnits.LUMENS)
    light.set_editor_property('intensity',float(lumens))
    light.set_editor_property('use_temperature', True)
    light.set_editor_property('temperature',float(kelvin))
    light.set_editor_property('source_width',83.0)
    light.set_editor_property('source_height',12.0)
    light.set_editor_property('barn_door_angle',73.0)
    light.set_editor_property('barn_door_length',8.0)
    light.set_editor_property('attenuation_radius',835.0)
    light.set_editor_property('cast_shadows',True)
    assert scene.destroy_actor(actor)
    changes.append(dict(actor=label,location=fixture['position_cm'],type='downward rect',
        fixture=fixture['asset'],lumens=lumens,temperature=kelvin))


with unreal.ScopedEditorTransaction('Distribute light from existing approved fixtures'):
    for actor in scene.get_all_level_actors():
        label=actor.get_actor_label()
        if isinstance(actor,unreal.PointLight) and label.startswith('Fixture lamp'):
            installed_emitter(actor)
        elif label=='Utility tunnel service light' and isinstance(actor,unreal.PointLight):
            lamp=actor.get_component_by_class(unreal.PointLightComponent)
            lamp.set_editor_property('temperature',4450.0)
            lamp.set_editor_property('source_length',65.0)
            lamp.set_editor_property('source_radius',16.0)
            lamp.set_editor_property('intensity',39.0)
            lamp.set_editor_property('attenuation_radius',920.0)
            where=actor.get_actor_location()
            changes.append(dict(actor=label,type='tunnel',candela=39,temperature=4450,location=[where.x,where.y,where.z]))
        elif label=='Exterior daylight' and isinstance(actor,unreal.DirectionalLight):
            sun=actor.get_component_by_class(unreal.DirectionalLightComponent)
            sun.set_editor_property('intensity',6.0)
            sun.set_editor_property('light_source_angle',17.0)
            changes.append(dict(actor=label,type='exterior daylight',lux=6,source_angle=17))
        elif label=='Exterior ambient light' and isinstance(actor,unreal.SkyLight):
            sky=actor.get_component_by_class(unreal.SkyLightComponent)
            cube=sky.get_editor_property('cubemap')
            assert cube and 'hanger_exterior_cloudy' in cube.get_name()
            sky.set_editor_property('intensity',.96)
            changes.append(dict(actor=label,type='overcast fill',cubemap=cube.get_path_name(),intensity=.96))
        elif label=='Echo manual exposure' and isinstance(actor,unreal.PostProcessVolume):
            settings=actor.get_editor_property('settings')
            settings.set_editor_property('override_auto_exposure_bias',True)
            settings.set_editor_property('auto_exposure_bias',-.53)
            settings.set_editor_property('override_bloom_intensity',True)
            settings.set_editor_property('bloom_intensity',.035)
            settings.set_editor_property('override_white_temp',True)
            settings.set_editor_property('white_temp',5550.0)
            settings.set_editor_property('override_color_saturation',True)
            settings.set_editor_property('color_saturation',unreal.Vector4(.83,.86,.9,1))
            actor.set_editor_property('settings',settings)
            changes.append(dict(actor=label,type='manual grade',exposure_bias=-.53,bloom=.035,white_temperature=5550))
assert len([row for row in changes if row['type'] in ('downward rect','landing')])==len(fixtures)
assert level.save_current_level()
(output/'fixture_changes.json').write_text(json.dumps(changes,indent=2)+'\n',encoding='utf-8')
unreal.log(f'[RoomLighting] Saved {len(changes)} measured lighting changes')
unreal.SystemLibrary.quit_editor()
