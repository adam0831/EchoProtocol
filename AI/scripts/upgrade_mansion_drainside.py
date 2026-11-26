"""Add a verified lighting source or two native terrain scans to the east bank."""
import hashlib
import json
import math
import re
import runpy
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT / 'AI'
SOURCE = ROOT / 'SourceArt/PolyHaven/MansionDrainside'
MAP = 'L_EchoProtocol_Mansion'
V = unreal.Vector
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
SCENE = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LIB = unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()


def md5(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'md5').hexdigest()


def verified(row, source=SOURCE):
    for file in row['files']:
        path = source / file['file']
        assert path.stat().st_size == file['size'] and md5(path) == file['md5'], file


def import_assets(item, source=SOURCE, target='/Game/Assets/PolyHaven/MansionDrainside'):
    verified(item, source)
    directory = target + '/' + item['key']
    assets = LIB.list_assets(directory, recursive=True) if LIB.does_directory_exist(directory) else []
    if not assets:
        task = unreal.AssetImportTask()
        task.filename = str(source / item['filename'])
        task.destination_path = directory
        if item['kind'] == 'hdr':
            task.destination_name = 'T_MansionOvercastSky_HDR'
            task.factory = unreal.TextureFactory()
        task.automated = True
        task.save = True
        TOOLS.import_asset_tasks([task])
        assets = LIB.list_assets(directory, recursive=True)
    loaded = []
    for path in assets:
        asset = LIB.load_asset(path)
        if isinstance(asset, (unreal.Texture, unreal.MaterialInterface, unreal.StaticMesh)):
            LIB.set_metadata_tag(asset, 'AI_Source', item['url'])
            LIB.set_metadata_tag(asset, 'AI_License', item['license'])
            kind = 'sky illumination' if item['kind'] == 'hdr' else (
                'rooted landscape planting' if item['key'].startswith('pine_') or item['key']=='wild_rooibos_bush' else 'terrain scan'
            )
            LIB.set_metadata_tag(asset, 'AI_Tags', 'mansion east bank, ' + kind)
            assert LIB.save_loaded_asset(asset)
            loaded.append(asset)
    assert loaded, directory
    return loaded


def actor_with_label(label):
    matches = [actor for actor in SCENE.get_all_level_actors() if actor.get_actor_label() == label]
    assert len(matches) <= 1, label
    return matches[0] if matches else None


def configure_sky(receipt, sources):
    item = sources['overcast_soil_puresky']
    cubes = [asset for asset in import_assets(item) if isinstance(asset, unreal.TextureCube)]
    assert len(cubes) == 1, 'The original 2K HDR must import as one TextureCube'
    cube, = cubes
    fill = actor_with_label('Estate sky fill').get_component_by_class(unreal.SkyLightComponent)
    fill.set_mobility(unreal.ComponentMobility.MOVABLE)
    fill.set_editor_property('real_time_capture', False)
    fill.set_editor_property('source_type', unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
    fill.set_editor_property('cubemap', cube)
    fill.set_editor_property('intensity', 0.95)

    sun = actor_with_label('Estate daylight').get_component_by_class(unreal.DirectionalLightComponent)
    sun.set_editor_property('intensity', 2.2)
    sun.set_editor_property('light_source_angle', 12.0)

    fog_label = 'Estate distance haze'
    fog = actor_with_label(fog_label)
    if fog is None:
        fog = SCENE.spawn_actor_from_class(unreal.ExponentialHeightFog,V(0,0,-220))
        fog.set_actor_label(fog_label)
    fog_component = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fog_component.set_editor_property('fog_density', 0.034)
    fog_component.set_editor_property('fog_height_falloff', 0.16)
    fog_component.set_editor_property('fog_inscattering_luminance', unreal.LinearColor(.28,.33,.37,1))
    fog_component.set_editor_property('start_distance', 1100.0)
    receipt['sky'] = dict(path=cube.get_path_name(),source=item['url'],license=item['license'],
                          skylight_intensity=.95,sun_intensity=2.2,sun_angle_degrees=12,fog_distance_cm=1100)


def place_model(item, mesh, label, origin, yaw):
    assert mesh.get_num_triangles(0) > 12
    mesh.get_editor_property('body_setup').set_editor_property(
        'collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    assert LIB.save_loaded_asset(mesh)
    rotation = unreal.Rotator(yaw=yaw)
    actor = actor_with_label(label)
    if actor is None:
        actor = SCENE.spawn_actor_from_class(unreal.StaticMeshActor,V(*origin),rotation)
        actor.set_actor_label(label)
    else:
        actor.set_actor_location(V(*origin), False, False)
        actor.set_actor_rotation(rotation, False)
    actor.set_folder_path('Mansion/Drainage approach')
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    if component.get_editor_property('static_mesh') != mesh:
        assert component.set_static_mesh(mesh)
    component.set_collision_profile_name('BlockAll')
    bounds = mesh.get_bounding_box()
    extent = bounds.max - bounds.min
    return dict(label=label, path=mesh.get_path_name(), source=item['url'], position_cm=origin,
                yaw=yaw, scale=[1,1,1], size_cm=[round(i,2) for i in (extent.x,extent.y,extent.z)])


def place_scan(item, label, origin, yaw):
    meshes = [asset for asset in import_assets(item) if isinstance(asset, unreal.StaticMesh)]
    assert len(meshes) == 1, label
    return place_model(item,meshes[0],label,origin,yaw)


def fit_land(receipt, sources, world):
    shore = sources['coast_line_01']
    receipt['surroundings'] = [
        place_scan(shore, 'East bank lower hillside', [9400,1750,-265], 0),
        place_scan(shore, 'East hillside north shoulder', [9580,5450,-300], 180),
        place_scan(shore, 'East hillside south shoulder', [9220,-2050,-290], 180),
        place_scan(sources['coastal_cliff_01'], 'East bank distant ridge', [10600,1750,-735], 86),
    ]
    joined = []
    for y in (750,1250,1750,2250,2750):
        for x in range(6750,11501,250):
            result = unreal.SystemLibrary.line_trace_single_by_profile(
                world,V(x,y,1000),V(x,y,-1200),'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
            if result:
                joined.append([x,y,round(result.to_tuple()[5].z,2),result.to_tuple()[9].get_actor_label()])
            else:
                joined.append([x,y,None,None])
    # Keep the dense measurements in the receipt. Uncovered checks are visible in the build log.
    receipt['terrain_probe_survey'] = joined
    receipt['terrain_probe_xy_cm'] = [[x,y] for x,y,z,_ in joined if 7500 <= x <= 11000 and z is not None]
    assert len(receipt['terrain_probe_xy_cm']) >= 65, 'The lower hillside does not span the seam survey'
    # Sample below the ridge silhouette outside the earlier view of its cut ends.
    saved = []
    for y in (-2200,-1750,-1000,0,1000,2000,3000,4000,5000,5800):
        result = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(10400,y,1200),V(10400,y,-1200),'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
        assert result, f'Terrain below the ridge is open at Y {y}'
        saved.append([10400,y,round(result.to_tuple()[5].z,2)])
    receipt['ridge_foot_probes_cm'] = saved


def fit_pines(receipt, sources, world):
    positions = {
        'pine_sapling_medium': [(9650,-500,122), (10830,2850,18), (9120,3900,252)],
        'pine_sapling_small': [(7540,1190,38), (7830,2100,155), (8120,850,278),
                              (8300,2600,304), (8570,410,71), (8880,2310,185)],
    }
    active_trees = [actor for actor in SCENE.get_all_level_actors() if actor.get_actor_label().startswith('East slope pine')]
    terrain_labels = {receipt['ground']['label'], *(item['label'] for item in receipt['surroundings'])}
    plants = []
    for key, seeds in positions.items():
        item = sources[key]
        gltf = json.loads((SOURCE/item['filename']).read_text(encoding='utf-8'))
        nodes = {node['name']: node for node in gltf['nodes']}
        native = [asset for asset in import_assets(item) if isinstance(asset, unreal.StaticMesh)]
        native.sort(key=lambda mesh: mesh.get_bounding_box().max.z - mesh.get_bounding_box().min.z)
        assert len(native) == 3
        for i,(x,y,yaw) in enumerate(seeds,1):
            mesh = native[(i-1)%len(native)]
            bounds = mesh.get_bounding_box()
            node = nodes[mesh.get_name()]
            primitives = gltf['meshes'][node['mesh']]['primitives']
            trunk = next(p for p in primitives if gltf['materials'][p['material']]['name'].endswith('_bark'))
            trunk_z = gltf['accessors'][trunk['attributes']['POSITION']]['min'][1]*100
            source_x = node.get('translation',[0,0,0])[0]*100
            # For meshes where Interchange kept the node offset, recover the source trunk origin.
            local_x = 0 if bounds.min.x < 0 < bounds.max.x else source_x
            assert bounds.min.x < local_x < bounds.max.x and bounds.min.y < 0 < bounds.max.y and abs(trunk_z) < 5, (mesh.get_name(),bounds.min,bounds.max,source_x)
            x,y,data = find_plant_ground(world,x,y,terrain_labels,active_trees)
            base_z = data[5].z
            size = 'young' if key.endswith('small') else 'mature'
            angle = math.radians(yaw)
            offset = [local_x*math.cos(angle),local_x*math.sin(angle)]
            origin = [x-offset[0],y-offset[1],base_z-trunk_z-0.5]
            plant = place_model(item,mesh,f'East slope pine {size} {i}',origin,yaw)
            plant.update(root_contact_cm=[x,y,base_z],support=data[9].get_actor_label(),
                         local_root_x_cm=local_x,local_trunk_base_z_cm=trunk_z)
            plants.append(plant)
    receipt['east_pines'] = plants


def find_plant_ground(world,x,y,terrain_labels,trees):
    offsets = sorted((dx*dx+dy*dy,dx,dy) for dx in range(-120,121,40) for dy in range(-120,121,40))
    for _,dx,dy in offsets:
        px,py = x+dx,y+dy
        hit = unreal.SystemLibrary.line_trace_single_by_profile(
            world,V(px,py,1000),V(px,py,-1200),'Pawn',True,trees,unreal.DrawDebugTrace.NONE,True)
        if hit:
            data = hit.to_tuple()
            if data[9].get_actor_label() in terrain_labels and data[7].z >= 0.70:
                return px,py,data
    raise ValueError(f'No ground suitable for the pine within 120 cm of {x},{y}')


def shrub_material(item):
    directory = '/Game/Assets/PolyHaven/MansionDrainside/wild_rooibos_bush'
    settings = unreal.TextureCompressionSettings
    imported = []
    for suffix,channel,compression in (
        ('D','diff',settings.TC_DEFAULT),('N','nor_gl',settings.TC_NORMALMAP),
        ('ARM','arm',settings.TC_MASKS),('Alpha','alpha',settings.TC_MASKS),
    ):
        name = 'T_ServiceShrub_'+suffix
        package = f'{directory}/{name}'
        if not LIB.does_asset_exist(package):
            row = next(row for row in item['files'] if f'_{channel}_2k.' in row['file'])
            task = unreal.AssetImportTask()
            task.filename = str(SOURCE/row['file'])
            task.destination_path = directory
            task.destination_name = name
            task.automated = True
            TOOLS.import_asset_tasks([task])
        asset = LIB.load_asset(package)
        assert isinstance(asset,unreal.Texture2D), package
        asset.set_editor_property('compression_settings',compression)
        asset.set_editor_property('srgb',suffix=='D')
        if suffix=='N':
            asset.set_editor_property('flip_green_channel',True)
        LIB.set_metadata_tag(asset,'AI_Source',item['url'])
        LIB.set_metadata_tag(asset,'AI_License',item['license'])
        assert LIB.save_loaded_asset(asset)
        imported.append(asset)
    colour,normal,arm,texture = imported

    material_name = 'M_ServiceShrub'
    path = f'{directory}/{material_name}'
    material = LIB.load_asset(path) if LIB.does_asset_exist(path) else TOOLS.create_asset(
        material_name,directory,unreal.Material,unreal.MaterialFactoryNew())
    assert isinstance(material,unreal.Material)
    material.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED)
    material.set_editor_property('two_sided',True)
    material.set_editor_property('opacity_mask_clip_value',.4)
    edit = unreal.MaterialEditingLibrary
    edit.delete_all_material_expressions(material)
    mp = unreal.MaterialProperty
    modes = unreal.MaterialSamplerType
    for name,source,sampler,connections in (
        ('LeafColor',colour,modes.SAMPLERTYPE_COLOR,(('',mp.MP_BASE_COLOR),)),
        ('LeafNormal',normal,modes.SAMPLERTYPE_NORMAL,(('',mp.MP_NORMAL),)),
        ('LeafPBR',arm,modes.SAMPLERTYPE_MASKS,(('G',mp.MP_ROUGHNESS),('R',mp.MP_AMBIENT_OCCLUSION))),
        ('LeafSilhouette',texture,modes.SAMPLERTYPE_MASKS,(('R',mp.MP_OPACITY_MASK),)),
    ):
        node = edit.create_material_expression(material,unreal.MaterialExpressionTextureSampleParameter2D,-450,-160+len(name)*28)
        node.set_editor_property('parameter_name',name)
        node.set_editor_property('texture',source)
        node.set_editor_property('sampler_type',sampler)
        for output,property_ in connections:
            assert edit.connect_material_property(node,output,property_),property_
    LIB.set_metadata_tag(material,'AI_Source',item['url'])
    LIB.set_metadata_tag(material,'AI_License',item['license'])
    LIB.set_metadata_tag(material,'AI_Desc','原廠灌木葉片顏色、法線、粗糙度與透明遮罩')
    edit.recompile_material(material)
    assert LIB.save_loaded_asset(material)
    return material,texture


def shrub_origin(mesh,node,gltf):
    accessors = [gltf['accessors'][part['attributes']['POSITION']] for part in gltf['meshes'][node['mesh']]['primitives']]
    lower = [min(part['min'][i] for part in accessors)*100 for i in (0,2,1)]
    upper = [max(part['max'][i] for part in accessors)*100 for i in (0,2,1)]
    middle = V(*[(a+b)/2 for a,b in zip(lower,upper)])
    bounds = mesh.get_bounding_box()
    offset = (bounds.min+bounds.max)*.5-middle
    proposed = V(*(node['translation'][i]*100 for i in (0,2,1))) if 'translation' in node else V()
    shift = proposed if (offset-proposed).length() < offset.length() else V()
    assert (offset-shift).length() < 4, (mesh.get_name(),offset,shift)
    radius = math.hypot(max(abs(lower[0]),abs(upper[0])),max(abs(lower[1]),abs(upper[1])))
    return [shift.x,shift.y,shift.z+lower[2]],radius


def fit_service_shrubs(receipt,sources,world):
    item = sources['wild_rooibos_bush']
    imported = import_assets(item)
    material,alpha = shrub_material(item)
    gltf = json.loads((SOURCE/item['filename']).read_text(encoding='utf-8'))
    nodes = {node['name']:node for node in gltf['nodes']}
    variants = {m.get_name().rsplit('_',1)[-1]:m for m in imported if isinstance(m,unreal.StaticMesh)}
    assert set(variants)=={'a','b','c','d','e'}, variants
    route = receipt['service_route']['corridor_cm']
    terrain_labels = {receipt['ground']['label'],*(row['label'] for row in receipt['service_ground'])}
    ignored = [a for a in SCENE.get_all_level_actors() if a.get_actor_label().startswith('Service path shrub ')]
    planting = []
    samples = ((5520,1245,'b',128),(5450,1050,'c',260),(5300,1250,'a',63),
               (5290,850,'d',182),(5100,1050,'b',333),(4980,685,'c',29),
               (4760,1050,'a',216),(4600,750,'d',115),(4330,1175,'b',310),(4080,940,'c',18))
    options = sorted((dx*dx+dy*dy,dx,dy) for dx in range(-120,121,30) for dy in range(-120,121,30))
    for i,(x,y,key,yaw) in enumerate(samples,1):
        mesh = variants[key]
        root,radius = shrub_origin(mesh,nodes[mesh.get_name()],gltf)
        for _,dx,dy in options:
            px,py = x+dx,y+dy
            clearance = min(math.hypot(px-rx,py-ry) for rx,ry,_,_ in route)-radius-50
            if clearance < 25:
                continue
            if any(math.hypot(px-p['root_contact_cm'][0],py-p['root_contact_cm'][1]) < radius+p['canopy_radius_cm']+22 for p in planting):
                continue
            hit = unreal.SystemLibrary.line_trace_single_by_profile(
                world,V(px,py,800),V(px,py,-650),'Pawn',True,ignored,unreal.DrawDebugTrace.NONE,True)
            if not hit:
                continue
            impact = hit.to_tuple()
            if impact[9].get_actor_label() in terrain_labels and impact[7].z>.72:
                break
        else:
            raise RuntimeError(f'No supported fit beside the walking strip for shrub {i}')
        ground = impact[5].z
        dx,dy,dz = root
        radians = math.radians(yaw)
        cosine,sine = math.cos(radians),math.sin(radians)
        origin = [px-(dx*cosine-dy*sine),py-(dx*sine+dy*cosine),ground-dz-.5]
        for slot in range(len(mesh.get_editor_property('static_materials'))):
            mesh.set_material(slot,material)
        label = f'Service path shrub {i:02}'
        placed = place_model(item,mesh,label,origin,yaw)
        actor = actor_with_label(label)
        actor.set_folder_path('Mansion/East service path')
        ignored.append(actor)
        placed.update(root_contact_cm=[px,py,ground],local_root_cm=root,canopy_radius_cm=radius,
                      path_clearance_cm=round(clearance,2),support=impact[9].get_actor_label())
        planting.append(placed)
    receipt['service_plants'] = planting
    receipt['service_plant_material'] = dict(path=material.get_path_name(),alpha=alpha.get_path_name(),source=item['url'])


def main():
    world = EDITOR.get_editor_world()
    assert world.get_name() == MAP, world.get_name()
    assert (AI/'backups/mansion-drainage-20261115/hashes.json').is_file()
    path = AI/'mansion_fresh_level.json'
    receipt = json.loads(path.read_text(encoding='utf-8'))
    sources = {item['key']:item for item in json.loads((SOURCE/'sources.json').read_text(encoding='utf-8'))}
    phase = re.search(r'-MansionDrainagePass=(sky|hills|pines|service_plants)', unreal.SystemLibrary.get_command_line())[1]
    if phase == 'sky':
        configure_sky(receipt, sources)
    elif phase == 'hills':
        fit_land(receipt, sources, world)
    elif phase == 'pines':
        fit_pines(receipt, sources, world)
    else:
        fit_service_shrubs(receipt,sources,world)
    assert LEVELS.save_current_level()
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    path.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[MansionDrainside] Saved {phase} on the original mansion map')


if __name__ == '__main__':
    try:
        main()
    finally:
        unreal.SystemLibrary.quit_editor()
