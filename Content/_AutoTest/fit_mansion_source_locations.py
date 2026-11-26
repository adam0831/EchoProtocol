"""Put the active estate's legacy facade textures under the right provider."""
import json
from pathlib import Path
import runpy

import unreal


ROOT=Path(unreal.Paths.project_dir())
LIB=unreal.EditorAssetLibrary
EDIT=unreal.MaterialEditingLibrary
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
MAP='/Game/Maps/L_EchoProtocol_Mansion_Landscape'
OLD='/Game/Assets/Buildings/UrbanApartmentsFacade/'
APPROVED='/Game/Assets/PolyHaven/MansionGallery/FacadeSource/'
SOURCE='https://polyhaven.com/a/modular_urban_apartments_facade'
OLD_MATERIAL='MI_UrbanApartmentsFacade_Objects'
OLD_WINDOW='SM_UrbanApartmentsFacade_WindowCenteredLarge01'


def provider_copy(source):
    name=source.get_name()
    destination=APPROVED+name
    asset=LIB.load_asset(destination) if LIB.does_asset_exist(destination) else LIB.duplicate_asset(source.get_path_name(),destination)
    assert asset,name
    origin=LIB.get_metadata_tag(source,'AI_Source')
    if origin:assert SOURCE==origin,(name,origin)
    LIB.set_metadata_tag(asset,'AI_Source',SOURCE)
    LIB.set_metadata_tag(asset,'AI_License','CC0-1.0')
    LIB.set_metadata_tag(asset,'AI_Desc','Native modular facade asset by James Ray Cock, copied for the active mansion without remapping UVs.')
    assert LIB.save_loaded_asset(asset)
    return asset


def install():
    old_material=LIB.load_asset(OLD+OLD_MATERIAL)
    old_window=LIB.load_asset(OLD+OLD_WINDOW)
    assert old_material and old_window
    material=provider_copy(old_material)
    window=provider_copy(old_window)
    textures=[]
    for key in EDIT.get_texture_parameter_names(old_material):
        tex=EDIT.get_material_instance_texture_parameter_value(old_material,key)
        if tex and tex.get_path_name().startswith(OLD):
            new=provider_copy(tex)
            EDIT.set_material_instance_texture_parameter_value(material,key,new)
            actual=EDIT.get_material_instance_texture_parameter_value(material,key)
            assert actual==new,(str(key),new.get_path_name(),actual.get_path_name() if actual else None)
            textures.append([str(key),tex.get_path_name(),new.get_path_name()])
    assert len(textures)>=3,textures
    EDIT.update_material_instance(material)
    assert LIB.save_loaded_asset(material)
    for index in range(len(window.get_editor_property('static_materials'))):
        if window.get_material(index)==old_material:window.set_material(index,material)
    assert LIB.save_loaded_asset(window)
    corrected=[]
    for actor in ACTORS.get_all_level_actors():
        for comp in actor.get_components_by_class(unreal.StaticMeshComponent):
            if comp.static_mesh==old_window:
                assert comp.set_static_mesh(window)
                corrected.append([actor.get_actor_label(),'modular facade window'])
            for index in range(comp.get_num_materials()):
                if comp.get_material(index)==old_material:
                    comp.set_material(index,material)
                    corrected.append([actor.get_actor_label(),f'material slot {index}'])
    assert corrected

    receipt=json.loads((ROOT/'AI/test_runs/mansion_final_asset_audit.json').read_text(encoding='utf-8'))
    described=[]
    for item in receipt['items']:
        if 'fitted mesh missing source record' not in item['flags']:continue
        asset=LIB.load_asset(item['mesh'])
        name=asset.get_name()
        model=next((path for path in (ROOT/'SourceArt').rglob(name+'.fbx')),None)
        assert model,(name,'Expected the original fitted model file to be in SourceArt.')
        relative=model.relative_to(ROOT).as_posix()
        LIB.set_metadata_tag(asset,'AI_Source','Faultline/'+relative)
        LIB.set_metadata_tag(asset,'AI_License','Project original; visible surface finishes remain audited separately.')
        LIB.set_metadata_tag(asset,'AI_Desc','Original fitted mansion geometry, exact source in SourceArt.')
        assert LIB.save_loaded_asset(asset)
        described.append([item['actor'],relative])
    assert described
    w=EDITOR.get_editor_world()
    assert unreal.EditorLoadingAndSavingUtils.save_map(w,MAP)
    runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    (ROOT/'AI/test_runs/mansion_source_location_repairs.json').write_text(json.dumps(
        dict(corrected=corrected,textures=textures,recorded_original_geometry=described),indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[MansionSourceFix] Repointed {len(corrected)} map slots and recorded {len(described)} source files.')


try:
    install()
finally:
    unreal.SystemLibrary.quit_editor()
