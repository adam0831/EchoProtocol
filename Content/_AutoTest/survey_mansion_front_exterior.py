"""Find stacked exterior faces and identify the slabs visible at the front joins."""

from collections import defaultdict
import json
from pathlib import Path
import re
import runpy
import sys
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
V = unreal.Vector
LEVEL = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
COMMAND = unreal.SystemLibrary.get_command_line()
VERIFY = '-VerifyFrontExterior' in COMMAND
RUN = 1
RESTART = False


def trace(world,x,z,ignore):
    result=unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(x,-180,z),V(x,125,z),'Pawn',True,ignore,unreal.DrawDebugTrace.NONE,True)
    return result.to_tuple() if result else None


def name(actor):
    if isinstance(actor,unreal.StaticMeshActor):
        return actor.static_mesh_component.static_mesh.get_name()
    return actor.get_name()


def survey(world,player):
    heights=(*range(345,406,2),*range(670,766,2))
    combines=defaultdict(list)
    overlaps=defaultdict(list)
    hits=set()
    for x in range(15,3615,15):
        for z in heights:
            first=trace(world,x,z,[player])
            if not first:
                continue
            nearest=first[9]
            hits.add((x,z))
            combines[(name(nearest),round(first[5].y,2))].append([x,z])
            following=trace(world,x,z,[player,nearest])
            if following and abs(following[5].y-first[5].y)<1.25:
                overlaps[tuple(sorted((name(nearest),name(following[9]))))].append([x,z,round(first[5].y,2)])
    data={'first_faces':[dict(mesh=key[0],plane_y=key[1],samples=len(found),positions=found)
                         for key,found in sorted(combines.items())],
          'coplanar_pairs':[dict(meshes=key,samples=len(found),positions=found)
                           for key,found in sorted(overlaps.items())]}
    reports=ROOT/'AI/test_runs'
    baseline=reports/'mansion_front_exterior_survey.json'
    if not VERIFY:
        baseline.write_text(json.dumps(data)+'\n',encoding='utf-8')
        return
    original=json.loads(baseline.read_text(encoding='utf-8'))
    prior_hits={tuple(point) for face in original['first_faces'] for point in face['positions']}
    lost=sorted(prior_hits-hits)
    ceilings={face for face in RECESSED}
    pairs=[pair for pair in data['coplanar_pairs'] if ceilings.intersection(pair['meshes'])]
    data=dict(run=RUN,sections=len(heights)*240,remaining_pairs=pairs,missing_faces=lost,
              passed=not pairs and not lost,minor_edge_pairs=data['coplanar_pairs'])
    (reports/f'mansion_facade_joins_{RUN:02}.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[FrontExterior] Surveyed {len(combines)} visible faces and {len(overlaps)} stacked pairs.')
    assert combines and data['passed'], f'Remaining slab conflicts: {len(pairs)}. Missing faces: {len(lost)}.'
    old=sys.argv
    try:
        sys.argv=['mansion_live_checklist.py','--checks-passed',str(RUN)]
        runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'),run_name='__main__')
    finally:
        sys.argv=old


def tick(_):
    global RUN,RESTART
    world=EDITOR.get_game_world()
    if RESTART:
        if world is None:
            RESTART=False
            RUN+=1
            LEVEL.editor_request_begin_play()
        return
    if not world or unreal.GameplayStatics.get_time_seconds(world)<1:
        return
    try:
        player=unreal.GameplayStatics.get_player_character(world,0)
        assert player
        survey(world,player)
        RESTART=VERIFY and RUN<5
    except Exception:
        unreal.log_error(traceback.format_exc())
    finally:
        LEVEL.editor_request_end_play()
        if not RESTART:
            unreal.unregister_slate_post_tick_callback(callback)
            unreal.SystemLibrary.quit_editor()


assert EDITOR.get_editor_world().get_name()=='L_EchoProtocol_Mansion_Landscape'
RECESSED=json.loads((ROOT/'AI/test_runs/mansion_facade_meshes.json').read_text(encoding='utf-8')) if VERIFY else {}
callback=unreal.register_slate_post_tick_callback(tick)
LEVEL.editor_request_begin_play()
