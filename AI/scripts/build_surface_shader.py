"""Build and tune the Poly Haven surface master and shop-street instances."""
from pathlib import Path
import runpy
import unreal

root = Path(unreal.Paths.project_dir())
base_script = runpy.run_path(str(root / "Tools/ApplyShopStreetSurfaces.py"))
library, editing = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
folder = "/Game/Assets/Surfaces"
materials = {
    "RedBrick": ("red_brick", 1.4, 0.016, 0.0),
    "GreyPlaster": ("grey_plaster", 1.0, 0.006, 0.0),
    "ConcreteFloor": ("concrete_floor", 2.08, 0.008, 1.0),
    "ConcreteTrim": ("concrete_floor", 2.08, 0.005, 0.0),
    "Asphalt02": ("asphalt_02", 3.0, 0.012, 1.0),
    "WoodPlanks": ("wood_planks", 1.5, 0.007, 0.0),
}
channels = {
    "Color": ("diff", "D", unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, None),
    "Normal": ("nor_dx", "N", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL, unreal.TextureCompressionSettings.TC_NORMALMAP),
    "ARM": ("arm", "ORM", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, unreal.TextureCompressionSettings.TC_MASKS),
    "Height": ("disp", "H", unreal.MaterialSamplerType.SAMPLERTYPE_MASKS, unreal.TextureCompressionSettings.TC_MASKS),
}
textures = {}
for slug in {row[0] for row in materials.values()}:
    textures[slug] = {}
    for name, (channel, suffix, _, compression) in channels.items():
        filename = root / f"SourceArt/PolyHaven/{slug}/{slug}_{channel}_2k.jpg"
        assert filename.is_file(), filename
        target = f"{folder}/{slug}"
        asset_name = f"T_{slug}_{suffix}"
        path = f"{target}/{asset_name}"
        if not library.does_asset_exist(path):
            task = unreal.AssetImportTask()
            task.filename = str(filename)
            task.destination_path = target
            task.destination_name = asset_name
            task.automated = True
            unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        tex = library.load_asset(path)
        assert isinstance(tex, unreal.Texture2D), path
        tex.set_editor_property("srgb", name == "Color")
        if compression is not None:
            tex.set_editor_property("compression_settings", compression)
        base_script["save"](tex, f"{slug}・{name}", slug)
        textures[slug][name] = tex

material = base_script["get_or_create"](folder, "M_Surface_Master_Candidate", unreal.Material, unreal.MaterialFactoryNew)
material.set_editor_property("used_with_nanite", True)
assert isinstance(material, unreal.Material)
editing.delete_all_material_expressions(material)


def node(kind, x, y, **values):
    result = editing.create_material_expression(material, getattr(unreal, "MaterialExpression" + kind), x, y)
    for key, value in values.items():
        result.set_editor_property(key, value)
    return result


def link(source, target, pin="", output=""):
    assert editing.connect_material_expressions(source, output, target, pin), (target.get_name(), pin, output)


def custom(names, code, x, y, output):
    pins = []
    for name in names:
        pin = unreal.CustomInput()
        pin.set_editor_property("input_name", name)
        pins.append(pin)
    return node("Custom", x, y, inputs=pins, code=code, output_type=output)


def parameter(name, default, index):
    return node("ScalarParameter", -1250, 160*index, parameter_name=name, default_value=default)


defaults = {
    "RealSizeMeters": 1.0, "UseWorldXY": 0.0, "ParallaxDepth": 0.0, "ParallaxNearCm": 70.0,
    "ParallaxFarCm": 300.0, "MacroStrength": 0.17, "MacroSizeCm": 480.0,
    "Grime": 0.24, "GrimeHeightCm": 28.0, "EdgeWear": 0.11,
    "Wetness": 0.0, "DetailStrength": 0.22, "DetailTiling": 5.0, "DetailFarCm": 210.0,
    "NormalStrength": 0.75, "RoughnessMin": 0.62,
}
params = {name: parameter(name, value, i) for i, (name, value) in enumerate(defaults.items())}
world = node("WorldPosition", -1500, -430)
local = node("TextureCoordinate", -1500, -600)
origin = node("ObjectPositionWS", -1500, -230)
radius = node("ObjectBounds", -1500, -50)
camera = node("CameraPositionWS", -1500, -810)
view = node("CameraVectorWS", -1470, -1000)
tangent = node("Transform", -1250, -1000, transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,
               transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
link(view, tangent)
uv = custom(("LocalUV", "Pos", "Size", "WorldXY"),
            "return lerp(LocalUV, Pos.xy * 0.01, WorldXY) / max(Size, 0.05);",
            -930, -570, unreal.CustomMaterialOutputType.CMOT_FLOAT2)
for pin, src in (("LocalUV", local), ("Pos", world), ("Size", params["RealSizeMeters"]), ("WorldXY", params["UseWorldXY"])):
    link(src, uv, pin)

height = node("TextureObjectParameter", -950, -340, parameter_name="HeightMap",
              texture=textures["grey_plaster"]["Height"], sampler_type=channels["Height"][2])
parallax = custom(("UV", "HeightTex", "ViewTS", "Pos", "CameraPos", "Depth", "NearCm", "FarCm"), """
float fade = 1 - smoothstep(NearCm, max(NearCm + 1.0, FarCm), distance(Pos, CameraPos));
if (Depth * fade < 0.0001) return UV;
float2 gradientX = ddx(UV), gradientY = ddy(UV);
float2 delta = ViewTS.xy / max(abs(ViewTS.z), 0.22) * (Depth * fade / 8.0);
float2 sampleUV = UV;
float previous = 1.0, depth = 0.0;
[unroll] for (int i = 0; i < 8; ++i)
{
    float surface = 1.0 - Texture2DSampleGrad(HeightTex, HeightTexSampler, sampleUV, gradientX, gradientY).r;
    float gap = surface - depth;
    if (gap <= 0.0) return lerp(sampleUV, sampleUV + delta, saturate(-gap / max(previous - gap, 0.001)));
    previous = gap;
    sampleUV -= delta;
    depth += 0.125;
}
return sampleUV;
""", -640, -570, unreal.CustomMaterialOutputType.CMOT_FLOAT2)
for pin, src in (("UV", uv), ("HeightTex", height), ("ViewTS", tangent), ("Pos", world), ("CameraPos", camera),
                 ("Depth", params["ParallaxDepth"]), ("NearCm", params["ParallaxNearCm"]), ("FarCm", params["ParallaxFarCm"])):
    link(src, parallax, pin)
samples = {}
for i, name in enumerate(("Color", "Normal", "ARM")):
    samples[name] = node("TextureSampleParameter2D", -360, -650+i*230,
                         parameter_name=name+"Map", texture=textures["grey_plaster"][name], sampler_type=channels[name][2])
    link(parallax, samples[name])

def finish(pin_sources, code, x, y, output):
    result = custom(tuple(pin_sources), code, x, y, output)
    for name, source in pin_sources.items():
        link(source, result, name, "RGB" if name == "ArmData" else "")
    return result

macro = finish({"Pos": world, "Size": params["MacroSizeCm"]}, """
float3 p = Pos / max(Size, 1.0);
return sin(dot(p,float3(1.2,2.1,1.5))) * cos(dot(p,float3(-0.8,1.7,0.9)));
""", -310, 290, unreal.CustomMaterialOutputType.CMOT_FLOAT1)
base = finish({"Color": samples["Color"], "ArmData": samples["ARM"], "Macro": macro, "Pos": world,
               "Center": origin, "Extent": radius, "Amount": params["MacroStrength"], "Grime": params["Grime"],
               "HeightCm": params["GrimeHeightCm"], "Wear": params["EdgeWear"], "Wet": params["Wetness"]}, """
float atBase = 1 - smoothstep(0, max(HeightCm, 1.0), Pos.z - (Center.z - Extent.z * 0.5));
float dirt = saturate(Grime * (0.65 * atBase + (1.0 - ArmData.r)) * (0.8 + Macro * 0.2));
float wear = Wear * smoothstep(0.65, 1.0, ArmData.r) * (1 - atBase);
float wet = Wet * smoothstep(0.04, 0.65, Macro);
return saturate(Color * (1.0 + Macro * Amount - dirt - 0.27 * wet) + Color * wear);
""", 190, -640, unreal.CustomMaterialOutputType.CMOT_FLOAT3)
rough = finish({"ArmData": samples["ARM"], "Macro": macro, "Amount": params["MacroStrength"],
                "Minimum": params["RoughnessMin"], "Wet": params["Wetness"]},
               "return lerp(max(Minimum, saturate(ArmData.g + Macro * Amount * 0.3)), 0.22, Wet * smoothstep(0.04, 0.65, Macro));",
               190, -300, unreal.CustomMaterialOutputType.CMOT_FLOAT1)
detail_uv = node("Multiply", -480, 420)
link(uv, detail_uv, "A")
link(params["DetailTiling"], detail_uv, "B")
detail = node("TextureSampleParameter2D", -220, 450, parameter_name="DetailNormalMap",
              texture=textures["concrete_floor"]["Normal"], sampler_type=channels["Normal"][2])
link(detail_uv, detail)
normal = finish({"Normal": samples["Normal"], "Detail": detail, "Pos": world, "CameraPos": camera,
                 "Strength": params["NormalStrength"], "DetailStrength": params["DetailStrength"], "FarCm": params["DetailFarCm"]},
                "float fade = 1.0 - smoothstep(FarCm * 0.5, max(FarCm, 1.0), distance(Pos, CameraPos));\n"
                "return normalize(float3(Normal.xy * Strength + Detail.xy * DetailStrength * fade, max(0.1, Normal.z)));",
                180, 40, unreal.CustomMaterialOutputType.CMOT_FLOAT3)
for src, output, prop in (
    (base, "", unreal.MaterialProperty.MP_BASE_COLOR),
    (rough, "", unreal.MaterialProperty.MP_ROUGHNESS),
    (normal, "", unreal.MaterialProperty.MP_NORMAL),
    (samples["ARM"], "R", unreal.MaterialProperty.MP_AMBIENT_OCCLUSION),
    (samples["ARM"], "B", unreal.MaterialProperty.MP_METALLIC),
):
    assert editing.connect_material_property(src, output, prop)
editing.recompile_material(material)
assert library.save_loaded_asset(material, only_if_is_dirty=False)
for name, (slug, size, depth, world_xy) in materials.items():
    instance = base_script["get_or_create"](f"{folder}/{slug}", f"MI_Surface_{name}", unreal.MaterialInstanceConstant,
                                          unreal.MaterialInstanceConstantFactoryNew)
    editing.set_material_instance_parent(instance, material)
    for key, value in textures[slug].items():
        editing.set_material_instance_texture_parameter_value(instance, key+"Map", value)
        assert editing.get_material_instance_texture_parameter_value(instance, key+"Map") == value, key
    for key, value in {"RealSizeMeters": size, "ParallaxDepth": depth, "UseWorldXY": world_xy}.items():
        editing.set_material_instance_scalar_parameter_value(instance, key, value)
        assert abs(editing.get_material_instance_scalar_parameter_value(instance, key) - value) < 0.0001, key
    editing.update_material_instance(instance)
    base_script["save"](instance, f"{slug}・Bodycam 表面", slug)
runpy.run_path(str(root / "AI/export_asset_manifest.py"), run_name="__main__")
unreal.log("[ShopVerify] Built Poly Haven surface master and six candidate instances")
