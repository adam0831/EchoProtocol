"""Measure where the original native ground can support a link toward the service entry."""
import json
from pathlib import Path

import unreal

WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ROOT = Path(unreal.Paths.project_dir())
V = unreal.Vector
APPROACH = ROOT / 'AI/mansion_fresh_level.json'


def sample(x,y):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        WORLD,V(x,y,900),V(x,y,-550),'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
    if hit:
        data = hit.to_tuple()
        return [x,y,round(data[5].z,2),round(data[7].z,3),data[9].get_actor_label()]
    return [x,y,None,None,None]


def main():
    assert WORLD.get_name() == 'L_EchoProtocol_Mansion'
    receipt = json.loads(APPROACH.read_text(encoding='utf-8'))
    assert receipt['start_cm'][:2] == [5640,1475]
    rows = [sample(x,y) for x in range(3550,5801,25) for y in range(975,1976,25)]
    path = ROOT/'AI/mansion_service_approach_survey.json'
    path.write_text(json.dumps(dict(step_cm=25,rows=rows),indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[ServiceApproach] Measured {len(rows)} original ground samples')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
