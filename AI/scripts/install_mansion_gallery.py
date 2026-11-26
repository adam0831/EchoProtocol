"""Import the Option C entrance architecture at its plan coordinates."""

import json
import math
from pathlib import Path
import re
import runpy
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
TARGET = '/Game/EchoProtocol/Mansion/GuestGallery'
SOURCE = ROOT/'SourceArt/MansionGuestGallery'
STAGE = re.search(r'-GalleryStage=(\w+)',unreal.SystemLibrary.get_command_line())[1]
STUDY = STAGE.startswith('study')
if STUDY:
    TARGET = '/Game/EchoProtocol/Mansion/Study'
    SOURCE = ROOT/'SourceArt/MansionStudy'
LIB = unreal.EditorAssetLibrary
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
FINISHES = {
    'Oak': '/Game/Assets/PolyHaven/MansionFinishes/BedroomOak/MI_MansionBedroomOak',
    'Marble': '/Game/Assets/PolyHaven/MansionFinishes/GroundFloorMarble/MI_MansionGroundFloorMarble',
    'Concrete': '/Game/Assets/PolyHaven/Commercial/concrete_wall_008/MI_concrete_wall_008',
    'Plaster': '/Game/Assets/PolyHaven/MansionFinishes/Pilot/white_plaster_02/MI_PilotPlaster',
}
if STUDY:
    name = 'MI_GalleryCeiling' if STAGE=='studyceiling' else 'MI_GalleryWalls'
    FINISHES['Plaster'] = f'/Game/Assets/PolyHaven/MansionGallery/Finishes/{name}'


def import_structure(name,destination=None):
    package=destination or TARGET
    task = unreal.AssetImportTask()
    task.filename = str(SOURCE/f'{name}.fbx')
    task.destination_path = package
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
    mesh = LIB.load_asset(f'{package}/{name}')
    assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0) > 12, name
    mesh.get_editor_property('body_setup').set_editor_property(
        'collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if STAGE=='frames':
        mesh.get_editor_property('body_setup').set_editor_property('double_sided_geometry',True)
    slots = mesh.get_editor_property('static_materials')
    assert slots, name
    for i,entry in enumerate(slots):
        slot = str(entry.get_editor_property('material_slot_name'))
        material = LIB.load_asset(FINISHES[slot])
        assert material, slot
        mesh.set_material(i,material)
    LIB.set_metadata_tag(mesh,'AI_Source','https://polyhaven.com/a/modular_urban_apartments_facade' if STAGE=='frames' else 'Faultline/MansionStudy' if STUDY else 'Faultline/MansionGuestGallery')
    LIB.set_metadata_tag(mesh,'AI_License','CC0-1.0' if STAGE=='frames' else 'Project original')
    LIB.set_metadata_tag(mesh,'AI_Tags','Mansion, study, fitted architecture' if STUDY else 'Mansion, guest gallery, fitted architecture')
    LIB.set_metadata_tag(mesh,'AI_Desc','Poly Haven 原尺寸門框立柱與裁切拼接橫樑，保留原始 UV，無縮放' if STAGE=='frames' else 'Native-scale Option C entrance architecture with Poly Haven scans')
    assert LIB.save_loaded_asset(mesh)
    return mesh

def fit_gallery_frames(tag):
    source=LIB.load_asset('/Game/Assets/PolyHaven/MansionPilot/Facade/SM_Pilot_DoorFrame')
    assert source and LIB.get_metadata_tag(source,'AI_License')=='CC0-1.0'
    FINISHES['Metal']=source.get_material(0).get_path_name()
    spec=json.loads((SOURCE/'frames.json').read_text())
    meshes={}
    for row in spec['openings']:
        width=round(row['high']-row['low'])
        if width not in meshes:
            meshes[width]=import_structure(f'SM_PH_GalleryFrame_{width}','/Game/Assets/PolyHaven/MansionGallery/Frames')
        center=(row['low']+row['high'])/2
        if row['side']=='E':
            position,yaw=(2407.5,center,0),90
        else:
            axis=1300 if row['side']=='N' else 1000
            position,yaw=(center,axis-7.5,0),0
        actor=place_model(meshes[width],'Gallery frame to '+row['destination'],position,yaw,tag)
        actor.tags=[tag,'GalleryFrame_'+row['destination']]


def fit_study_window(tag):
    assets=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
    source=next(row for row in assets if row['id']=='modular_urban_apartments_facade/window_centered_double_01')
    assert source['license']=='CC0-1.0' and source['size_cm']==[262.0,39.0,230.0],source
    path='/Game/Assets/PolyHaven/MansionStudy/SM_PH_StudyWindowDouble01'
    duplicate=LIB.does_asset_exist(path)
    mesh=LIB.load_asset(path) if duplicate else LIB.duplicate_asset(source['path'],path)
    assert mesh
    body=mesh.get_editor_property('body_setup')
    body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    body.set_editor_property('double_sided_geometry',True)
    glass=LIB.load_asset('/Game/EchoProtocol/Mansion/Pilot/M_PilotClearGlass')
    assert glass
    slots=[i for i,row in enumerate(mesh.get_editor_property('static_materials'))
           if 'glass' in row.material_interface.get_name().lower()]
    assert slots
    for i in slots:mesh.set_material(i,glass)
    LIB.set_metadata_tag(mesh,'AI_Source',source['source'])
    LIB.set_metadata_tag(mesh,'AI_License',source['license'])
    LIB.set_metadata_tag(mesh,'AI_Desc','書房原尺寸雙扇窗，沿用專案透明玻璃')
    assert LIB.save_loaded_asset(mesh)
    bounds=mesh.get_bounding_box()
    middle=(bounds.min+bounds.max)*.5
    west=STAGE=='studywindowwest'
    x,y,yaw=(-7.5,390,-90) if west else (270,-17.5,0)
    angle=math.radians(yaw)
    offset_x=middle.x*math.cos(angle)-middle.y*math.sin(angle)
    offset_y=middle.x*math.sin(angle)+middle.y*math.cos(angle)
    return place_model(mesh,'Study '+('west' if west else 'south')+' window',
                       (x-offset_x,y-offset_y,55-bounds.min.z),yaw,tag)


def place_model(mesh,label,position,yaw,tag):
    actor = ACTORS.spawn_actor_from_class(
        unreal.StaticMeshActor,unreal.Vector(*position),unreal.Rotator(yaw=yaw))
    assert actor.static_mesh_component.set_static_mesh(mesh)
    actor.set_actor_label(label)
    actor.set_folder_path('Mansion/Study' if STUDY else 'Mansion/Guest gallery')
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
    assert world.get_name() == MAP.rsplit('/',1)[1]
    tag = 'MansionStudy'+STAGE[5:].capitalize() if STUDY else 'MansionGuestGallery_' + (STAGE if STAGE in ('floor','ceiling','frames') else 'walls')
    if STAGE=='studydoor':
        tag='MansionStudyFrame'
    for actor in ACTORS.get_all_level_actors():
        if tag in [str(t) for t in actor.tags]:
            assert ACTORS.destroy_actor(actor)
    if STAGE=='studyeast':
        # The front hall's west partition is the study's east partition.
        # Finish the existing actor in place so there is only one physical wall.
        wall, = [a for a in ACTORS.get_all_level_actors() if isinstance(a,unreal.StaticMeshActor)
                 and a.static_mesh_component.static_mesh
                 and a.static_mesh_component.static_mesh.get_name()=='SM_Mansion_FrontHallWest']
        plaster=LIB.load_asset(FINISHES['Plaster'])
        assert plaster and wall.static_mesh_component.get_num_materials()==1
        wall.static_mesh_component.set_material(0,plaster)
    elif STAGE=='frames':
        fit_gallery_frames(tag)
    elif STAGE=='studydoor':
        name='SM_PH_GalleryFrame_100'
        path=f'/Game/Assets/PolyHaven/MansionGallery/Frames/{name}'
        manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))
        row=next(entry for entry in manifest['assets'] if entry['path']==f'{path}.{name}')
        source='https://polyhaven.com/a/modular_urban_apartments_facade'
        mesh=LIB.load_asset(path)
        assert row['source']==source and LIB.get_metadata_tag(mesh,'AI_Source')==source
        assert 'CC0' in row['license'] and LIB.get_metadata_tag(mesh,'AI_License')=='CC0-1.0'
        place_model(mesh,'Study door frame',(607.5,400,0),90,tag)
    elif STAGE in ('studywindowsouth','studywindowwest'):
        name='SM_Mansion_Study'+('West' if STAGE.endswith('west') else 'South')
        wall,=[a for a in ACTORS.get_all_level_actors() if isinstance(a,unreal.StaticMeshActor)
               and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name()==name]
        assert wall.static_mesh_component.static_mesh==import_structure(name),name
        fit_study_window(tag)
    else:
        if STAGE=='studysouth':
            # Refit the buried bearing on the existing study floor asset. Its interior level stays at Z0.
            target_floor, = [a.static_mesh_component.static_mesh for a in ACTORS.get_all_level_actors()
                             if isinstance(a,unreal.StaticMeshActor) and a.actor_has_tag('MansionStudyFloor')]
            assert target_floor==import_structure('SM_Mansion_StudySlab')
        part = json.loads((SOURCE/f'{STAGE}.json').read_text())
        place_model(import_structure(part['name']),part['name'],part['origin'],0,tag)
    assert unreal.EditorLoadingAndSavingUtils.save_map(world,MAP)
    runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    unreal.log(f'[MansionGallery] Saved {STAGE}')

try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
