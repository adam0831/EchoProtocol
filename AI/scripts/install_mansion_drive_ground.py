"""Save the measured lower driveway ground and verify its tie to existing land."""

import json
import runpy
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
geometry = runpy.run_path(str(AI/'scripts/survey_mansion_outlet_supports.py'))
read,ground = (geometry[key] for key in ('read','ground'))
SCENE = geometry['SCENE']
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector
LABEL = 'Front drive and gate lower ground'


def main():
    assert geometry['WORLD'].get_name()=='L_EchoProtocol_Mansion'
    receipt_path = AI/'mansion_fresh_level.json'
    scene = read(receipt_path.name)
    trial = read('mansion_drive_bed_trials.json')
    candidate = trial['best'][0]
    actors = SCENE.get_all_level_actors()
    assert all(actor.get_actor_label()!=LABEL for actor in actors)
    shots = AI/'references/mansion-driveway'
    assert all((shots/f'drive_ground_trial_{view}.png').stat().st_size>300000 for view in ('street','overview'))
    library = unreal.EditorAssetLibrary
    mesh = library.load_asset(candidate['path'])
    assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12
    assert library.get_metadata_tag(mesh,'AI_Source')==candidate['source']
    assert library.get_metadata_tag(mesh,'AI_License')=='CC0-1.0'
    plants = [a for a in actors if a.get_actor_label().startswith(geometry['IGNORE_PREFIXES'])]
    with unreal.ScopedEditorTransaction('Fit the lower driveway ground'):
        fill = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,V(*candidate['location_cm']),
                                            unreal.Rotator(**candidate['angles']))
        fill.set_actor_label(LABEL)
        fill.set_folder_path('Mansion/Front approach')
        fill.tags = ['EchoApprovedTerrain','EchoOutdoorDriveway']
        component = fill.get_component_by_class(unreal.StaticMeshComponent)
        assert component.set_static_mesh(mesh)
        component.set_collision_profile_name('BlockAll')
        measurements = []
        for x,y,z,normal in candidate['support']:
            actual,actor,actual_normal=ground(x,y,actors)
            assert actor==LABEL and abs(actual-z)<.04 and abs(actual_normal-normal)<.001, (x,y,actual,z)
            assert actual>scene['kill_z']+85
            combined,combined_name,_ = ground(x,y,plants)
            assert combined is not None and combined>=actual-.05, (x,y)
            measurements.append([x,y,combined,combined_name])
        assert len(measurements)==trial['footprint_probes']
        roots = [r['root_contact_cm']+[r['support']] for r in scene['service_plants']]
        for x,y,z,label in scene['service_route']['corridor_cm']+roots:
            actual,name,_ = ground(x,y,plants)
            assert name==label and abs(actual-z)<.11, (x,y,name,label,actual,z)
        for x,y,z,name in scene['outlet_foundation']['terrain_probes_cm']:
            actual,actor,_ = ground(x,y,plants)
            assert actor==name and abs(actual-z)<.04, (x,y,actor,name)
        assert len(candidate['ties'])>=30
        scene['drive_ground'] = [dict(label=LABEL,path=candidate['path'],source=candidate['source'],
                                      position_cm=candidate['location_cm'],angles=candidate['angles'],scale=[1,1,1])]
        scene['drive_foundation'] = dict(ground_cm=measurements,ties_cm=candidate['ties'],
                                        roughness_rmse_cm=candidate['profile_rmse_cm'],
                                        scope='Ground at the lower driveway, street apron and pads. Drive surface and climb to the main door are pending.')
        temp = receipt_path.with_suffix('.drive.tmp')
        temp.write_text(json.dumps(scene,indent=2)+'\n',encoding='utf-8')
        assert LEVEL.save_current_level()
        temp.replace(receipt_path)
        unreal.log(f'[DriveFoundation] Saved {len(measurements)} driveway, street and hut ground probes.')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
