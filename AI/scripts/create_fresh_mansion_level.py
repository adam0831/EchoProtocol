"""Create a new original estate world and fit a measured native terrain approach."""
import json
import math
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT / 'AI'
MAP = '/Game/Maps/L_EchoProtocol_Mansion'
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
STATIC = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
LIB = unreal.EditorAssetLibrary
V = unreal.Vector
DEFS = json.loads((AI/'asset_manifest.json').read_text(encoding='utf-8'))['assets']
ASSETS = {item['path']: item for item in DEFS}


def xyz(value):
    return [round(value.x, 2), round(value.y, 2), round(value.z, 2)]


def add_actor(actor_class, position, label, rotation=None):
    actor = SCENE.spawn_actor_from_class(actor_class,position,rotation or unreal.Rotator())
    assert actor, label
    actor.set_actor_label(label)
    return actor


def model(path):
    record = ASSETS[path]
    assert record['license'] == 'CC0-1.0' and record['source'].startswith('https://polyhaven.com/a/')
    asset = LIB.load_asset(path)
    assert isinstance(asset, unreal.StaticMesh) and asset.get_num_triangles(0) > 12
    return asset, record


def add_mesh(path, position, label, rotation=None):
    mesh, record = model(path)
    if STATIC.get_simple_collision_count(mesh) == 0:
        setup = mesh.get_editor_property('body_setup')
        if setup.get_editor_property('collision_trace_flag') != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
            setup.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            assert LIB.save_loaded_asset(mesh)
    actor = add_actor(unreal.StaticMeshActor,position,label,rotation)
    actor.set_folder_path('Mansion/Drainage approach')
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    assert component.set_static_mesh(mesh)
    component.set_collision_profile_name('BlockAll')
    assert xyz(actor.get_actor_scale3d()) == [1,1,1]
    return actor, record


def cast(world, x, y):
    hit = unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(x,y,800),V(x,y,-1400),'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
    return hit.to_tuple()[5].z if hit else None


def find_approach(world, requested):
    offsets = list(range(-850,851,85))
    probes = sorted((dx*dx+dy*dy,dx,dy) for dx in offsets for dy in offsets)
    cached = {}

    def height(x,y):
        key = (x,y)
        if key not in cached:
            cached[key] = cast(world,x,y)
        return cached[key]

    for _,dx,dy in probes:
        x,y = requested.x+dx, requested.y+dy
        start = height(x,y)
        if start is None:
            continue
        for ux,uy,yaw in ((-1,0,180),(0,1,90),(0,-1,-90),(1,0,0)):
            line = []
            for distance in (-55,0,40,80,120,160,200,240,280):
                heights = [height(x+distance*ux-width*uy,y+distance*uy+width*ux) for width in (-52,0,52)]
                if None in heights or max(heights)-min(heights) > 5:
                    break
                line.append(heights[1])
            if len(line)==9 and max(line)-min(line) <= 5.5:
                return V(x,y,start),V(ux,uy,0),yaw,line
    raise RuntimeError('No native-scale walkable area clears the 42 cm capsule')


def add_plants(world, start, course):
    plants = (('tree_small_02_1k','Drainage shade tree 1',-260,410),
              ('tree_small_02_1k','Drainage shade tree 2',420,-460),
              ('shrub_04_1k','Rock bank planting 1',140,190),
              ('shrub_04_1k','Rock bank planting 2',330,-250),
              ('shrub_04_1k','Rock bank planting 3',490,175),
              ('shrub_04_1k','Rock bank planting 4',-150,-230))
    output = []
    for key,label,along,across in plants:
        path = next(item['path'] for item in DEFS if item['id']==key and item['size_cm'] and '/StaticMeshes/' in item['path'])
        mesh,_ = model(path)
        bounds = mesh.get_bounding_box()
        x = start.x + course.x*along - course.y*across
        y = start.y + course.y*along + course.x*across
        datum = cast(world,x,y)
        surround = [cast(world,x+dx,y+dy) for dx,dy in ((0,8),(0,-8),(8,0),(-8,0))]
        if datum is None or None in surround or max(abs(h-datum) for h in surround)>7:
            continue
        actor, record = add_mesh(path,V(x-(bounds.min.x+bounds.max.x)/2,
                                        y-(bounds.min.y+bounds.max.y)/2,
                                        datum-bounds.min.z),label)
        output.append(dict(label=label,path=path,source=record['source'],position_cm=xyz(actor.get_actor_location())))
    return output


def run():
    assert (AI/'mansion_phase3_backup.json').is_file()
    study = json.loads((AI/'references/mansion-drainage/sources.json').read_text(encoding='utf-8'))
    assert sum('file' in record for record in study) >= 5
    assert not (ROOT/'Content/Maps/L_EchoProtocol_Mansion.umap').is_file(), 'Refusing to replace an existing mansion level'
    assert LEVELS.new_level(MAP,is_partitioned_world=False)
    world = EDITOR.get_editor_world()
    assert world.get_name() == MAP.rsplit('/',1)[-1]
    assert not any(isinstance(a,unreal.StaticMeshActor) for a in SCENE.get_all_level_actors())
    ws = world.get_world_settings()
    mode = unreal.load_class(None,'/Script/Faultline.EchoTraversalMode')
    assert mode
    ws.set_editor_property('default_game_mode',mode)
    ws.set_editor_property('kill_z',-1000.0)

    terrain = json.loads((AI/'mansion_terrain_measurements.json').read_text(encoding='utf-8'))
    chosen = next(item for item in terrain if item['key']=='coast_rocks_02')
    patch = max(chosen['meshes'],key=lambda item:item['triangles'])
    lo,high = patch['min_cm'],patch['max_cm']
    assert high[0]-lo[0] > 2500 and high[1]-lo[1] > 2500
    location = V(5450-(lo[0]+high[0])/2,1560-(lo[1]+high[1])/2,-55-high[2])
    actor,record = add_mesh(patch['path'],location,'East drainage rock bank')

    requested = V(5300,1560,0)
    start,course,yaw,heights = find_approach(world,requested)
    spawn = start + V(0,0,92)
    start_actor = add_actor(unreal.PlayerStart,spawn,'Mansion player start',unreal.Rotator(yaw=yaw))
    start_actor.set_editor_property('player_start_tag','Lobby')
    mark = add_actor(unreal.TargetPoint,requested+V(0,0,-90),'E3 planned culvert inlet')
    mark.tags = ['MansionHook_E3','UnbuiltEntrance']

    sun = add_actor(unreal.DirectionalLight,V(0,0,1500),'Estate daylight',unreal.Rotator(pitch=-47,yaw=28))
    sun_component = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sun_component.set_editor_property('atmosphere_sun_light',True)
    sun_component.set_editor_property('intensity',5.0)
    add_actor(unreal.SkyAtmosphere,V(),'Estate sky atmosphere')
    sky = add_actor(unreal.SkyLight,V(0,0,400),'Estate sky fill')
    fill = sky.get_component_by_class(unreal.SkyLightComponent)
    fill.set_editor_property('real_time_capture',True)
    fill.set_editor_property('intensity',1.0)
    planted = add_plants(world,start,course)
    receipt = dict(map=MAP, created_from='Empty Unreal world', ground=dict(
        label=actor.get_actor_label(), path=patch['path'], source=record['source'],size_cm=record['size_cm'],
        location_cm=xyz(location),scale=[1,1,1]), planted=planted, start_cm=xyz(spawn), forward=xyz(course),
        start_yaw=yaw, floor_probe_cm=[round(h,2) for h in heights], kill_z=-1000,
        scope='Playable east drainage approach. Mansion rooms, culvert, and estate perimeter are pending.')
    assert LEVELS.save_current_level()
    (AI/'mansion_fresh_level.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[MansionWorld] Saved the new map with source geometry, {len(planted)} plant groups and player start {xyz(spawn)}.')


try:
    run()
finally:
    unreal.SystemLibrary.quit_editor()
