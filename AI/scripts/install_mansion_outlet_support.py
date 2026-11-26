"""Save the reviewed bedding and subgrade meshes in the playable mansion."""

import json
import runpy
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
geometry = runpy.run_path(str(AI/'scripts/survey_mansion_outlet_supports.py'))
read,ground = (geometry[key] for key in ('read','ground'))
scene = geometry['SCENE']
world = geometry['WORLD']
V = unreal.Vector
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
BED = 'East ditch outlet stone foundation'
FILL = 'East ditch outlet lower terrain'


def spawn(spec,label):
    mesh = unreal.EditorAssetLibrary.load_asset(spec['path'])
    assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12
    assert unreal.EditorAssetLibrary.get_metadata_tag(mesh,'AI_Source')==spec['source']
    position = V(*spec['origin_cm'])
    actor = scene.spawn_actor_from_class(unreal.StaticMeshActor,position,unreal.Rotator(yaw=spec['yaw']))
    assert actor
    actor.set_actor_label(label)
    actor.set_folder_path('Mansion/East drainage')
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(mesh)
    component.set_collision_profile_name('BlockAll')
    actor.tags = ['EchoApprovedTerrain','EchoOutdoorDrainage']
    return actor


def main():
    assert world.get_name()=='L_EchoProtocol_Mansion'
    receipt = read('mansion_fresh_level.json')
    receipt_path = AI/'mansion_fresh_level.json'
    trial = read('mansion_outlet_subgrade_trials.json')
    bed,fill=trial['bed'],trial['best'][0]
    existing = scene.get_all_level_actors()
    assert all(a.get_actor_label() not in (BED,FILL) for a in existing)
    assert all((AI/f'references/mansion-ditch/outlet_layered_{name}.png').stat().st_size>100000
               for name in ('bank','ground','approach'))
    plants = [actor for actor in existing if actor.get_actor_label().startswith(geometry['IGNORE_PREFIXES'])]
    with unreal.ScopedEditorTransaction('Attach the east outlet foundations'):
        footing = spawn(bed,BED)
        terrain = spawn(fill,FILL)
        contacts = []
        for x,y,z,clearance,normal in bed['support']:
            found,actor,slope = ground(x,y,existing+[terrain])
            assert actor==BED and abs(found-z)<.025 and slope>.7 and 0<clearance<9, (x,y,actor,found,z)
            contacts.append([x,y,z,clearance])
        gap_checks = []
        for x,y,z in fill['covered']:
            found,name,_ = ground(x,y,plants)
            assert name in (BED,FILL) and found>=z-.02, (x,y,found,z)
            gap_checks.append([x,y,found,name])
        assert len(gap_checks)>=100
        roots = [r['root_contact_cm']+[r['support']] for r in receipt['service_plants']]
        protected = receipt['service_route']['corridor_cm']+roots
        for x,y,z,label in protected:
            found,name,_ = ground(x,y,plants)
            assert name==label and abs(found-z)<=.11, (x,y,name,label,found,z)
        receipt['outlet_ground'] = [
            dict(label=name,path=spec['path'],source=spec['source'],position_cm=spec['origin_cm'],yaw=spec['yaw'],scale=[1,1,1])
            for name,spec in ((BED,bed),(FILL,fill))]
        receipt['outlet_foundation'] = dict(
            bed_probes_cm=contacts, terrain_probes_cm=gap_checks,
            west_overlap=bed['west'], east_overlap=bed['east'], lower_tie_points=fill['shared'],
            scope='Terrain closes the open gap and reaches both future pipe joints. Fine bedding, upstream cut and pipe installation are pending.')
        temp = receipt_path.with_suffix('.outlet.tmp')
        temp.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
        assert LEVEL.save_current_level()
        temp.replace(receipt_path)
        unreal.log(f'[OutletFoundation] Saved {len(gap_checks)} ground spans and {len(contacts)} pipe joint samples.')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
