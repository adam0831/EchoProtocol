"""Check the new real-player start, path collision, provenance and fall recovery."""
import json
import hashlib
import math
import re
import runpy
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT / 'AI'
TOOLS = AI / 'test_runs'
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LIB = unreal.EditorAssetLibrary
REGISTRY = unreal.AssetRegistryHelpers.get_asset_registry()
COMMAND = unreal.SystemLibrary.get_command_line()
STAGE = re.search(r'-MansionFreshState=([a-z_]+)',COMMAND)[1]
TEST = int(re.search(r'-MansionFreshRun=(\d+)',COMMAND)[1])
LANDSCAPE_STAGE = STAGE in ('landscape_build','landscape_blendgrade','landscape_house_pad',
                            'landscape_drive_pad')
SHIP_MAP = '/Game/Maps/L_EchoProtocol_Mansion' + ('_Landscape' if LANDSCAPE_STAGE else '')
PLACEMENT = json.loads((AI/'mansion_fresh_level.json').read_text(encoding='utf-8'))
if LANDSCAPE_STAGE:
    PLACEMENT.update(json.loads((AI/'landscape_staging_receipt.json').read_text(encoding='utf-8')))
RESULT = TOOLS/f'mansion_fresh_{STAGE}_{TEST:02}.json'
V = unreal.Vector
PLANT_STAGES = ('service_plants','service_plants_view')
EDGE_STAGES = ('service_blend','service_blend_view')
DITCH_STAGES = ('ditch_study','ditch_grade')
OUTDOOR_STUDIES = (*DITCH_STAGES,'gate_study','ditch_outlet','guard_study','service_edge_colour',
                   'outlet_pipe','driveway_grade','guard_hut_fit','outlet_supports','drive_bed','ditch_preflight',
                   'landscape_before','landscape_references','landscape_grades')
SERVICE_STAGES = ('service_fit','service_repair','service_view',*PLANT_STAGES,*EDGE_STAGES,*OUTDOOR_STUDIES)


def finish(error=None):
    output.update(passed=error is None,error=error)
    RESULT.write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[MansionFreshQA] {"PASS" if error is None else "FAIL"} {STAGE} {TEST}: {output}')
    if 'callback' in globals():
        unreal.unregister_slate_post_tick_callback(callback)
        LEVELS.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def measure_windows(manifest):
    candidates = []
    for path, row in manifest.items():
        name = path.rsplit('.',1)[-1]
        if not name.startswith('SM_UrbanApartmentsFacade_WindowCentered'):
            continue
        mesh = LIB.load_asset(path)
        bounds = mesh.get_bounding_box()
        size = bounds.max - bounds.min
        assert mesh.get_num_triangles(0) > 12 and size.y > 15
        assert row['license'] == 'CC0-1.0'
        candidates.append(dict(name=name,path=path,source=row['source'],
                               size_cm=[round(i,2) for i in (size.x,size.y,size.z)]))
    assert len(candidates) == 3
    candidates.sort(key=lambda item: item['name'])
    planned = json.loads((ROOT/'docs/floorplans/mansion_design.json').read_text(encoding='utf-8'))
    openings = []
    for floor, level in planned['rooms'].items():
        for room, face, offset, width_m, _ in level.get('windows', []):
            width = width_m * 100
            choices = [m['name'] for m in candidates if abs(m['size_cm'][0]-width) <= .05*width]
            openings.append(dict(floor=floor,room=room,face=face,offset_m=offset,width_cm=width,candidates=choices))
    assert len(openings) == 28
    return dict(candidates=candidates,openings=openings)


def audit():
    world = EDITOR.get_editor_world()
    assert world.get_name() == SHIP_MAP.rsplit('/',1)[-1], world.get_name()
    settings = world.get_world_settings()
    assert settings.get_editor_property('default_game_mode').get_name() == 'EchoTraversalMode'
    assert settings.get_editor_property('kill_z') == PLACEMENT['kill_z']
    if LANDSCAPE_STAGE:
        audit_estate_landscape(world)
        if STAGE=='landscape_house_pad':
            verify_landscape_house_pad(world)
        if STAGE=='landscape_drive_pad':
            verify_landscape_drive_pad(world)
        return
    manifest = {row['path']:row for row in json.loads((AI/'asset_manifest.json').read_text(encoding='utf-8'))['assets']}
    expected = {i['label']:i['path'] for i in [PLACEMENT['ground'],*PLACEMENT['planted'],
                *PLACEMENT.get('surroundings',[]),*PLACEMENT.get('east_pines',[]),
                *PLACEMENT.get('service_ground',[]),*PLACEMENT.get('service_plants',[]),
                *PLACEMENT.get('outlet_ground',[]),*PLACEMENT.get('drive_ground',[])]}
    audit_rows = []
    for actor in SCENE.get_all_level_actors():
        if not isinstance(actor,unreal.StaticMeshActor):
            continue
        component = actor.get_component_by_class(unreal.StaticMeshComponent)
        mesh = component.get_editor_property('static_mesh')
        name = actor.get_actor_label()
        path = mesh.get_path_name()
        assert expected.pop(name,None) == path
        assert mesh.get_num_triangles(0) > 12
        assert manifest[path]['license'] == 'CC0-1.0'
        assert manifest[path]['source'].startswith('https://polyhaven.com/a/')
        scale = actor.get_actor_scale3d()
        assert [scale.x,scale.y,scale.z] == [1,1,1]
        assert component.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION
        for slot in range(component.get_num_materials()):
            material = component.get_material(slot)
            assert material and LIB.get_metadata_tag(material,'AI_Source').startswith('https://polyhaven.com/a/'), f'{name} material {slot}'
        audit_rows.append(dict(actor=name,path=path,triangles=mesh.get_num_triangles(0),slots=component.get_num_materials()))
    assert not expected, f'Missing expected assets: {expected}'
    if STAGE != 'start':
        config = (ROOT/'Config/DefaultEngine.ini').read_text(encoding='utf-8')
        assert f'GameDefaultMap={SHIP_MAP}.L_EchoProtocol_Mansion' in config
        assert f'EditorStartupMap={SHIP_MAP}.L_EchoProtocol_Mansion' in config
    if STAGE in ('retired','deleted','compare','handoff'):
        for name in ('L_EchoProtocol_Operations','L_EchoProtocol_Facility'):
            assert not (ROOT/f'Content/Maps/{name}.umap').exists(), f'{name} still has an active map package'
            vault = ROOT/f'Content/_ToDelete/FacilityRetirement/{name}.umap'
            assert vault.is_file() if STAGE == 'retired' else not vault.exists(), name
    if STAGE in ('compare','handoff'):
        study = AI/'references/mansion-drainage'
        for file in ('game_01.png','compare_01.png','differences.md'):
            assert (study/file).is_file(), file
    if STAGE == 'windows':
        output['windows'] = measure_windows(manifest)
    if STAGE in ('sky','hills_study','hills','hills_fix','hills_view','pines','pines_view'):
        lights = [actor for actor in SCENE.get_all_level_actors() if isinstance(actor,unreal.SkyLight)]
        assert len(lights) == 1
        sky = lights[0].get_component_by_class(unreal.SkyLightComponent)
        cube = sky.get_editor_property('cubemap')
        assert isinstance(cube,unreal.TextureCube) and cube.get_path_name() == PLACEMENT['sky']['path']
        assert not sky.get_editor_property('real_time_capture')
        assert sky.get_editor_property('source_type') == unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP
        assert LIB.get_metadata_tag(cube,'AI_License') == 'CC0-1.0'
        assert LIB.get_metadata_tag(cube,'AI_Source') == 'https://polyhaven.com/a/overcast_soil_puresky'
        output['sky'] = cube.get_path_name()
    if STAGE in ('hills_study','hills','hills_fix','hills_view','pines','pines_view'):
        study = AI/'references/mansion-hills'
        photos = [row for row in json.loads((study/'sources.json').read_text(encoding='utf-8')) if 'file' in row]
        notes = (study/'notes.md').read_text(encoding='utf-8')
        assert len({row['page'] for row in photos}) >= 5
        for row in photos:
            assert (study/row['file']).is_file() and row['file'] in notes
        output['reviewed_photos'] = len(photos)
    if STAGE in ('hills','hills_fix','hills_view','pines','pines_view'):
        assert PLACEMENT['surroundings'] and len(PLACEMENT['surroundings']) >= 2
        output['terrain_join_hits'] = verify_terrain_coverage(world)
    if STAGE == 'hills_view':
        for file in ('game_03.png','join_03.png','compare_03.png','differences.md'):
            assert (AI/'references/mansion-drainage'/file).is_file(), file
    if STAGE in ('pines','pines_view'):
        output['pine_contacts'] = verify_pine_roots(world)
    if STAGE == 'pines_view':
        for file in ('game_04.png','join_04.png','compare_04.png','differences.md'):
            assert (AI/'references/mansion-drainage'/file).is_file(), file
    if STAGE == 'service_study' or STAGE in SERVICE_STAGES:
        study = AI/'references/mansion-service-path'
        photos = [row for row in json.loads((study/'sources.json').read_text(encoding='utf-8')) if 'file' in row]
        notes = (study/'notes.md').read_text(encoding='utf-8')
        assert len({row['page'] for row in photos}) >= 5
        assert all((study/row['file']).is_file() and row['file'] in notes for row in photos)
        output['reviewed_photos'] = len(photos)
    if STAGE in SERVICE_STAGES:
        output['service_corridor_checks'] = verify_service_corridor(world)
        assert len(PLACEMENT['service_route']['waypoints_cm']) >= 2
    if STAGE in ('service_repair','service_view',*PLANT_STAGES,*EDGE_STAGES,*OUTDOOR_STUDIES):
        output['service_edge_checks'] = verify_service_edge(world)
    if STAGE == 'service_view':
        for file in ('game_01.png','game_03.png','join_03.png','compare_02.png','differences.md'):
            assert (AI/'references/mansion-service-path'/file).is_file(), file
    if STAGE == 'finish_wood':
        output['oak_finish'] = verify_finish('oak')
    if STAGE in ('finish_stone','finish_tile'):
        kind = STAGE.removeprefix('finish_')
        output['floor_finish'] = verify_finish(kind)
    if STAGE in ('source_credits','service_plants_view','service_blend_view','service_edge_colour'):
        output['source_credits'] = verify_source_credits(manifest,audit_rows)
    if STAGE in (*PLANT_STAGES,*EDGE_STAGES,*OUTDOOR_STUDIES):
        output['service_plant_contacts'] = verify_service_plants(world)
    if STAGE == 'service_plants_view':
        study = AI/'references/mansion-service-path'
        for file in ('game_04.png','join_04.png','compare_03.png','differences.md'):
            assert (study/file).is_file(), file
    if STAGE in (*EDGE_STAGES,*OUTDOOR_STUDIES):
        output['service_edge_blend'] = verify_service_edge_blend(world)
    if STAGE in (*DITCH_STAGES,'gate_study','guard_study'):
        kind = {'gate_study':'gate','guard_study':'guard'}.get(STAGE,'ditch')
        study = AI/f'references/mansion-{kind}'
        sources = json.loads((study/'sources.json').read_text(encoding='utf-8'))
        notes = (study/'notes.md').read_text(encoding='utf-8')
        assert len({row['page'] for row in sources}) == 5
        assert all((study/row['file']).stat().st_size > 20000 and row['file'] in notes for row in sources)
        assert (study/'compare_01.png').stat().st_size > 120000
        output[f'{kind}_reference_photos'] = len(sources)
    if STAGE == 'guard_study':
        assert (AI/'references/mansion-guard/game_01.png').stat().st_size > 10000
    if STAGE == 'gate_study':
        study = AI/'references/mansion-gate'
        measurements = json.loads((study/'native_gate_measurements.json').read_text(encoding='utf-8-sig'))
        left,right = measurements['large_iron_gate']['bounds_cm'][0]
        assert 290 < right-left < 300
        assert (study/'game_01.png').stat().st_size > 10000
        output['gate_native_width_cm'] = round(right-left,1)
    if STAGE == 'ditch_grade':
        output['ditch_grade'] = verify_ditch_grade(world)
    if STAGE == 'ditch_outlet':
        output['ditch_outlet'] = verify_ditch_outlet(world)
    if STAGE == 'service_edge_colour':
        output['rock_colour_transition'] = verify_rock_colour()
    if STAGE == 'outlet_pipe':
        output['ditch_outlet'] = verify_ditch_outlet(world)
        output['outlet_pipe'] = verify_outlet_pipe(world)
    if STAGE in ('driveway_grade','guard_hut_fit'):
        output['driveway_grade'] = verify_driveway_grade(world)
    if STAGE=='outlet_supports':
        output['outlet_foundation'] = verify_outlet_foundation(world)
    if STAGE=='drive_bed':
        output['drive_bed'] = verify_drive_bed(world)
    if STAGE=='ditch_preflight':
        output['outlet_foundation'] = verify_outlet_foundation(world)
        output['drive_bed'] = verify_drive_bed(world)
        output['ditch_preflight'] = verify_ditch_preflight(world)
    if STAGE in ('landscape_before','landscape_references','landscape_grades'):
        output[STAGE] = verify_landscape_preparation()
    if STAGE == 'guard_hut_fit':
        import runpy
        runpy.run_path(str((AI.parent)/'Content/_AutoTest/verify_guard_measurements.py'))
    if STAGE == 'service_blend_view':
        study = AI/'references/mansion-service-path'
        for file in ('game_05.png','join_05.png','compare_04.png','differences.md'):
            assert (study/file).is_file(), file
    output.update(visible_meshes=audit_rows,source_flags=0)


def verify_finish(kind):
    receipt = json.loads((AI/f'mansion_{kind}_finish.json').read_text(encoding='utf-8'))
    study = AI/f'references/mansion-{kind}'
    photos = [row for row in json.loads((study/'sources.json').read_text(encoding='utf-8')) if 'file' in row]
    notes = (study/'notes.md').read_text(encoding='utf-8')
    assert len({row['page'] for row in photos}) >= 5
    assert all((study/row['file']).is_file() and row['file'] in notes for row in photos)
    assert (study/'sample.png').is_file()
    asset = LIB.load_asset(receipt['path'])
    assert isinstance(asset,unreal.MaterialInstanceConstant)
    assert asset.get_editor_property('parent').get_path_name() == receipt['parent']
    assert LIB.get_metadata_tag(asset,'AI_Source') == receipt['source']
    edit = unreal.MaterialEditingLibrary
    for parameter,value in receipt['parameters'].items():
        assert abs(edit.get_material_instance_scalar_parameter_value(asset,parameter)-value) < .001, parameter
    resolution = receipt['resolution']
    pixels = (resolution,resolution) if isinstance(resolution,int) else tuple(resolution)
    for parameter,path in receipt['textures'].items():
        texture = edit.get_material_instance_texture_parameter_value(asset,parameter)
        assert isinstance(texture,unreal.Texture2D) and texture.get_path_name()==path
        assert texture.get_editor_property('srgb') == (parameter in ('BaseColor','SecondaryColor'))
        assert LIB.get_metadata_tag(texture,'AI_Source') == receipt['source']
        assert LIB.get_metadata_tag(texture,'AI_License') == 'CC0-1.0'
        assert (texture.blueprint_get_size_x(),texture.blueprint_get_size_y())==pixels
        if parameter=='NormalMap':
            assert texture.get_editor_property('compression_settings') == unreal.TextureCompressionSettings.TC_NORMALMAP
            assert not texture.get_editor_property('flip_green_channel')
        if parameter=='RoughnessMap':
            assert texture.get_editor_property('compression_settings') == unreal.TextureCompressionSettings.TC_MASKS
    return receipt


def verify_source_credits(manifest,audit_rows):
    windows = measure_windows(manifest)['candidates']
    source_set = {manifest[row['path']]['source'] for row in audit_rows}
    source_set.update(row['source'] for row in windows)
    source_set.add(PLACEMENT['sky']['source'])
    for kind in ('oak','stone','tile'):
        finish = verify_finish(kind)
        assert finish['license']=='CC0-1.0'
        source_set.add(finish['source'])
    credits = (ROOT/'CREDITS.md').read_text(encoding='utf-8-sig')
    assert 'Powered by Poly Haven' in credits
    matched = {}
    for source in source_set:
        assert source.startswith('https://polyhaven.com/a/')
        rows = [line.strip() for line in credits.splitlines() if f'({source})' in line and 'CC0' in line]
        assert rows, f'Missing source or license credit for {source}'
        matched[source] = rows[-1]
    return matched


def verify_terrain_coverage(world):
    covered = []
    expected = {item['label'] for item in PLACEMENT['surroundings']}
    if STAGE in ('hills_fix','hills_view','pines','pines_view'):
        coordinates = [(x,y) for x,y,_,_ in PLACEMENT['terrain_probe_survey']]
        coordinates.extend((x,y) for x,y,_ in PLACEMENT['ridge_foot_probes_cm'])
    else:
        coordinates = PLACEMENT['terrain_probe_xy_cm']
    pines = placed_pines().values()
    for x,y in coordinates:
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,1000),V(x,y,-1200),'Pawn',True,list(pines),unreal.DrawDebugTrace.NONE,True)
        assert hit, f'Open terrain at X {x} Y {y}'
        data = hit.to_tuple()
        actor = data[9]
        assert actor is not None and actor.get_actor_label() in expected | {PLACEMENT['ground']['label']}, (x,y,data)
        covered.append([x,y,round(data[5].z,2),actor.get_actor_label()])
    return covered


def placed_pines():
    labels = {record['label'] for record in PLACEMENT.get('east_pines',[])}
    return {actor.get_actor_label():actor for actor in SCENE.get_all_level_actors()
            if actor.get_actor_label() in labels}


def verify_pine_roots(world):
    pines = placed_pines()
    assert len(pines) == 9
    hits = []
    for record in PLACEMENT['east_pines']:
        tree = pines[record['label']]
        x,y,ground_z = record['root_contact_cm']
        root = tree.get_actor_location()
        yaw = math.radians(tree.get_actor_rotation().yaw)
        local_x = record['local_root_x_cm']
        assert math.hypot(root.x + local_x*math.cos(yaw) - x,root.y + local_x*math.sin(yaw) - y) <= 1
        assert abs(root.z + record['local_trunk_base_z_cm'] - ground_z) <= 1
        hit = unreal.SystemLibrary.line_trace_single_by_profile(world,V(x,y,ground_z+20),V(x,y,ground_z-20),
            'Pawn',True,list(pines.values()),unreal.DrawDebugTrace.NONE,True)
        assert hit, record['label']
        data = hit.to_tuple()
        assert data[9].get_actor_label() == record['support'] and abs(data[5].z-ground_z) < .1
        hits.append(dict(tree=record['label'],support=record['support'],base_cm=[x,y,ground_z]))
    return hits


def verify_service_corridor(world):
    measured = PLACEMENT['service_route']['corridor_cm']
    assert len(measured) >= 50
    expected_new_ground = PLACEMENT['service_ground'][0]['label']
    assert sum(row[3]==expected_new_ground for row in measured) >= 12
    checks = 0
    plants = list(service_plants().values())
    for x,y,z,label in measured:
        for dx,dy in ((0,0),(-50,0),(50,0),(0,-50),(0,50)):
            hit = unreal.SystemLibrary.line_trace_single_by_profile(
                world,V(x+dx,y+dy,800),V(x+dx,y+dy,-550),'Pawn',True,plants,unreal.DrawDebugTrace.NONE,True)
            assert hit, f'Gap across outdoor path near {x},{y}'
            data = hit.to_tuple()
            if dx==dy==0:
                assert abs(data[5].z-z) < .10 and data[9].get_actor_label() == label
            else:
                assert abs(data[5].z-z) <= 38.01, (x,y,dx,dy)
            checks += 1
    return checks


def verify_service_edge(world):
    measured = PLACEMENT['service_route']['lower_edge_probes_cm']
    assert len(measured) >= 74
    plants = list(service_plants().values())
    for x,y,z,label in measured:
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,800),V(x,y,-550),'Pawn',True,plants,unreal.DrawDebugTrace.NONE,True)
        assert hit, f'Open ground beside the service path near {x},{y}'
        data = hit.to_tuple()
        assert abs(data[5].z-z) < .1 and data[9].get_actor_label() == label
    return len(measured)


def verify_service_edge_blend(world):
    blend = PLACEMENT['service_edge_blend']
    actors = SCENE.get_all_level_actors()
    shoulder, = [actor for actor in actors if actor.get_actor_label() == blend['label']]
    other = [actor for actor in actors if actor != shoulder]
    plants = list(service_plants().values())

    def hit(x, y, ignore):
        result = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,900),V(x,y,-900),'Pawn',True,ignore,unreal.DrawDebugTrace.NONE,True)
        if result:
            row = result.to_tuple()
            return row[9].get_actor_label(), row[5].z
        return None, None

    visible = blend['lift_samples_cm']
    joined = blend['overlap_samples_cm']
    slope = [actor for actor in actors if actor.get_actor_label() != 'East service approach lower slope']
    assert len(visible) >= 9 and len(joined) >= 14
    for x,y,base,z in visible:
        assert 8 < z - base <= 65
        _, native_z = hit(x,y,other)
        _, ground_z = hit(x,y,slope)
        assert abs(native_z-z) <= .11 and abs(ground_z-base) <= .11, (x,y,base,ground_z,native_z)
    for x,y,base,z,label in joined:
        name, ground_z = hit(x,y,[*plants,shoulder])
        _, native_z = hit(x,y,other)
        assert name == label and abs(ground_z-base) <= .11 and abs(native_z-z) <= .11, (x,y,label)
        assert 1 <= ground_z-native_z <= 70
    for x,y,ceiling in blend['basement_clearance_samples_cm']:
        _, height = hit(x,y,other)
        assert height is None or height <= ceiling
    rim = blend['rim_samples_cm']
    assert rim
    for x,y,z,base,delta in rim:
        _, height = hit(x,y,[*plants,shoulder])
        assert abs(base-height) <= .11 and delta >= 4 and height-z >= 3.9, (x,y,z,height)
    return dict(lift_points=len(visible), overlap_points=len(joined),
                basement_clearance_points=len(blend['basement_clearance_samples_cm']), buried_rim_points=len(rim))


def verify_ditch_grade(world):
    survey = json.loads((AI/'mansion_ditch_grade.json').read_text(encoding='utf-8'))
    plants = list(service_plants().values())
    plants.extend(actor for actor in SCENE.get_all_level_actors()
                  if actor.get_actor_label().startswith(('Rock bank planting','Drainage shade tree','East slope pine')))
    assert len(survey['bed']) == 465 and len(survey['centre']) == 31 and len(survey['passage']) == 175
    assert survey['entrance_cm']==[5300,1560] and survey['clear_width_cm']==240
    for x,y,z,label in survey['bed'] + survey['centre'] + survey['passage']:
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,800),V(x,y,-900),'Pawn',True,plants,unreal.DrawDebugTrace.NONE,True)
        if label is None:
            assert not hit, (x,y)
        else:
            assert hit, (x,y,label)
            row = hit.to_tuple()
            assert abs(row[5].z-z) <= .11 and row[9].get_actor_label() == label, (x,y,label)
    return dict(probes=sum(len(survey[key]) for key in ('bed','centre','passage')),
                entrance_height_cm=survey['centre'][0][2], clear_width_cm=240)


def verify_ditch_outlet(world):
    outlet = json.loads((AI/'mansion_ditch_outlet.json').read_text(encoding='utf-8'))
    plants = [actor for actor in SCENE.get_all_level_actors() if actor.get_actor_label().startswith(
        ('Service path shrub','Rock bank planting','Drainage shade tree','East slope pine'))]

    def trace(row):
        x,y,z,label = row
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,800),V(x,y,-1200),'Pawn',True,plants,unreal.DrawDebugTrace.NONE,True)
        if label is None:
            assert not hit, (x,y)
        else:
            assert hit, (x,y,label)
            measured = hit.to_tuple()
            assert abs(measured[5].z-z)<=.11 and measured[9].get_actor_label()==label, (x,y,label)

    bed, bank = outlet['bed'],outlet['receiving_ground']
    field = json.loads((AI/'mansion_outlet_survey.json').read_text(encoding='utf-8'))['surface']
    assert bed[0]['xy']==[5300,1560] and bed[0]['bed_z']==-365
    assert outlet['channel_width_cm']==120 and outlet['footpath_width_cm']==100
    for area in bed:
        x,y = area['xy']
        trace([x,y,area['existing_z'],area['actor']])
        assert area['cut_cm']<=150
        if area is not bed[0]:
            for dx,dy in ((50,0),(-50,0),(0,-50),(0,50)):
                spot = (x+dx,y+dy)
                trace([*spot,*field[f'{spot[0]},{spot[1]}']])
    for first,last in zip(bed,bed[1:]):
        assert .018 <= (first['bed_z']-last['bed_z'])/math.dist(first['xy'],last['xy']) <= .022
    pipe = outlet['pipe_crossing']
    if pipe:
        assert pipe['bed_start']==bed[-1]['bed_z'] and pipe['span_cm']<=350
        assert .018 <= (pipe['bed_start']-pipe['bed_end'])/pipe['span_cm'] <= .022
        exit_x,exit_y = pipe['end']
        trace([exit_x,exit_y,*field[f'{exit_x},{exit_y}']])
        for row in pipe['probes']:
            trace(row)
        assert pipe['ground_end'] < pipe['bed_end']
        assert bank[0][2] <= pipe['ground_end']
    for row in bank:
        trace(row)
    assert all(next_row[2]<=row[2] for row,next_row in zip(bank,bank[1:]))
    plan_points = [row['xy'] for row in bed] + ([pipe['end']] if pipe else []) + [row[:2] for row in bank]
    path = PLACEMENT['service_route']['corridor_cm']
    for a,b in zip(plan_points,plan_points[1:]):
        for step in range(11):
            xy = [a[i]+(b[i]-a[i])*step/10 for i in (0,1)]
            assert min(math.dist(xy,row[:2]) for row in path)>=160, xy
    return dict(bed_points=len(bed),receiving_points=len(bank),plan_clearance_cm=outlet['clearance_from_footpath_cm'],
                pipe_span_cm=pipe['span_cm'] if pipe else 0)


def verify_rock_colour():
    info = PLACEMENT['rock_colour_transition']
    assert info['source']=='https://polyhaven.com/a/coast_line_01'
    instance = LIB.load_asset(info['material'])
    parent = LIB.load_asset(info['parent'])
    consumers = []
    for actor in SCENE.get_all_level_actors():
        if isinstance(actor,unreal.StaticMeshActor):
            component = actor.get_component_by_class(unreal.StaticMeshComponent)
            if instance in [component.get_material(i) for i in range(component.get_num_materials())]:
                consumers.append(actor.get_actor_label())
                native = component.get_editor_property('static_mesh').get_material(0)
                assert native.get_path_name()==info['original']
    assert consumers==[info['actor']], consumers
    assert instance.get_editor_property('parent') == parent
    assert parent.get_editor_property('two_sided')
    edit = unreal.MaterialEditingLibrary
    for name,path in info['textures'].items():
        texture = edit.get_material_instance_texture_parameter_value(instance,name)
        assert texture.get_path_name()==path and texture.get_editor_property('srgb')==(name=='BaseColorTexture')
        assert LIB.get_metadata_tag(texture,'AI_Source')==info['source']
    center = edit.get_material_instance_vector_parameter_value(instance,'SeamCenterCm')
    gain = edit.get_material_instance_vector_parameter_value(instance,'SeamColorGain')
    assert [center.r,center.g]==info['center_cm']
    assert all(abs(a-b)<.00001 for a,b in zip((gain.r,gain.g,gain.b),info['gain']))
    for name,spec in (('FullBlendRadiusCm','full_radius_cm'),('BlendEndRadiusCm','fade_end_cm')):
        assert edit.get_material_instance_scalar_parameter_value(instance,name)==info[spec]
    study = AI/'references/mansion-service-path'
    scores = json.loads((study/'colour_metrics.json').read_text(encoding='utf-8'))
    assert scores['contrast_after'] < scores['contrast_before'] * .87
    assert scores['anchor_change'] < 7
    for file in ('game_06.png','join_06.png','compare_05.png'):
        assert (study/file).stat().st_size>90000
    return dict(material=info['material'],provider_textures=len(info['textures']),
                contrast_before=scores['contrast_before'],contrast_after=scores['contrast_after'])


def verify_outlet_pipe(world):
    plan = json.loads((AI/'mansion_outlet_pipe_fit.json').read_text(encoding='utf-8'))
    assert plan['license']=='CC0-1.0' and plan['source']=='https://polyhaven.com/a/modular_airduct_circular_01'
    parts = plan['parts']
    assert set(parts)=={'Double','Triple'}
    slope = plan['fall_cm']/plan['span_cm']
    direction = V(-1,0,-slope)/math.hypot(1,slope)
    math_lib = unreal.MathLibrary
    orientation = math_lib.make_rot_from_y(direction)
    axis = math_lib.get_right_vector(orientation)
    side = math_lib.get_forward_vector(orientation)
    up = math_lib.get_up_vector(orientation)
    assert (axis-direction).length() < .001
    start = V(5200,2360,1400)
    sections = []
    boundaries = [0.]
    try:
        for i,key in enumerate(plan['ordering']):
            record = parts[key]
            mesh = LIB.load_asset(record['path'])
            assert isinstance(mesh,unreal.StaticMesh)
            assert LIB.get_metadata_tag(mesh,'AI_Source')==plan['source']
            assert mesh.get_num_triangles(0)==record['triangles']>12
            bounds = mesh.get_bounding_box()
            size = bounds.max-bounds.min
            center = (bounds.min+bounds.max)*.5
            assert abs(size.y-record['length_cm']) < .01 and record['open_bore_cm'] == 35
            origin = start + axis*(boundaries[-1]+size.y*.5) - side*center.x - axis*center.y - up*center.z
            actor = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,origin,orientation)
            sections.append(actor)
            component = actor.get_component_by_class(unreal.StaticMeshComponent)
            assert component.set_static_mesh(mesh)
            component.set_collision_profile_name('BlockAll')
            for slot in range(component.get_num_materials()):
                assert LIB.get_metadata_tag(component.get_material(slot),'AI_Source')==plan['source']
            boundaries.append(boundaries[-1]+size.y)
        length = boundaries[-1]
        assert 379 < length < 380 and 14 <= plan['bearing_allowance_per_bank_cm'] <= 15
        for side_offset in (-10,0,10):
            for up_offset in (-10,0,10):
                ray = start+side*side_offset+up*up_offset
                hit = unreal.SystemLibrary.line_trace_single_by_profile(
                    world,ray-axis*10,ray+axis*(length+10),'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
                assert not hit, f'Blocked opening at {side_offset}, {up_offset}'
        checks = 0
        for distance in (5, boundaries[1]-.2,boundaries[1]+.2,
                         boundaries[2]-.2,boundaries[2]+.2,length-5):
            point = start + axis*distance
            for outward in (side,up,side*-1,up*-1):
                hit = unreal.SystemLibrary.line_trace_single_by_profile(
                    world,point+outward*35,point,'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
                assert hit and hit.to_tuple()[9] in sections, f'Open seam near {distance:.2f}'
                assert 17 <= (hit.to_tuple()[5]-point).length() <= 20
                checks += 1
        return dict(length_cm=round(length,2),clear_bore_cm=35,bore_rays=9,seam_wall_checks=checks)
    finally:
        for actor in sections:
            assert SCENE.destroy_actor(actor)


def verify_driveway_grade(world):
    route = json.loads((AI/'mansion_driveway_survey.json').read_text(encoding='utf-8'))
    sections = route['regions']
    assert route['lane_width_cm']==600 and route['pad_width_cm']==200 and route['front_door_cm']==[940,0]
    assert len(route['area_probes'])==4828
    plants = [actor for actor in SCENE.get_all_level_actors() if actor.get_actor_label().startswith(
        ('Service path shrub','Rock bank planting','Drainage shade tree','East slope pine'))]

    samples = {}
    for section in sections.values():
        assert section['ground_hits']==sum(row[2] is not None for row in section['samples'])
        samples.update({tuple(row[:2]):row for row in section['samples']})
    for row in route['area_probes']:
        samples.setdefault(tuple(row[:2]),row)
    for x,y,z,nz,label in samples.values():
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,850),V(x,y,-1350),'Pawn',True,plants,unreal.DrawDebugTrace.NONE,True)
        if label is None:
            assert not hit, (x,y)
        else:
            assert hit, (x,y,label)
            row = hit.to_tuple()
            assert abs(row[5].z-z)<=.11 and abs(row[7].z-nz)<.002 and row[9].get_actor_label()==label
    drive = sections['driveway']
    xmin,ymin,xmax,ymax = drive['bounds_cm']
    nearest = min(math.hypot(max(xmin-x,x-xmax,0),max(ymin-y,y-ymax,0))
                  for x,y,z,_,_ in route['area_probes'] if z is not None)
    assert abs(nearest-route['nearest_terrain_distance_cm'])<.011
    return dict(probes=len(samples),driveway_probes=len(drive['samples']),driveway_hits=drive['ground_hits'],
                nearest_ground_cm=route['nearest_terrain_distance_cm'])


def verify_outlet_foundation(world):
    model = PLACEMENT['outlet_foundation']
    names = [row['label'] for row in PLACEMENT['outlet_ground']]
    scene = SCENE.get_all_level_actors()
    plants = [actor for actor in scene if actor.get_actor_label().startswith(
        ('Service path shrub','Rock bank planting','Drainage shade tree','East slope pine'))]
    bed_only = [actor for actor in scene if actor.get_actor_label()!=names[0]]
    for x,y,z,clearance in model['bed_probes_cm']:
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,1),V(x,y,-850),'Pawn',True,bed_only,unreal.DrawDebugTrace.NONE,True)
        assert hit and hit.to_tuple()[9].get_actor_label()==names[0], (x,y)
        assert abs(hit.to_tuple()[5].z-z)<.03 and 1<=clearance<=9
    for x,y,z,name in model['terrain_probes_cm']:
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,1),V(x,y,-850),'Pawn',True,plants,unreal.DrawDebugTrace.NONE,True)
        assert hit and hit.to_tuple()[9].get_actor_label()==name, (x,y)
        assert abs(hit.to_tuple()[5].z-z)<.03
    assert model['west_overlap']>=20 and model['east_overlap']>=20 and len(model['lower_tie_points'])>=20
    return dict(ground_probes=len(model['terrain_probes_cm']),joint_probes=len(model['bed_probes_cm']))


def verify_drive_bed(world):
    receipt = json.loads((AI/'mansion_drive_bed_trials.json').read_text(encoding='utf-8'))
    foundation = PLACEMENT['drive_foundation']
    assert receipt['candidate_count']==4 and receipt['footprint_probes']==881
    assert receipt['attempts']>=2000 and receipt['accepted']>0
    assert len(foundation['ground_cm'])==881 and len(foundation['ties_cm'])>=30
    plants = [actor for actor in SCENE.get_all_level_actors() if actor.get_actor_label().startswith(
        ('Service path shrub','Rock bank planting','Drainage shade tree','East slope pine'))]
    for x,y,z,name in foundation['ground_cm']:
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,150),V(x,y,-950),'Pawn',True,plants,unreal.DrawDebugTrace.NONE,True)
        assert hit and hit.to_tuple()[9].get_actor_label()==name and abs(hit.to_tuple()[5].z-z)<.04, (x,y)
    return dict(arrangements=receipt['attempts'],fits=receipt['accepted'],saved_ground_points=len(foundation['ground_cm']))


def verify_ditch_preflight(world):
    plan = json.loads((AI/'mansion_ditch_install_preflight.json').read_text(encoding='utf-8'))
    plants = [actor for actor in SCENE.get_all_level_actors() if actor.get_actor_label().startswith(
        ('Service path shrub','Rock bank planting','Drainage shade tree','East slope pine'))]
    blocked = 0
    for sample in plan['samples']:
        x,y = sample['x'],sample['y']
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,150),V(x,y,-950),'Pawn',True,plants,unreal.DrawDebugTrace.NONE,True)
        assert hit and hit.to_tuple()[9].get_actor_label()==sample['actor']
        actual = hit.to_tuple()[5].z
        assert abs(actual-sample['actual_z'])<.03
        blocked += actual>sample['bed_z']+2
    assert blocked==plan['obstructed_probes']==184
    assert plan['min_clearance_cm']>200
    return dict(obstructed_probes=blocked,total=plan['total_probes'],max_cut_cm=plan['peak_cut']['cut_cm'])


def verify_landscape_preparation():
    folder = AI/'references/mansion-landscape'
    if STAGE=='landscape_before':
        manifest = json.loads((folder/'baseline.json').read_text(encoding='utf-8-sig'))
        backup = Path(manifest['Backup'])
        for row in manifest['Files']:
            assert hashlib.sha256((backup/row['Path']).read_bytes()).hexdigest()==row['SHA256'].lower()
        assert manifest['Cameras']==4
        return dict(saved_files=len(manifest['Files']),fixed_cameras=manifest['Cameras'])
    if STAGE=='landscape_references':
        photos = json.loads((folder/'sources.json').read_text(encoding='utf-8'))
        assert len(photos)>=5 and len({row['page'] for row in photos})>=5
        for row in photos:
            assert hashlib.sha256((folder/row['file']).read_bytes()).hexdigest()==row['sha256']
        assert (folder/'notes.md').stat().st_size>450
        return dict(credited_photo_files=len(photos))
    terrain = ROOT/'SourceArt/MansionLandscape'
    specification = json.loads((terrain/'estate_grade.json').read_text(encoding='utf-8'))
    raw = (terrain/'estate_grade.r16').read_bytes()
    assert specification['vertices']==1009
    assert len(raw)==2*specification['vertices']**2
    assert hashlib.sha256(raw).hexdigest()==specification['sha256']
    assert len(specification['pad_checks'])>=7
    for pad in specification['pad_checks']:
        assert pad['max_z_m']-pad['min_z_m']<=pad['allowed_spread_m'], pad
    assert specification['max_walk_grade']<.18
    return dict(prepared_vertices=specification['vertices']**2,pad_checks=len(specification['pad_checks']))


def audit_estate_landscape(world):
    landscapes = [actor for actor in SCENE.get_all_level_actors() if isinstance(actor,unreal.Landscape)]
    assert len(landscapes)==1
    landscape = landscapes[0]
    material = landscape.get_editor_property('landscape_material')
    assert material and material.get_name()=='M_EstateLandscape'
    meshes = [actor.get_actor_label() for actor in SCENE.get_all_level_actors()
              if isinstance(actor,unreal.StaticMeshActor)]
    old = {row['actor'] for row in PLACEMENT['ground_meshes_replaced']}
    assert len(old)==11 and not (old & set(meshes)),meshes
    textures = json.loads((AI/'landscape_material_sources.json').read_text(encoding='utf-8'))
    assert set(textures)=={'Lawn','Meadow','Soil','Gravel','Rock','Asphalt'}
    for row in textures.values():
        for key in ('Color','Normal','Roughness'):
            asset = LIB.load_asset(row[key])
            assert isinstance(asset,unreal.Texture2D)
            assert asset.get_editor_property('srgb')==(key=='Color')
            assert LIB.get_metadata_tag(asset,'AI_Source')==row['source']
            assert LIB.get_metadata_tag(asset,'AI_License')=='CC0-1.0'
    result = TOOLS/'estate_ground_latest.json'
    result.unlink(missing_ok=True)
    unreal.SystemLibrary.execute_console_command(world,'Faultline.EstateGroundCheck')
    assert result.is_file(),'Ground audit produced no fresh report'
    ground = json.loads(result.read_text(encoding='utf-8-sig'))
    output['estate_ground'] = ground
    assert ground['ground_probes']==504**2 and ground['component_join_probes']>=7000
    assert ground['eye_points']>40 and ground['eye_rays']>20000
    for key in ('ground_holes','height_errors','component_join_errors','below_horizon_void'):
        assert not ground[key], f'{key}: {len(ground[key])}, first {ground[key][:2]}'
    output.update(visible_meshes=meshes,source_flags=0)


def verify_landscape_house_pad(world):
    plan = json.loads((ROOT/'docs/floorplans/mansion_design.json').read_text(encoding='utf-8'))
    _,x,y,width,depth,_ = next(row for row in plan['site'] if row[0]=='Mansion')
    expected = -2.
    probes = []
    for col in range(int(x*100)+50,int((x+width)*100),50):
        for row in range(int(y*100)+50,int((y+depth)*100),50):
            hit = unreal.SystemLibrary.line_trace_single_by_profile(
                world,V(col,row,450),V(col,row,-900),'Pawn',False,[],unreal.DrawDebugTrace.NONE,True)
            assert hit and isinstance(hit.to_tuple()[9],unreal.Landscape), (col,row)
            probes.append(hit.to_tuple()[5].z)
    low,high = min(probes),max(probes)
    assert abs(low-expected)<.2 and abs(high-expected)<.2,(low,high)
    output['estate_house_pad'] = dict(width_m=width,depth_m=depth,probes=len(probes),
                                    min_z_cm=round(low,3),max_z_cm=round(high,3))


def verify_landscape_drive_pad(world):
    # Leave one mesh vertex from the future curb and the house threshold.
    lane = [(x,y) for x in range(750,1300,50) for y in range(-3650,0,50)]
    guard = [(x,y) for x in range(1325,1500,50) for y in range(-3125,-2749,50)]
    heights=[]
    for x,y in lane+guard:
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,450),V(x,y,-900),'Pawn',False,[],unreal.DrawDebugTrace.NONE,True)
        assert hit and isinstance(hit.to_tuple()[9],unreal.Landscape), (x,y)
        heights.append(hit.to_tuple()[5].z)
    low,high=min(heights),max(heights)
    assert abs(low+2.)<.2 and abs(high+2.)<.2, (low,high)
    output['estate_drive_pad'] = dict(lane_probes=len(lane),guard_probes=len(guard),
                                     min_z_cm=round(low,3),max_z_cm=round(high,3))


def service_plants():
    names = {item['label'] for item in PLACEMENT.get('service_plants',[])}
    return {a.get_actor_label():a for a in SCENE.get_all_level_actors() if a.get_actor_label() in names}


def verify_service_plants(world):
    actors = service_plants()
    assert len(actors)==10
    route = PLACEMENT['service_route']['corridor_cm']
    spec = PLACEMENT['service_plant_material']
    material = LIB.load_asset(spec['path'])
    alpha = LIB.load_asset(spec['alpha'])
    assert material.get_editor_property('blend_mode')==unreal.BlendMode.BLEND_MASKED
    assert material.get_editor_property('two_sided') and not alpha.get_editor_property('srgb')
    assert LIB.get_metadata_tag(alpha,'AI_Source')==spec['source']
    edit = unreal.MaterialEditingLibrary
    assert edit.get_material_default_texture_parameter_value(material,'LeafSilhouette')==alpha
    for parameter in ('LeafColor','LeafNormal','LeafPBR'):
        texture = edit.get_material_default_texture_parameter_value(material,parameter)
        assert texture and LIB.get_metadata_tag(texture,'AI_Source')==spec['source']
    result = []
    for item in PLACEMENT['service_plants']:
        actor = actors[item['label']]
        location = actor.get_actor_location()
        yaw = math.radians(actor.get_actor_rotation().yaw)
        x,y,z = item['root_contact_cm']
        dx,dy,dz = item['local_root_cm']
        assert math.hypot(location.x+dx*math.cos(yaw)-dy*math.sin(yaw)-x,
                          location.y+dx*math.sin(yaw)+dy*math.cos(yaw)-y)<1
        assert abs(location.z+dz-z+.5)<.1
        clearance = min(math.hypot(x-rx,y-ry) for rx,ry,_,_ in route)-item['canopy_radius_cm']-50
        assert clearance>=25
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(x,y,z+20),V(x,y,z-20),'Pawn',True,list(actors.values()),unreal.DrawDebugTrace.NONE,True)
        assert hit, item['label']
        data = hit.to_tuple()
        assert data[9].get_actor_label()==item['support'] and abs(data[5].z-z)<.1
        result.append(dict(plant=item['label'],root_cm=[x,y,z],path_clearance_cm=round(clearance,2)))
    return result


def tick(delta):
    try:
        world = EDITOR.get_game_world()
        if not world:
            return
        uptime = unreal.GameplayStatics.get_time_seconds(world)
        if uptime < 1.0:
            return
        player = unreal.GameplayStatics.get_player_character(world,0)
        if 'service' in state:
            walk_result = state['service'].tick(uptime)
            if walk_result:
                output['service_walk'] = walk_result
                finish()
            return
        if 'drop_at' in state:
            if player and player != state['dropped_character']:
                assert (player.get_actor_location()-V(*PLACEMENT['start_cm'])).length() < 12, 'Respawn position moved'
                output['kill_z_respawn'] = True
                if STAGE in SERVICE_STAGES:
                    check = runpy.run_path(str(ROOT/'Content/_AutoTest/verify_mansion_service_walk.py'))
                    state['service'] = check['ServiceWalk'](player,PLACEMENT['service_route'],uptime)
                else:
                    finish()
            elif uptime - state['drop_at'] > 3.0:
                raise RuntimeError('The character did not return after crossing Kill Z')
            return
        assert player and player.get_class().get_name() == 'EchoTraversalCharacter'
        pos = player.get_actor_location()
        move = player.get_component_by_class(unreal.CharacterMovementComponent)
        capsule = player.get_component_by_class(unreal.CapsuleComponent)
        direction = V(*PLACEMENT['forward'])
        if 'start' not in state:
            assert (pos - V(*PLACEMENT['start_cm'])).length() < 8, f'Spawn {pos}'
            assert move.is_moving_on_ground()
            assert abs(float(move.get_editor_property('gravity_scale')) - 1.0) < .01
            assert capsule.get_scaled_capsule_radius() == 42 and capsule.get_scaled_capsule_half_height() == 90
            state.update(start=pos,walked=False,crouched=False,walk_at=uptime,inputs=0)
        if uptime - state['walk_at'] < .63:
            state['inputs'] += 1
            player.add_movement_input(direction,.65,True)
            return
        if not state['walked']:
            progress = (pos.x-state['start'].x)*direction.x + (pos.y-state['start'].y)*direction.y
            assert 95 <= progress <= 240, f'Unexpected walk distance {progress:.2f} cm after {state["inputs"]} frames at {pos}'
            assert move.is_moving_on_ground()
            state['walked'] = True
            output['walk_cm'] = round(progress,2)
            player.set_crouching(True)
            state['crouch_at'] = uptime
        if uptime - state['crouch_at'] < .47:
            state['crouched'] |= capsule.get_scaled_capsule_half_height() < 65
            return
        assert state['crouched']
        if 'stand_at' not in state:
            player.set_crouching(False)
            state['stand_at'] = uptime
        if uptime - state['stand_at'] < .28:
            return
        if 'ground' not in state:
            assert capsule.get_scaled_capsule_half_height() == 90
            state.update(ground=pos.z,apex=pos.z,jump_at=uptime)
            player.try_jump()
        state['apex'] = max(state['apex'],pos.z)
        if uptime - state['jump_at'] < 1.22:
            return
        jump = state['apex'] - state['ground']
        assert 36 <= jump <= 53, f'Jump height {jump}'
        assert move.is_moving_on_ground()
        output.update(jump_cm=round(jump,2),crouch=True,landed=True)
        state.update(dropped_character=player,drop_at=uptime)
        player.set_actor_location(V(pos.x,pos.y,PLACEMENT['kill_z']-80),False,True)
    except Exception as error:
        finish(repr(error))


output = dict(stage=STAGE,run=TEST)
state = {}
try:
    audit()
    LEVELS.editor_request_begin_play()
    callback = unreal.register_slate_post_tick_callback(tick)
except Exception as error:
    finish(repr(error))
