"""Import the Option C entrance architecture at its plan coordinates."""

import json
from pathlib import Path
import re
import runpy
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
TARGET = '/Game/EchoProtocol/Mansion/FrontHall'
SOURCE = ROOT/'SourceArt/MansionFrontHall'
STAGE = re.search(r'-FrontHallStage=(floor|south|door|window|east|west|north|ceiling)',unreal.SystemLibrary.get_command_line())[1]
LIB = unreal.EditorAssetLibrary
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
FINISHES = {
    'Marble': '/Game/Assets/PolyHaven/MansionFinishes/GroundFloorMarble/MI_MansionGroundFloorMarble',
    'Concrete': '/Game/Assets/PolyHaven/Commercial/concrete_wall_008/MI_concrete_wall_008',
    'Plaster': '/Game/Assets/PolyHaven/MansionFinishes/Pilot/white_plaster_02/MI_PilotPlaster',
}


def import_structure(name):
    task = unreal.AssetImportTask()
    task.filename = str(SOURCE/f'{name}.fbx')
    task.destination_path = TARGET
    task.destination_name = name
    task.replace_existing = True
    task.automated = True
    task.save = False

    opts = unreal.FbxImportUI()
    opts.set_editor_property('automated_import_should_detect_type',False)
    opts.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
    opts.set_editor_property('import_mesh',True)
    opts.set_editor_property('import_materials',False)
    opts.set_editor_property('import_textures',False)
    opts.static_mesh_import_data.set_editor_property('combine_meshes',True)
    opts.static_mesh_import_data.set_editor_property('generate_lightmap_u_vs',False)
    opts.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
    task.options = opts
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh = LIB.load_asset(f'{TARGET}/{name}')
    assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0) > 12, name
    mesh.get_editor_property('body_setup').set_editor_property(
        'collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    slots = mesh.get_editor_property('static_materials')
    assert slots, name
    for i,entry in enumerate(slots):
        slot = str(entry.get_editor_property('material_slot_name'))
        material = LIB.load_asset(FINISHES[slot])
        assert material, slot
        mesh.set_material(i,material)
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/MansionFrontHall')
    LIB.set_metadata_tag(mesh,'AI_License','Project original')
    LIB.set_metadata_tag(mesh,'AI_Tags','Mansion, front hall, fitted architecture')
    LIB.set_metadata_tag(mesh,'AI_Desc','Native-scale Option C entrance architecture with Poly Haven scans')
    assert LIB.save_loaded_asset(mesh)
    return mesh


def place_model(mesh,label,position,yaw,tag):
    actor = ACTORS.spawn_actor_from_class(
        unreal.StaticMeshActor,unreal.Vector(*position),unreal.Rotator(yaw=yaw))
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.set_actor_label(label)
    actor.set_folder_path('Mansion/Front hall')
    actor.tags = [tag]
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    return actor


def fit_door(tag):
    folder = '/Game/Assets/PolyHaven/MansionBasement/Doors'
    # The finished frame faces the forecourt. Its mirrored hinge positions keep both leaves swinging indoors.
    for part,x,yaw in (('Frame',940,180),('Left',1015,90),('Right',865,270)):
        mesh = LIB.load_asset(f'{folder}/SM_Mansion_WideDoor{part}')
        assert mesh and LIB.get_metadata_tag(mesh,'AI_License') == 'CC0-1.0',part
        actor = place_model(mesh,f'E1 front door {part}',(x,-17,0),yaw,tag)
        if part != 'Frame':
            actor.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)


def fit_window(tag, opening):
    manifest = json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8'))['assets']
    record = next(row for row in manifest
                  if row['id'] == 'modular_urban_apartments_facade/window_centered_large_01')
    assert record['license'] == 'CC0-1.0', record
    mesh = LIB.load_asset(record['path'])
    assert isinstance(mesh,unreal.StaticMesh), record['path']
    bounds = mesh.get_bounding_box()
    low,high,bottom,top = opening
    size = bounds.max-bounds.min
    assert top-bottom == 220 and high-low == 200
    assert all(abs(a-b) < .1 for a,b in zip((size.x,size.y,size.z),record['size_cm'])), size
    center_x = (low+high-bounds.min.x-bounds.max.x)/2
    center_y = -14-(bounds.min.y+bounds.max.y)/2
    actor = place_model(mesh,'E1 south window 4',(center_x,center_y,bottom-5-bounds.min.z),0,tag)
    component = actor.static_mesh_component
    glazing = LIB.load_asset('/Game/EchoProtocol/Mansion/Pilot/M_PilotClearGlass')
    assert glazing
    slots = [i for i in range(component.get_num_materials())
             if 'glass' in component.get_material(i).get_name().lower()]
    assert slots, record['id']
    for index in slots:
        component.set_material(index,glazing)


def show_door_wood_and_metal_from_both_sides():
    factory = unreal.MaterialInstanceConstantFactoryNew()
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    edits = unreal.MaterialEditingLibrary
    for actor in ACTORS.get_all_level_actors():
        if 'MansionFrontHall_door' not in [str(t) for t in actor.tags]:
            continue
        component = actor.static_mesh_component
        mesh = component.static_mesh
        for i in range(component.get_num_materials()):
            source = mesh.get_material(i)
            if 'glass' in source.get_name().lower():
                continue
            name = source.get_name()+'_E1TwoSided'
            path = f'{TARGET}/Materials/{name}'
            material = LIB.load_asset(path) if LIB.does_asset_exist(path) else None
            if material is None:
                material = tools.create_asset(name,f'{TARGET}/Materials',unreal.MaterialInstanceConstant,factory)
                assert material, name
                edits.set_material_instance_parent(material,source)
                overrides = material.get_editor_property('base_property_overrides')
                overrides.set_editor_property('override_two_sided',True)
                overrides.set_editor_property('two_sided',True)
                material.set_editor_property('base_property_overrides',overrides)
                edits.update_material_instance(material)
                LIB.set_metadata_tag(material,'AI_Source','https://polyhaven.com/a/modular_urban_apartments_facade')
                LIB.set_metadata_tag(material,'AI_License','CC0-1.0')
                LIB.set_metadata_tag(material,'AI_Desc','E1 render sidedness override of the sourced door material')
                assert LIB.save_loaded_asset(material)
            component.set_material(i,material)


def install():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_name() == MAP.rsplit('/',1)[1], world.get_path_name()
    tag = 'MansionFrontHall_' + STAGE
    structure_tag = 'MansionFrontHall_south' if STAGE == 'window' else tag
    for actor in ACTORS.get_all_level_actors():
        if {tag,structure_tag}.intersection(str(t) for t in actor.tags):
            assert ACTORS.destroy_actor(actor), actor

    if STAGE == 'door':
        fit_door(tag)
    else:
        record = 'south' if STAGE == 'window' else STAGE
        part = json.loads((SOURCE/f'{record}.json').read_text(encoding='utf-8'))
        name = part['name']
        place_model(import_structure(name),name,part['origin'],0,structure_tag)
        if STAGE == 'window':
            fit_window(tag,part['openings'][1])
            show_door_wood_and_metal_from_both_sides()
    if STAGE == 'floor':
        start = ACTORS.spawn_actor_from_class(unreal.PlayerStart,unreal.Vector(940,-430,93),
                                               unreal.Rotator(yaw=90))
        start.set_actor_label('E1 Forecourt review start')
        start.set_folder_path('Mansion/Front hall')
        start.set_editor_property('player_start_tag','E1')
        start.tags = [tag]

    assert unreal.EditorLoadingAndSavingUtils.save_map(world,MAP)
    runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    unreal.log(f'[MansionFrontHall] Saved {STAGE}')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
