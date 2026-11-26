"""Measure the saved terrain around the proposed ditch outlet."""
import json
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
V = unreal.Vector
WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
PLANT_LABELS = ('Service path shrub','Rock bank planting','Drainage shade tree','East slope pine')


def main():
    assert WORLD.get_name() == 'L_EchoProtocol_Mansion'
    ignored = [actor for actor in ACTORS.get_all_level_actors() if actor.get_actor_label().startswith(PLANT_LABELS)]
    mesh_ground = {}
    for x in range(4550,9051,50):
        for y in range(1560,4261,50):
            hit = unreal.SystemLibrary.line_trace_single_by_profile(
                WORLD,V(x,y,800),V(x,y,-1200),'Pawn',True,ignored,unreal.DrawDebugTrace.NONE,True)
            if hit:
                row = hit.to_tuple()
                mesh_ground[f'{x},{y}'] = [round(row[5].z,2),row[9].get_actor_label()]
    assert '5300,1560' in mesh_ground and len(mesh_ground)>3000
    (AI/'mansion_outlet_survey.json').write_text(
        json.dumps({'step_cm':50,'surface':mesh_ground},separators=(',',':'))+'\n',encoding='utf-8')
    unreal.log(f'[MansionOutlet] Surveyed {len(mesh_ground)} ground locations')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
