"""Build the indoor pool's texture-free Single Layer Water material."""

import unreal


FOLDER = '/Game/EchoProtocol/Mansion/Anterooms/Pool'
MASTER = 'M_IndoorPoolWater'
INSTANCE = 'MI_IndoorPoolWater'


def create_water_material():
    assets = unreal.EditorAssetLibrary
    editing = unreal.MaterialEditingLibrary
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    name = f'{FOLDER}/{MASTER}'
    material = assets.load_asset(name) if assets.does_asset_exist(name) else tools.create_asset(
        MASTER,FOLDER,unreal.Material,unreal.MaterialFactoryNew())
    editing.delete_all_material_expressions(material)
    material.set_editor_property('blend_mode',unreal.BlendMode.BLEND_OPAQUE)
    material.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    material.set_editor_property('two_sided',True)

    def node(kind,x,y):
        return editing.create_material_expression(material,kind,x,y)

    def parameter(kind,label,value,x,y):
        expr=node(kind,x,y)
        expr.set_editor_property('parameter_name',label)
        expr.set_editor_property('default_value',value)
        return expr

    scalar=unreal.MaterialExpressionScalarParameter
    vector=unreal.MaterialExpressionVectorParameter
    rgb=unreal.LinearColor
    layers=node(unreal.MaterialExpressionSingleLayerWaterMaterialOutput,490,240)
    pin_names={str(value).replace(' ',''):str(value)
               for value in editing.get_material_expression_input_names(layers)}
    for row,(name,pin,value) in enumerate((
        ('WaterScattering','Scattering Coefficients',rgb(.00022,.00039,.00046,1.)),
        ('WaterAbsorption','Absorption Coefficients',rgb(.0040,.0018,.0009,1.)),
        ('WaterDirectionality','PhaseG',.13),
        ('UnderwaterGain','Color Scale Behind Water',rgb(1.2,1.45,1.5,1.)),
    )):
        control=parameter(scalar if isinstance(value,float) else vector,name,value,120,row*115)
        assert editing.connect_material_expressions(control,'',layers,pin_names[pin.replace(' ','')]),(name,pin)

    waves=node(unreal.MaterialExpressionCustom,15,-240)
    waves.set_editor_property('description','Three travelling surface ripples')
    waves.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    waves.set_editor_property('code','''
        float p = dot(Metres, float2(8.5, 4.1)) + Elapsed * Speed;
        float q = dot(Metres, float2(-6.4, 10.8)) - Elapsed * Speed * 0.81;
        float2 gradient = float2(.88, .43) * cos(p) + float2(-.51, .86) * cos(q) * 0.67;
        float r = dot(Metres, float2(14.4, -1.8)) + Elapsed * Speed * 1.29;
        gradient += float2(.96, -.15) * cos(r) * 0.37;
        return normalize(float3(Strength * gradient, 1.0));
    ''')
    sources=(('Metres',node(unreal.MaterialExpressionTextureCoordinate,-360,-650)),
             ('Elapsed',node(unreal.MaterialExpressionTime,-360,-560)),
             ('Speed',parameter(scalar,'RippleSpeed',1.3,-360,-475)),
             ('Strength',parameter(scalar,'RippleStrength',.024,-360,-360)))
    inputs=[]
    for name,_ in sources:
        pin=unreal.CustomInput()
        pin.set_editor_property('input_name',name)
        inputs.append(pin)
    waves.set_editor_property('inputs',inputs)
    for name,expr in sources:
        assert editing.connect_material_expressions(expr,'',waves,name),name

    for row,(label,value,prop,expr_kind) in enumerate((
        ('WaterSurfaceOpacity',.045,unreal.MaterialProperty.MP_OPACITY,scalar),
        ('WaterRoughness',.093,unreal.MaterialProperty.MP_ROUGHNESS,scalar),
        ('WaterSpecular',.31,unreal.MaterialProperty.MP_SPECULAR,scalar),
        ('WaterTint',rgb(.008,.018,.021,1.),unreal.MaterialProperty.MP_BASE_COLOR,vector),
    )):
        control=parameter(expr_kind,label,value,-330,125+row*110)
        assert editing.connect_material_property(control,'',prop),label
    assert editing.connect_material_property(waves,'',unreal.MaterialProperty.MP_NORMAL)
    editing.recompile_material(material)
    assets.set_metadata_tag(material,'AI_Source','Faultline/Mansion/IndoorPool')
    assets.set_metadata_tag(material,'AI_License','Project original procedural shader')
    assert assets.save_loaded_asset(material)
    path=f'{FOLDER}/{INSTANCE}'
    instance=assets.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(
        INSTANCE,FOLDER,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    editing.set_material_instance_parent(instance,material)
    editing.update_material_instance(instance)
    assets.set_metadata_tag(instance,'AI_Source','Faultline/Mansion/IndoorPool')
    assets.set_metadata_tag(instance,'AI_License','Project original procedural shader')
    assert assets.save_loaded_asset(instance)
    return instance
