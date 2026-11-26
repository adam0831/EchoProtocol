"""Reimport the repaired slab profiles while preserving their surface assignments."""

import json
from pathlib import Path
import traceback

import unreal


ROOT = Path(unreal.Paths.project_dir())
ASSEMBLY = ROOT / 'SourceArt/MansionFacadeJoins'
LIB = unreal.EditorAssetLibrary
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def install():
    manifest = json.loads((ASSEMBLY / 'meshes.json').read_text(encoding='utf-8'))
    resolved = {}
    for actor in ACTORS.get_all_level_actors():
        if not isinstance(actor, unreal.StaticMeshActor):
            continue
        component = actor.static_mesh_component
        mesh = component.static_mesh
        if mesh and mesh.get_name() in manifest:
            name = mesh.get_name()
            assert name not in resolved, name
            resolved[name] = component
    assert set(resolved) == set(manifest)
    tasks = []
    saved = []
    for name, component in resolved.items():
        mesh = component.static_mesh
        folder = mesh.get_path_name().rsplit('/', 1)[0]
        slots = {str(slot.material_slot_name): (slot.material_interface, component.get_material(index))
                 for index, slot in enumerate(mesh.get_editor_property('static_materials'))}
        assert slots and all(mesh_mat and instance for mesh_mat, instance in slots.values()), name
        loc, extent = component.get_owner().get_actor_bounds(False)
        task = unreal.AssetImportTask()
        task.filename = str(ASSEMBLY / f'{name}.fbx')
        task.destination_path = folder
        task.destination_name = name
        task.automated = True
        task.replace_existing = True
        task.save = False
        options = unreal.FbxImportUI()
        options.set_editor_property('automated_import_should_detect_type', False)
        options.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH)
        options.set_editor_property('import_mesh', True)
        options.set_editor_property('import_materials', False)
        options.set_editor_property('import_textures', False)
        options.static_mesh_import_data.set_editor_property('combine_meshes', True)
        options.static_mesh_import_data.set_editor_property('auto_generate_collision', False)
        task.options = options
        tasks.append(task)
        saved.append((name, mesh, component, slots, loc, extent))

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for name, mesh, component, prior, old_loc, old_extent in saved:
        assert component.static_mesh == mesh and mesh.get_num_triangles(0) > 12, name
        loc, extent = component.get_owner().get_actor_bounds(False)
        assert abs(loc.x-old_loc.x)<.06 and abs(loc.z-old_loc.z)<.06, (name, loc, old_loc)
        assert abs(extent.x-old_extent.x)<.06 and abs(extent.z-old_extent.z)<.06, (name, extent, old_extent)
        assert abs(loc.y-old_loc.y-1)<.07 and abs(extent.y-old_extent.y+1)<.07, (name, loc, extent, old_loc, old_extent)
        slots = mesh.get_editor_property('static_materials')
        assert {str(slot.material_slot_name) for slot in slots} == set(prior), (name, slots, prior)
        for i, slot in enumerate(slots):
            mesh_mat, instance = prior[str(slot.material_slot_name)]
            mesh.set_material(i, mesh_mat)
            component.set_material(i, instance)
        mesh.get_editor_property('body_setup').set_editor_property(
            'collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE,
        )
    for name, mesh, *_ in saved:
        assert LIB.save_loaded_asset(mesh), name
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log('[FacadeJoins] Twelve slab edges repaired in place and saved.')


try:
    install()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
