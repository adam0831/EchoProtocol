"""Create the tunable camera post-process candidate. No camera is modified."""
import unreal

folder = "/Game/Assets/Surfaces"
library = unreal.EditorAssetLibrary
editing = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()


def asset(name, asset_class, factory):
    path = folder + "/" + name
    return (library.load_asset(path) if library.does_asset_exist(path)
            else tools.create_asset(name, folder, asset_class, factory()))


material = asset("M_PP_Bodycam", unreal.Material, unreal.MaterialFactoryNew)
material.set_editor_property("material_domain", unreal.MaterialDomain.MD_POST_PROCESS)
material.set_editor_property("blendable_location", unreal.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
editing.delete_all_material_expressions(material)
effect = editing.create_material_expression(material, unreal.MaterialExpressionCustom, 200, 0)
effect.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
scene = editing.create_material_expression(material, unreal.MaterialExpressionSceneTexture, -600, 0)
scene.set_editor_property("scene_texture_id", unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0)

parameters = {
    "Barrel": 0.065, "EdgeAberration": 0.0014, "Vignette": 0.19,
    "Noise": 0.012, "NoiseRate": 30.0, "Sharpen": 0.10, "Softness": 0.23,
    "EdgeStart": 0.50,
}
names = ["SceneDependency", *parameters]
inputs = []
for name in names:
    entry = unreal.CustomInput()
    entry.set_editor_property("input_name", name)
    inputs.append(entry)
effect.set_editor_property("inputs", inputs)
assert editing.connect_material_expressions(scene, "Color", effect, "SceneDependency")
for index, (name, value) in enumerate(parameters.items(), 1):
    node = editing.create_material_expression(material, unreal.MaterialExpressionScalarParameter, -600, 140*index)
    node.set_editor_property("parameter_name", name)
    node.set_editor_property("default_value", value)
    assert editing.connect_material_expressions(node, "", effect, name)

effect.set_editor_property("code", """
float2 p = GetViewportUV(Parameters) * 2.0 - 1.0;
float r2 = dot(p, p);
float2 viewportUV = saturate(0.5 + 0.5 * p * (1.0 + Barrel * r2) / (1.0 + 2.0 * abs(Barrel)));
float edge = smoothstep(EdgeStart, 1.41, sqrt(r2));
float2 d = p * (edge * EdgeAberration);
float2 uv = ViewportUVToSceneTextureUV(viewportUV, 14);
float2 dx = ddx(uv);
float2 dy = ddy(uv);
float3 center = SceneTextureLookup(uv, 14, false).rgb;
float3 plus = SceneTextureLookup(ViewportUVToSceneTextureUV(saturate(viewportUV + d), 14), 14, false).rgb;
float3 minus = SceneTextureLookup(ViewportUVToSceneTextureUV(saturate(viewportUV - d), 14), 14, false).rgb;
float3 neighbor = 0.5 * (SceneTextureLookup(uv + dx, 14, false).rgb + SceneTextureLookup(uv + dy, 14, false).rgb);
float3 color = float3(plus.r, center.g, minus.b) + (neighbor - center) * (Softness - Sharpen);
float frame = floor(View.GameTime * NoiseRate);
float grain = frac(52.9829189 * frac(dot(Parameters.SvPosition.xy + frame * 17.0, float2(0.06711056, 0.00583715)))) - 0.5;
return saturate(color * (1.0 - Vignette * edge) + grain * Noise * lerp(1.85, 0.55, saturate(dot(center, float3(0.2126,0.7152,0.0722)))));
""")
assert editing.connect_material_property(effect, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
editing.recompile_material(material)
assert library.save_loaded_asset(material, only_if_is_dirty=False)
instance = asset("MI_PP_Bodycam", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew)
editing.set_material_instance_parent(instance, material)
editing.update_material_instance(instance)
assert library.save_loaded_asset(instance, only_if_is_dirty=False)
unreal.log("[ShopVerify] Built Bodycam post-process candidate")

