"""Verify the saved material weights, collision and player walks in fresh Windows PIE."""

import hashlib
import json
import math
from pathlib import Path
import re
import traceback

import unreal

ROOT = Path(unreal.Paths.project_dir())
QA = ROOT/'AI/test_runs'
SOURCE = ROOT/'SourceArt/MansionLandscape'
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
V = unreal.Vector
CMD = unreal.SystemLibrary.get_command_line()
STAGE = re.search(r'-EstatePaintStage=(lawn|garden|hills)',CMD)[1]
RUN = re.search(r'-EstatePaintRun=(\d+)',CMD)[1]
grade = json.loads((SOURCE/'estate_grade.json').read_text(encoding='utf-8'))
recipe = json.loads((SOURCE/'estate_paint.json').read_text(encoding='utf-8'))
result = dict(stage=STAGE,run=int(RUN),probes=0,reached=[])
state = {}


def saved_audits():
    editor_world = EDITOR.get_editor_world()
    assert hashlib.sha256((SOURCE/'estate_grade.r16').read_bytes()).hexdigest()==recipe['grade_sha256']
    for filename,cmd,key in (
        ('estate_surface_latest.json','Faultline.EstateSurfaceAudit','surface'),
        ('estate_ground_latest.json','Faultline.EstateGroundCheck','ground'),
    ):
        latest = QA/filename
        latest.unlink(missing_ok=True)
        unreal.SystemLibrary.execute_console_command(editor_world,cmd)
        assert latest.is_file(),f'No fresh audit from {cmd}'
        result[key] = json.loads(latest.read_text(encoding='utf-8-sig'))
    ground = result['ground']
    for name in ('ground_holes','height_errors','component_join_errors','below_horizon_void'):
        assert not ground[name], (name,ground[name][:3])
    surface = result['surface']
    assert surface['empty_vertices']==0 and surface['vertices_per_layer']==grade['vertices']**2
    for name,row in surface['layers'].items():
        assert row['mismatched']==0,(name,row)
    for name,value in recipe['tints'].items():
        assert all(abs(a-b)<.002 for a,b in zip(surface['tints'][name],value)),name
    layer_data = {}
    for name,expected in recipe['layers'].items():
        raw = (SOURCE/(name+'.r8')).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==expected,name
        layer_data[name] = raw
    result['paint_probes'] = []
    for row in recipe['stages'][STAGE]['points']:
        x = round((row['x_cm']-grade['origin_cm'][0])/grade['spacing_cm'])
        y = round((row['y_cm']-grade['origin_cm'][1])/grade['spacing_cm'])
        weight = layer_data[row['layer']][y*grade['vertices']+x]
        assert weight>=row['minimum'],(row,weight)
        result['paint_probes'].append(dict(row,weight=weight))
    if STAGE=='hills':
        assert set(surface['far_detail_layers'])=={'Meadow','Rock'}
        assert surface['layers']['Meadow']['painted']>680000
        assert surface['layers']['Soil']['painted']>60000
        assert surface['layers']['Rock']['painted']>50000


def walk_support(world,player,x,y):
    result['probes'] += 1
    row = unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(x,y,2800),V(x,y,-700),'Pawn',True,[player],unreal.DrawDebugTrace.NONE,True)
    hit = row.to_tuple() if row else None
    assert hit and isinstance(hit[9],unreal.Landscape),(x,y,hit)
    return hit[5].z


def routes_for(world,player):
    routes = {
        'lawn': [[(-1900,1420),(-1500,1750),(-1050,1900),(-700,2100),(-560,2490)],
                 [(400,4400),(925,4600),(1570,4910),(2350,4750)]],
        'garden': [[(-1800,3140),(-1250,3130),(-650,3130),(-250,3130),(410,3110),(1050,3220),(1830,3250)],
                   [(3980,1150),(4320,1140),(4610,1050),(4860,1000),(5100,990),(5300,1180),(5640,1475)]],
        'hills': [[(7000,4500),(7480,4500),(7800,4600),(8175,4700),(8525,4800),(8900,4875),
                   (8175,4700),(7480,4500),(7000,4500)]],
    }[STAGE]
    return [[(x,y,walk_support(world,player,x,y)) for x,y in r] for r in routes]


def begin_walk(player,movement,now):
    x,y,z = state['walks'][state['walk']][0]
    movement.stop_movement_immediately()
    assert player.set_actor_location(V(x,y,z+93),False,True)
    state.update(index=0,time=now)


def finish(error=None):
    result.update(passed=not error,error=error)
    (QA/f'mansion_paint_{STAGE}_{RUN}.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[GroundPaintQA] {STAGE} {RUN} {"FAIL" if error else "PASS"}\n{error or ""}')
    unreal.unregister_slate_post_tick_callback(callback)
    LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(_delta):
    try:
        world = EDITOR.get_game_world()
        if not world:
            return
        now = unreal.GameplayStatics.get_time_seconds(world)
        if now<1.0:
            return
        player = unreal.GameplayStatics.get_player_character(world,0)
        assert player and player.get_class().get_name()=='EchoTraversalCharacter'
        movement = player.get_component_by_class(unreal.CharacterMovementComponent)
        if not state:
            capsule = player.get_component_by_class(unreal.CapsuleComponent)
            assert capsule.get_scaled_capsule_radius()==42 and capsule.get_scaled_capsule_half_height()==90
            assert len(unreal.GameplayStatics.get_all_actors_of_class(world,unreal.Landscape))==1
            state.update(walks=routes_for(world,player),walk=0)
            begin_walk(player,movement,now)
            return
        route = state['walks'][state['walk']]
        if state['index']==len(route):
            state['walk'] += 1
            if state['walk']==len(state['walks']):
                finish()
            else:
                begin_walk(player,movement,now)
            return
        x,y,z = route[state['index']]
        actual = player.get_actor_location()
        distance = math.hypot(x-actual.x,y-actual.y)
        foot = actual.z-90
        assert now-state['time']<8 and foot>-525, f'Stuck or fell at {actual} going to {(x,y,z)}'
        if distance<10 and abs(foot-z)<9 and movement.is_moving_on_ground():
            movement.stop_movement_immediately()
            result['reached'].append([x,y,round(foot,1)])
            state.update(index=state['index']+1,time=now)
        elif distance>.1:
            player.add_movement_input(V((x-actual.x)/distance,(y-actual.y)/distance,0),
                                      min(1.,max(.19,distance/75)),True)
    except Exception:
        finish(traceback.format_exc())


callback = unreal.register_slate_post_tick_callback(tick)
try:
    saved_audits()
    LEVELS.editor_request_begin_play()
except Exception:
    finish(traceback.format_exc())
