"""Record the installed foyer structure and shadow costs that can be read from the map."""
from collections import Counter
import json
from pathlib import Path
import traceback

import unreal


def xyz(vector):
    return [round(value, 2) for value in (vector.x, vector.y, vector.z)]


def property_value(obj, name):
    try:
        value = obj.get_editor_property(name)
    except Exception:
        return None
    if isinstance(value, unreal.LinearColor):
        return [value.r, value.g, value.b, value.a]
    return value if isinstance(value, (bool, int, float, str)) else str(value)


try:
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    lights = []
    geometry = []
    meshes = []
    post = []
    counter = Counter()
    for actor in actors:
        label = actor.get_actor_label()
        x, y, z = xyz(actor.get_actor_location())
        for component in actor.get_components_by_class(unreal.LightComponent):
            row = dict(actor=label, component=component.get_name(), location=xyz(component.get_world_location()),
                       kind=component.get_class().get_name())
            row.update({key: property_value(component, key) for key in (
                'intensity', 'intensity_units', 'attenuation_radius', 'cast_shadows', 'affects_world',
                'indirect_lighting_intensity', 'volumetric_scattering_intensity', 'mobility',
                'cast_static_shadows', 'cast_dynamic_shadows', 'use_temperature', 'temperature', 'source_radius',
                'light_color', 'contact_shadow_length', 'outer_cone_angle', 'inner_cone_angle')})
            lights.append(row)
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            mesh = component.static_mesh
            if not mesh:
                continue
            nanite = mesh.get_editor_property('nanite_settings').get_editor_property('enabled')
            caster = component.get_editor_property('cast_shadow')
            counter[f'nanite={nanite} shadow={caster}'] += 1
            origin, extent, _ = unreal.SystemLibrary.get_component_bounds(component)
            size = xyz(extent)
            row = dict(actor=label, mesh=mesh.get_path_name(), component=component.get_name(), origin=xyz(origin),
                       extent=size, nanite=nanite, shadow=caster, location=[x, y, z])
            if not nanite and caster:
                meshes.append(row)
            if -200 < z < 550 and 450 < x < 1700 and -150 < y < 1220:
                row['materials'] = [m.get_path_name() if m else '' for m in component.get_materials()]
                geometry.append(row)
        if isinstance(actor, unreal.PostProcessVolume):
            settings = actor.get_editor_property('settings')
            post.append(dict(actor=label, unbound=actor.get_editor_property('unbound'),
                             values={key:property_value(settings, key) for key in (
                                 'auto_exposure_method','auto_exposure_min_brightness','auto_exposure_max_brightness',
                                 'auto_exposure_bias','white_temp','bloom_intensity','color_saturation')}))
    result = dict(lights=lights, geometry=geometry, non_nanite_casters=meshes, post_process=post, mesh_counts=counter)
    path = Path(unreal.Paths.project_dir()) / 'AI/test_runs/foyer_rendering_survey.json'
    path.write_text(json.dumps(result, indent=2), encoding='utf-8')
    unreal.log(f'[FoyerSurvey] {len(lights)} lights and {len(geometry)} foyer meshes recorded.')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
