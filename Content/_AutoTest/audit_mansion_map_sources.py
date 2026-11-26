"""List the active map's visible mesh slots and flag placeholder or unapproved inputs."""
from collections import Counter
import json
from pathlib import Path

import unreal


ROOT=Path(unreal.Paths.project_dir())
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LIB=unreal.EditorAssetLibrary
EDIT=unreal.MaterialEditingLibrary
APPROVED=tuple(f'/Game/Assets/{provider}/' for provider in ('Megascans','CitySample','PolyHaven','AmbientCG','Sketchfab'))
# The user supplied and requested placement of this particular Meshy model on November 26, 2026.
APPROVED+=('/Game/Assets/Meshy/Props/TreasureChest/',)
PROJECT=('/Game/EchoProtocol/Mansion/',)
DEFAULTS={'WorldGridMaterial','DefaultMaterial','DefaultSurface','MI_Default','M_WorldGridMaterial'}
MATERIAL_NOTES={}
NEUTRAL_GLTF={f'/InterchangeAssets/gltf/Textures/{name}.{name}' for name in
              ('T_Anisotropy_Direction_Linear','T_White_Linear','T_White_srgb','T_Generic_N')}
OPTICAL_EXCEPTIONS={
    'M_PilotClearGlass':'Clear exterior glazing.',
    'MI_IndoorPoolWater':'Refractive indoor pool surface.',
    'M_IndoorPoolDiffuser':'Translucent indoor pool light diffuser.',
    'M_MonitoringFluorescentDiffuser':'Translucent light diffuser in an approved fixture.',
    'MI_PowderRoomPrivacyGlass':'Translucent privacy glazing.',
    'M_MansionSilverMirror':'Reflective bathroom mirror material.',
    'MI_OutdoorPoolWater':'Refractive outdoor pool surface.',
    'wine_bottles_01_wine_clear':'Transmission from the original Poly Haven bottle.',
    'wine_bottles_01_wine_red':'Transmission from the original Poly Haven bottle.',
    'wine_bottles_01_wine_light_red':'Transmission from the original Poly Haven bottle.',
}
HOUSE_GLASS='/Game/Assets/Sketchfab/MansionNearbyHouse/NearbyModernHouse/Materials/glass.glass'


def landscape_textures(material):
    registry=unreal.AssetRegistryHelpers.get_asset_registry()
    registry.wait_for_completion()
    option=unreal.AssetRegistryDependencyOptions()
    option.set_editor_property('include_hard_package_references',True)
    packages=[asset_path(material).split('.')[0]]
    seen=set()
    found=[]
    while packages:
        key=packages.pop()
        if key in seen:continue
        seen.add(key)
        for dependency in registry.get_dependencies(key,option) or ():
            dependency=str(dependency)
            if not dependency.startswith('/Game/'):continue
            obj=LIB.load_asset(dependency)
            if isinstance(obj,unreal.Texture):found.append(asset_path(obj))
            elif isinstance(obj,(unreal.MaterialInterface,unreal.MaterialFunctionInterface)):
                packages.append(dependency)
    return found


def asset_path(asset):
    return asset.get_path_name() if asset else ''


def material_details(material):
    path=asset_path(material)
    if path in MATERIAL_NOTES:return MATERIAL_NOTES[path]
    material_flags=[]
    name=material.get_name() if material else ''
    if not material or name in DEFAULTS or 'blockout' in path.lower():material_flags.append('missing or placeholder material')
    if not path.startswith(APPROVED+PROJECT):material_flags.append('material outside approved or fitted locations')
    textures=[]
    base=material
    while isinstance(base,unreal.MaterialInstance):
        if not textures:
            params=EDIT.get_texture_parameter_names(base)
            textures=[asset_path(EDIT.get_material_instance_texture_parameter_value(base,key)) for key in params]
        base=base.get_editor_property('parent')
    if not textures and isinstance(base,unreal.Material):
        textures=[asset_path(asset) for asset in EDIT.get_used_textures(base)]
    textures=sorted(set(item for item in textures if item))
    if not textures and name=='M_EstateLandscape':textures=sorted(set(landscape_textures(material)))
    neutral=sorted(set(textures)&NEUTRAL_GLTF) if asset_path(base).startswith('/InterchangeAssets/gltf/') else []
    textures=[item for item in textures if item not in neutral]
    exception=OPTICAL_EXCEPTIONS.get(name)
    if path==HOUSE_GLASS:exception='Transparent glazing from the original CC BY model.'
    if not textures and not exception:
        material_flags.append('no approved texture inputs reported')
    if any(not item.startswith(APPROVED) for item in textures):material_flags.append('texture outside the approved project sources')
    details=dict(path=path,parent=asset_path(base),textures=textures,
                 neutral_importer_defaults=neutral,exception=exception,flags=material_flags)
    MATERIAL_NOTES[path]=details
    return details


def run():
    world=EDITOR.get_editor_world()
    assert world.get_name()=='L_EchoProtocol_Mansion_Landscape'
    rows=[]
    flags=Counter()
    for actor in ACTORS.get_all_level_actors():
        if actor.get_editor_property('hidden'):continue
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            if not component.get_editor_property('visible') or component.get_editor_property('hidden_in_game'):continue
            mesh=component.static_mesh
            if not mesh:continue
            path=asset_path(mesh)
            count=mesh.get_num_triangles(0)
            faults=[]
            if path.startswith('/Engine/BasicShapes/') or mesh.get_name().startswith('SM_BO_'):
                faults.append('engine basic shape or blockout mesh')
            if count<=12:faults.append('12 triangles or fewer')
            if not path.startswith(APPROVED+PROJECT):faults.append('mesh outside approved or fitted locations')
            if path.startswith(PROJECT) and not LIB.get_metadata_tag(mesh,'AI_Source'):
                faults.append('fitted mesh missing source record')
            materials=[material_details(component.get_material(index))['path'] for index in range(max(component.get_num_materials(),1))]
            for material in materials:flags.update(MATERIAL_NOTES[material]['flags'])
            flags.update(faults)
            rows.append(dict(actor=actor.get_actor_label(),mesh=path,triangles=count,source=LIB.get_metadata_tag(mesh,'AI_Source'),
                             materials=materials,flags=faults))
        if isinstance(actor,unreal.Landscape):
            material=actor.get_editor_property('landscape_material')
            details=material_details(material)
            flags.update(details['flags'])
            rows.append(dict(actor=actor.get_actor_label(),mesh='Continuous Landscape',triangles=None,materials=[details['path']],flags=[]))
    receipt=dict(map=world.get_path_name(),visible_meshes=len(rows),flags=sum(flags.values()),counts=dict(flags),
                 distinct_materials=len(MATERIAL_NOTES),material_details=MATERIAL_NOTES,items=rows)
    (ROOT/'AI/test_runs/mansion_final_asset_audit.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[MansionSourceAudit] {len(rows)} visible rows. {sum(flags.values())} flags. {dict(flags)}')


try:
    run()
finally:
    unreal.SystemLibrary.quit_editor()
