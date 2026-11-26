"""Resolve the remaining surface-source findings on the active estate."""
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
BENCH='/Game/Assets/PolyHaven/MansionChangingRoom/Bench/'
LEGACY='/Game/Assets/Props/ModularStreetSeating/'
SOURCE='https://polyhaven.com/a/modular_street_seating'
MUGS='/Game/Assets/PolyHaven/Props/CoffeeCart_01/CoffeeCart_01_1k/Materials/CoffeeCart_01_mugs'
HOUSE='/Game/Assets/Sketchfab/MansionNearbyHouse/NearbyModernHouse/Materials/general'
SOFA='/Game/Assets/Sketchfab/MansionFittings/SM_MansionModernSofa/SM_MansionModernSofa/Materials/metal'
FINISH='/Game/Assets/PolyHaven/MansionRoomFinishes/'
SWAPS={
    MUGS:FINISH+'BasementStaffBath/MI_BasementStaffBathCeramic',
    HOUSE:'/Game/Assets/PolyHaven/Commercial/concrete_wall_008/MI_concrete_wall_008',
    SOFA:FINISH+'BasementStaffBath/MI_BasementStaffBathSteel',
}


def install():
    records=[]
    for suffix in ('Supports','Timber'):
        material=LIB.load_asset(BENCH+'MI_ModularStreetSeating_'+suffix)
        assert material,suffix
        for key in EDIT.get_texture_parameter_names(material):
            tex=EDIT.get_material_instance_texture_parameter_value(material,key)
            if not tex or not tex.get_path_name().startswith(LEGACY):
                continue
            destination=BENCH+tex.get_name()
            new=LIB.load_asset(destination) if LIB.does_asset_exist(destination) else LIB.duplicate_asset(tex.get_path_name(),destination)
            assert new,destination
            LIB.set_metadata_tag(new,'AI_Source',SOURCE)
            LIB.set_metadata_tag(new,'AI_License','CC0-1.0')
            LIB.set_metadata_tag(new,'AI_Desc','Original unmodified texture for the modular timber or steel bench.')
            assert LIB.save_loaded_asset(new)
            EDIT.set_material_instance_texture_parameter_value(material,key,new)
            assert EDIT.get_material_instance_texture_parameter_value(material,key)==new,(suffix,key)
            records.append(dict(material=material.get_path_name(),old=tex.get_path_name(),new=new.get_path_name()))
        assert LIB.save_loaded_asset(material)

    substitutions={LIB.load_asset(old):LIB.load_asset(new) for old,new in SWAPS.items()}
    assert len(substitutions)==3 and all(old and new for old,new in substitutions.items())
    for actor in ACTORS.get_all_level_actors():
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            for index in range(component.get_num_materials()):
                old=component.get_material(index)
                new=substitutions.get(old)
                if new:
                    component.set_material(index,new)
                    records.append(dict(actor=actor.get_actor_label(),slot=index,old=old.get_path_name(),new=new.get_path_name()))

    assert 1+2+1==sum('actor' in item for item in records),records
    assert unreal.EditorLoadingAndSavingUtils.save_map(EDITOR.get_editor_world(),MAP)
    runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    (ROOT/'AI/test_runs/mansion_last_untextured_surfaces.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[MansionAuditFinish] Repaired {len(records)} material slots and texture links.')


try:
    install()
finally:
    unreal.SystemLibrary.quit_editor()
