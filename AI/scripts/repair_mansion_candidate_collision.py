"""Enable complex collision on the provider rock and ground candidates."""

import json
import runpy
from pathlib import Path

import unreal


AI = Path(unreal.Paths.project_dir())/'AI'
g = runpy.run_path(str(AI/'scripts/survey_mansion_outlet_supports.py'))
read,ground,SCENE,V = (g[key] for key in ('read','ground','SCENE','V'))
LIB = unreal.EditorAssetLibrary
EDITOR = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)


def trace_count(mesh):
    existing = SCENE.get_all_level_actors()
    x,y = 13000,14000
    actor = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,V(x,y,-600))
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(mesh)
    component.set_collision_profile_name('BlockAll')
    try:
        bounds = mesh.get_bounding_box()
        width,depth = bounds.max.x-bounds.min.x,bounds.max.y-bounds.min.y
        return sum(ground(x+bounds.min.x+width*px/10.,y+bounds.min.y+depth*py/10.,
                          existing,top=900,bottom=-1400)[0] is not None
                   for px in range(1,10) for py in range(1,10))
    finally:
        assert SCENE.destroy_actor(actor)


def main():
    checks = {}
    for name,spec in read('mansion_ground_candidates.json').items():
        mesh = LIB.load_asset(spec['path'])
        assert LIB.get_metadata_tag(mesh,'AI_Source')==spec['source']
        before = trace_count(mesh)
        count = mesh.get_num_sections(0)
        sections = [EDITOR.is_section_collision_enabled(mesh,0,index) for index in range(count)]
        if not all(sections):
            for index in range(count):
                EDITOR.enable_section_collision(mesh,True,0,index)
        after = trace_count(mesh)
        if before == 0 and after > 0:
            assert LIB.save_loaded_asset(mesh)
        checks[name] = dict(num_sections=count,enabled_before=sections,before=before,after=after)
    (AI/'mansion_ground_collision_receipt.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[GroundCollision] {checks}')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
