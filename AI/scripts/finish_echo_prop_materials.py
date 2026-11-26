"""Replace Interchange fallback inputs with the imported Poly Haven PBR maps."""
import json
from pathlib import Path
import runpy
import unreal

root = Path(unreal.Paths.project_dir())
lib = unreal.EditorAssetLibrary
edit = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = editor.get_editor_world()
assert world.get_name() == "L_EchoProtocol_Facility"


def node(material, kind, location, **properties):
    expression = edit.create_material_expression(material, getattr(unreal, "MaterialExpression"+kind), *location)
    for name,value in properties.items():
        expression.set_editor_property(name,value)
    return expression


def material_at(folder, name):
    path = f"{folder}/{name}"
    return lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(
        name,folder,unreal.Material,unreal.MaterialFactoryNew())


def material_for(original):
    textures = [edit.get_material_instance_texture_parameter_value(original, key)
                for key in edit.get_texture_parameter_names(original)]
    textures = [t for t in textures if t and t.get_path_name().startswith("/Game/Assets/PolyHaven/")]
    path = original.get_path_name()
    folder = path.rsplit("/",1)[0]
    material = material_at(folder, "M_Echo_" + original.get_name())
    edit.delete_all_material_expressions(material)
    if "glass" in original.get_name() and "fluorescent" not in original.get_name():
        material.set_editor_property("blend_mode",unreal.BlendMode.BLEND_TRANSLUCENT)
    for texture in textures:
        name = texture.get_name().lower()
        if "_diff" in name or "basecolor" in name:
            kind, connections = "COLOR", (("RGB","BASE_COLOR"),)
        elif "_nor" in name or "normal" in name:
            kind, connections = "NORMAL", (("RGB","NORMAL"),)
        elif "_metal" in name and "rough" in name:
            kind, connections = "LINEAR_COLOR", (("G","ROUGHNESS"),("B","METALLIC"))
        elif "emission" in name:
            kind, connections = "COLOR", (("RGB","EMISSIVE_COLOR"),)
        else:
            continue
        sample = node(material,"TextureSample",(-450,-240+260*textures.index(texture)),texture=texture,
                      sampler_type=getattr(unreal.MaterialSamplerType,"SAMPLERTYPE_"+kind))
        for channel, shader_property in connections:
            assert edit.connect_material_property(sample,channel,getattr(unreal.MaterialProperty,"MP_"+shader_property))
    if material.get_editor_property("blend_mode") == unreal.BlendMode.BLEND_TRANSLUCENT:
        opacity = node(material,"Constant",(-200,600),r=.25)
        assert edit.connect_material_property(opacity,"",unreal.MaterialProperty.MP_OPACITY)
    edit.recompile_material(material)
    assert lib.save_loaded_asset(material)
    return material


master_path = "/Game/EchoProtocol/Architecture/Materials/M_Surface_Master"
master = lib.load_asset(master_path) if lib.does_asset_exist(master_path) else lib.duplicate_asset(
    "/Game/Assets/Surfaces/M_Surface_Master", master_path)
master.set_editor_property("used_with_skeletal_mesh", True)
master.set_editor_property("used_with_nanite", True)
assert lib.save_loaded_asset(master, only_if_is_dirty=False)
for name, category in (("MI_EchoSteel","EchoFacility"),("MI_EchoConcrete","EchoFacility"),
                       ("MI_EchoFabric","EchoFacility"),("MI_GreyPlaster","GreyPlaster"),("MI_Asphalt02","Asphalt02")):
    original_surface = lib.load_asset("/Game/Assets/Surfaces/"+category+"/"+name)
    surface = lib.load_asset("/Game/Assets/PolyHaven/Surfaces/EchoFacility/"+name)
    edit.set_material_instance_parent(surface,master)
    for parameter in edit.get_texture_parameter_names(original_surface):
        original_texture = edit.get_material_instance_texture_parameter_value(original_surface,parameter)
        origin = lib.get_metadata_tag(original_texture,"AI_Source").rsplit("/",1)[-1]
        texture = lib.load_asset("/Game/Assets/PolyHaven/Surfaces/"+origin+"/"+original_texture.get_name())
        assert texture, (name,parameter)
        edit.set_material_instance_texture_parameter_value(surface,parameter,texture)
    for parameter in edit.get_scalar_parameter_names(original_surface):
        edit.set_material_instance_scalar_parameter_value(surface,parameter,
            edit.get_material_instance_scalar_parameter_value(original_surface,parameter))
    edit.update_material_instance(surface)
    assert lib.save_loaded_asset(surface,only_if_is_dirty=False)
for package in lib.list_assets("/Game/Assets/PolyHaven/Props", recursive=True):
    existing = lib.load_asset(package)
    if not isinstance(existing,unreal.Material) or not existing.get_name().startswith("M_Echo_"):
        continue
    source_name = existing.get_name()[len("M_Echo_"):]
    source = lib.load_asset(package.rsplit("/",1)[0] + "/" + source_name)
    assert isinstance(source, unreal.MaterialInstance), source_name
    material_for(source)
replaced = {}
for actor in actors.get_all_level_actors():
    if actor.get_editor_property("hidden"):
        continue
    comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    if comp:
        for index in range(comp.get_num_materials()):
            original = comp.get_material(index)
            if isinstance(original,unreal.MaterialInstance) and original.get_path_name().startswith("/Game/Assets/PolyHaven/Props/"):
                key = original.get_path_name()
                if key not in replaced:
                    replaced[key] = material_for(original)
                comp.set_material(index,replaced[key])
                comp.set_editor_property("disallow_nanite", True)

# Retain the HDRI background; use the approved texture and leave the engine sky geometry flagged.
folder = "/Game/Assets/PolyHaven/Surfaces/urban_courtyard_02"
old = "/Game/Assets/Surfaces/urban_courtyard_02/T_UrbanCourtyard02_HDR"
sky_texture = lib.load_asset(folder+"/T_UrbanCourtyard02_HDR")
if not sky_texture:
    sky_texture = lib.duplicate_asset(old,folder+"/T_UrbanCourtyard02_HDR")
assert sky_texture and lib.save_loaded_asset(sky_texture, only_if_is_dirty=False)
sky = material_at(folder,"M_EchoSky")
edit.delete_all_material_expressions(sky)
sky.set_editor_property("shading_model",unreal.MaterialShadingModel.MSM_UNLIT)
sky.set_editor_property("two_sided",True)
sky.set_editor_property("is_sky",True)
ray = node(sky,"CameraVectorWS",(-540,0))
reverse = node(sky,"Multiply",(-360,0),const_b=-1.0)
cube = node(sky,"TextureSample",(-180,0),texture=sky_texture,
            sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
assert edit.connect_material_expressions(ray,"",reverse,"A")
assert edit.connect_material_expressions(reverse,"",cube,"UVs")
assert edit.connect_material_property(cube,"RGB",unreal.MaterialProperty.MP_EMISSIVE_COLOR)
edit.recompile_material(sky)
assert lib.save_loaded_asset(sky)
for actor in actors.get_all_level_actors():
    if actor.get_actor_label() == "Echo HDRI sky":
        actor.get_component_by_class(unreal.StaticMeshComponent).set_material(0,sky)
    if actor.get_actor_label() == "Exterior ambient light":
        actor.get_component_by_class(unreal.SkyLightComponent).set_cubemap(sky_texture)

def save(dt):
    global elapsed
    elapsed+=dt
    if elapsed<3:
        return
    unreal.unregister_slate_post_tick_callback(handle)
    assert levels.save_current_level()
    changes = root/"AI/echo_approved_asset_changes.json"
    data = json.loads(changes.read_text(encoding="utf-8"))
    data.extend(dict(actor="Imported prop material",path=path,change="Replaced Interchange defaults with connected Poly Haven PBR maps")
                for path in replaced)
    data.append(dict(actor="Echo HDRI sky",path=sky.get_path_name(),change="Rebuilt the HDRI material using the source-separated cubemap"))
    changes.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    runpy.run_path(str(root/"AI/export_asset_manifest.py"),run_name="__main__")
    runpy.run_path(str(root/"AI/scripts/audit_echo_asset_sources.py"),run_name="__main__")

elapsed=0
handle=unreal.register_slate_post_tick_callback(save)



