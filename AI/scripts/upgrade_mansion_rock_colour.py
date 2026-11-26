"""Blend the source colour at the one exposed terrain join."""
import json
import re
import runpy
from pathlib import Path

import unreal


ROOT = Path(unreal.Paths.project_dir())
AI = ROOT/'AI'
SOURCE = 'https://polyhaven.com/a/coast_line_01'
LABEL = 'East service approach lower slope'
FOLDER = '/Game/Assets/PolyHaven/MansionDrainside/coast_line_01/coast_line_01_2k'
EDIT = unreal.MaterialEditingLibrary
LIB = unreal.EditorAssetLibrary
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def asset(name, kind, factory):
    package = f'{FOLDER}/Materials/{name}'
    if LIB.does_asset_exist(package):
        return LIB.load_asset(package)
    return TOOLS.create_asset(name,f'{FOLDER}/Materials',kind,factory())


def connect(source, target, label, output=''):
    assert EDIT.connect_material_expressions(source,output,target,label), label


def parameter(material, name, node_class, value, x, y):
    node = EDIT.create_material_expression(material,node_class,x,y)
    node.set_editor_property('parameter_name',name)
    node.set_editor_property('default_value',value)
    return node


def make_master(native):
    template = native
    while isinstance(template,unreal.MaterialInstanceConstant):
        template = template.get_editor_property('parent')
    assert isinstance(template,unreal.Material), template
    package = f'{FOLDER}/Materials/M_CoastLineMatchedTransition'
    if LIB.does_asset_exist(package):
        ready = LIB.load_asset(package)
        if 'SeamColorGain' in {str(name) for name in EDIT.get_vector_parameter_names(ready)}:
            return ready
        raise RuntimeError('The copied material has no local blend graph')
    material = LIB.duplicate_asset(template.get_path_name(),package)
    assert isinstance(material,unreal.Material)
    material.set_editor_property('two_sided',True)
    properties = unreal.MaterialProperty
    attrs = material.get_editor_property('use_material_attributes')
    if attrs:
        original = EDIT.get_material_property_input_node(material,properties.MP_MATERIAL_ATTRIBUTES)
        output = EDIT.get_material_property_input_node_output_name(material,properties.MP_MATERIAL_ATTRIBUTES)
        assert original
        color = EDIT.create_material_expression(material,unreal.MaterialExpressionBreakMaterialAttributes,-680,-210)
        connect(original,color,'',output)
        color_output = next(pin for pin in EDIT.get_material_expression_output_names(color)
                            if str(pin).replace(' ','')=='BaseColor')
    else:
        color = EDIT.get_material_property_input_node(material,properties.MP_BASE_COLOR)
        color_output = EDIT.get_material_property_input_node_output_name(material,properties.MP_BASE_COLOR)
        assert color
    world = EDIT.create_material_expression(material,unreal.MaterialExpressionWorldPosition,-1000,60)
    center = parameter(material,'SeamCenterCm',unreal.MaterialExpressionVectorParameter,
                       unreal.LinearColor(4570,1550,0,0),-960,200)
    gain = parameter(material,'SeamColorGain',unreal.MaterialExpressionVectorParameter,
                     unreal.LinearColor(1,1,1,1),-700,0)
    inner = parameter(material,'FullBlendRadiusCm',unreal.MaterialExpressionScalarParameter,155.,-720,180)
    outer = parameter(material,'BlendEndRadiusCm',unreal.MaterialExpressionScalarParameter,415.,-720,310)
    xy_outputs = []
    for index,source in enumerate((world,center)):
        mask = EDIT.create_material_expression(material,unreal.MaterialExpressionComponentMask,-690,45+index*90)
        mask.set_editor_property('r',True)
        mask.set_editor_property('g',True)
        mask.set_editor_property('b',False)
        mask.set_editor_property('a',False)
        connect(source,mask,'')
        xy_outputs.append(mask)
    distance = EDIT.create_material_expression(material,unreal.MaterialExpressionDistance,-490,100)
    connect(xy_outputs[0],distance,'A')
    connect(xy_outputs[1],distance,'B')
    falloff = EDIT.create_material_expression(material,unreal.MaterialExpressionSmoothStep,-400,220)
    connect(distance,falloff,'Value')
    connect(inner,falloff,'Min')
    connect(outer,falloff,'Max')
    blend = EDIT.create_material_expression(material,unreal.MaterialExpressionLinearInterpolate,-220,90)
    blend.set_editor_property('const_b',1.0)
    connect(gain,blend,'A')
    connect(falloff,blend,'Alpha')
    color_out = EDIT.create_material_expression(material,unreal.MaterialExpressionMultiply,0,-100)
    connect(color,color_out,'A',color_output)
    connect(blend,color_out,'B')
    if attrs:
        updated = EDIT.create_material_expression(material,unreal.MaterialExpressionSetMaterialAttributes,250,0)
        # BaseColor's attribute ID from MaterialAttributeDefinitionMap.cpp.
        updated.set_editor_property('attribute_set_types',[unreal.Guid(0x69B8D336,0x16ED4D49,0x9AA49729,0x2F050F7A)])
        pins = EDIT.get_material_expression_input_names(updated)
        unreal.log(f'[MansionRockColour] Material attribute pins {pins}')
        connect(original,updated,'',output)
        color_pin = next(pin for pin in pins if str(pin).replace(' ','')=='BaseColor')
        connect(color_out,updated,color_pin)
        assert EDIT.connect_material_property(updated,'',properties.MP_MATERIAL_ATTRIBUTES)
    else:
        assert EDIT.connect_material_property(color_out,'',properties.MP_BASE_COLOR)
    LIB.set_metadata_tag(material,'AI_Source',SOURCE)
    LIB.set_metadata_tag(material,'AI_License','CC0-1.0')
    LIB.set_metadata_tag(material,'AI_Tags','mansion, terrain, rock colour transition')
    EDIT.recompile_material(material)
    assert LIB.save_loaded_asset(material)
    return material


def copy_native_parameters(native, instance):
    textures = {}
    for name in ('BaseColorTexture','NormalTexture','MetallicRoughnessTexture'):
        texture = EDIT.get_material_instance_texture_parameter_value(native,name)
        assert isinstance(texture,unreal.Texture2D) and LIB.get_metadata_tag(texture,'AI_Source')==SOURCE
        assert texture.get_editor_property('srgb') == (name=='BaseColorTexture')
        EDIT.set_material_instance_texture_parameter_value(instance,name,texture)
        textures[name] = texture
    for name in EDIT.get_scalar_parameter_names(native):
        value = EDIT.get_material_instance_scalar_parameter_value(native,name)
        EDIT.set_material_instance_scalar_parameter_value(instance,name,value)
    for name in EDIT.get_vector_parameter_names(native):
        value = EDIT.get_material_instance_vector_parameter_value(native,name)
        EDIT.set_material_instance_vector_parameter_value(instance,name,value)
    for name in EDIT.get_static_switch_parameter_names(native):
        value = EDIT.get_material_instance_static_switch_parameter_value(native,name)
        EDIT.set_material_instance_static_switch_parameter_value(instance,name,value,update_material_instance=False)
    return textures


def main():
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_name() == 'L_EchoProtocol_Mansion'
    targets = [actor for actor in ACTORS.get_all_level_actors() if actor.get_actor_label()==LABEL]
    target, = targets
    comp = target.get_component_by_class(unreal.StaticMeshComponent)
    mesh = comp.get_editor_property('static_mesh')
    native = mesh.get_material(0)
    assert comp.get_num_materials()==1 and LIB.get_metadata_tag(native,'AI_Source')==SOURCE
    assert comp.get_material(0)==native or comp.get_material(0).get_name()=='MI_ServicePathRockColour'
    master = make_master(native)
    instance = asset('MI_ServicePathRockColour',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew)
    EDIT.set_material_instance_parent(instance,master)
    EDIT.update_material_instance(instance)
    textures = copy_native_parameters(native,instance)
    match = re.search(r'-MansionRockGain=([0-9.]+),([0-9.]+),([0-9.]+)',unreal.SystemLibrary.get_command_line())
    gain = list(map(float,match.groups())) if match else [2.28,1.97,1.56]
    assert max(gain)<=2.65
    shape = re.search(r'-MansionRockShape=(\d+),(\d+),(\d+),(\d+)',unreal.SystemLibrary.get_command_line())
    x,y,inner,outer = map(int,shape.groups()) if shape else (4570,1550,155,415)
    assert 0 < inner < outer
    assert 'SeamColorGain' in {str(name) for name in EDIT.get_vector_parameter_names(master)}
    EDIT.set_material_instance_vector_parameter_value(instance,'SeamColorGain',unreal.LinearColor(*gain,1))
    EDIT.set_material_instance_vector_parameter_value(instance,'SeamCenterCm',unreal.LinearColor(x,y,0,0))
    EDIT.set_material_instance_scalar_parameter_value(instance,'FullBlendRadiusCm',float(inner))
    EDIT.set_material_instance_scalar_parameter_value(instance,'BlendEndRadiusCm',float(outer))
    LIB.set_metadata_tag(instance,'AI_Source',SOURCE)
    LIB.set_metadata_tag(instance,'AI_License','CC0-1.0')
    LIB.set_metadata_tag(instance,'AI_Tags','mansion, terrain, rock colour transition')
    EDIT.update_material_instance(instance)
    applied = EDIT.get_material_instance_vector_parameter_value(instance,'SeamColorGain')
    assert all(abs(a-b)<.00001 for a,b in zip((applied.r,applied.g,applied.b),gain))
    assert LIB.save_loaded_asset(instance)
    comp.modify()
    comp.set_material(0,instance)
    assert comp.get_material(0)==instance
    assert LEVELS.save_current_level()
    path = AI/'mansion_fresh_level.json'
    state = json.loads(path.read_text(encoding='utf-8'))
    state['rock_colour_transition'] = dict(actor=LABEL,source=SOURCE,material=instance.get_path_name(),
        parent=master.get_path_name(),original=native.get_path_name(),
        textures={name:value.get_path_name() for name,value in textures.items()},
        center_cm=[x,y],full_radius_cm=inner,fade_end_cm=outer,gain=gain)
    path.write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    unreal.log(f'[MansionRockColour] Saved the localized colour transition with gain {gain}')


try:
    main()
finally:
    unreal.SystemLibrary.quit_editor()
