"""Replace two ill-fitting interior trims in place, retaining the doors and wall openings."""
import json
from pathlib import Path
import shutil
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
MAP = '/Game/Maps/L_EchoProtocol_Mansion_Landscape'
SOURCE = ROOT / 'SourceArt/MansionFrontHall/FoyerFrames'
TARGET = '/Game/EchoProtocol/Mansion/FrontHall'
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
MATERIALS = {
    'Oak': '/Game/EchoProtocol/Mansion/Pilot/MI_PilotOakUV',
    'Stop': '/Game/Assets/PolyHaven/MansionFinishes/Pilot/metal_plate_02/MI_PilotMetal',
}
FRAMES = {
    'Gallery frame to FOY': ('SM_Mansion_FoyerGalleryFrame', (1000, 1000, 0), 0),
    'Study door frame': ('SM_Mansion_FoyerStudyFrame', (600, 400, 0), 90),
}


def import_frame(name):
    task = unreal.AssetImportTask()
    task.filename = str(SOURCE / f'{name}.fbx')
    task.destination_path = TARGET
    task.destination_name = name
    task.replace_existing = True
    task.automated = True
    task.save = False
    options = unreal.FbxImportUI()
    options.set_editor_property('automated_import_should_detect_type', False)
    options.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH)
    options.set_editor_property('import_mesh', True)
    options.set_editor_property('import_materials', False)
    options.set_editor_property('import_textures', False)
    data = options.static_mesh_import_data
    data.set_editor_property('combine_meshes', True)
    data.set_editor_property('auto_generate_collision', False)
    data.set_editor_property('generate_lightmap_u_vs', False)
    task.options = options
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    frame = LIB.load_asset(f'{TARGET}/{name}')
    assert isinstance(frame, unreal.StaticMesh) and frame.get_num_triangles(0) > 80, name
    for index, slot in enumerate(frame.get_editor_property('static_materials')):
        material = LIB.load_asset(MATERIALS[str(slot.get_editor_property('material_slot_name'))])
        assert material, name
        frame.set_material(index, material)
    frame.get_editor_property('body_setup').set_editor_property('collision_trace_flag',
                                                                unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    LIB.set_metadata_tag(frame, 'AI_Source', 'Faultline/MansionFrontHall; fitted casing with existing Poly Haven oak and metal finishes')
    LIB.set_metadata_tag(frame, 'AI_License', 'Project original; surface scans CC0-1.0')
    LIB.set_metadata_tag(frame, 'AI_Tags', 'Foyer, fitted door frame, oak architrave, mitered head')
    LIB.set_metadata_tag(frame, 'AI_Desc', 'Fitted head and jambs with thickness and eased edges, matching the existing opening.')
    assert LIB.save_loaded_asset(frame, only_if_is_dirty=False)
    return frame


def install():
    map_file = ROOT / 'Content/Maps/L_EchoProtocol_Mansion_Landscape.umap'
    backup = ROOT / 'AI/backups/foyer-visual-pass/frames' / map_file.name
    backup.parent.mkdir(parents=True, exist_ok=True)
    if not backup.exists():
        shutil.copy2(map_file, backup)
        assert map_file.read_bytes() == backup.read_bytes()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    targets = {actor.get_actor_label(): actor for actor in actors if actor.get_actor_label() in FRAMES}
    assert set(targets) == set(FRAMES), sorted(targets)
    rows = []
    for label, (name, location, yaw) in FRAMES.items():
        actor = targets[label]
        component = actor.static_mesh_component
        previous = component.static_mesh.get_path_name()
        assert component.set_static_mesh(import_frame(name)) or component.static_mesh.get_name() == name
        for index in range(component.get_num_materials()):
            component.set_material(index, component.static_mesh.get_material(index))
        assert actor.set_actor_location(unreal.Vector(*location), False, True)
        actor.set_actor_rotation(unreal.Rotator(yaw=yaw), False)
        component.set_collision_profile_name('BlockAll')
        scale = actor.get_actor_scale3d()
        assert (scale.x, scale.y, scale.z) == (1, 1, 1)
        rows.append(dict(actor=label, old=previous, mesh=component.static_mesh.get_path_name(), location=location, yaw=yaw))
    assert unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)
    (ROOT / 'AI/test_runs/foyer_doorframe_repair.json').write_text(json.dumps(rows, indent=2), encoding='utf-8')
    unreal.log('[FoyerFrames] Saved the two fitted frames.')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
