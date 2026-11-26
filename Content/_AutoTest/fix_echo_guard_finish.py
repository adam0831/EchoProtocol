"""Restore depth-writing shading while keeping the source atlas and hair mask."""
import json
from pathlib import Path
import re
import runpy
import traceback
import unreal

root=Path(unreal.Paths.project_dir())
lib=unreal.EditorAssetLibrary
edit=unreal.MaterialEditingLibrary
source=runpy.run_path(str(root/'Content/_AutoTest/set_echo_guard.py'))
key=source['MODEL_FOLDER']

try:
    exports=[lib.load_asset(path) for path in lib.list_assets(key,recursive=True,include_folder=False)]
    mesh=next(item for item in exports if isinstance(item,unreal.SkeletalMesh))
    atlas=next(item for item in exports if isinstance(item,unreal.Texture2D))
    materials=list(mesh.get_editor_property('materials'))
    assert len(materials)==1
    package=f'{key}/M_EstateGuardMasked'
    material=lib.load_asset(package) if lib.does_asset_exist(package) else None
    if not material:
        factory=unreal.MaterialFactoryNew()
        material=unreal.AssetToolsHelpers.get_asset_tools().create_asset(package.rsplit('/',1)[1],key,unreal.Material,factory)
        material.set_editor_property('blend_mode',unreal.BlendMode.BLEND_MASKED)
        material.set_editor_property('two_sided',True)
        material.set_editor_property('opacity_mask_clip_value',.36)
        color=edit.create_material_expression(material,unreal.MaterialExpressionTextureSampleParameter2D,-440,0)
        color.set_editor_property('parameter_name','SourceAtlas')
        color.set_editor_property('texture',atlas)
        assert edit.connect_material_property(color,'RGB',unreal.MaterialProperty.MP_BASE_COLOR)
        assert edit.connect_material_property(color,'A',unreal.MaterialProperty.MP_OPACITY_MASK)
        rough=edit.create_material_expression(material,unreal.MaterialExpressionScalarParameter,-440,350)
        rough.set_editor_property('parameter_name','UniformRoughness')
        rough.set_editor_property('default_value',.68)
        assert edit.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
        edit.recompile_material(material)
        for name,value in (('AI_Source',source['SOURCE']),('AI_License',source['LICENSE']),('AI_Creator',source['AUTHOR']),
                           ('AI_Desc','宅邸警衛原始貼圖，修正皮膚透明排序')):
            lib.set_metadata_tag(material,name,value)
        assert lib.save_loaded_asset(material,False)
    slot=materials[0]
    slot.set_editor_property('material_interface',material)
    materials[0]=slot
    mesh.set_editor_property('materials',materials)
    assert mesh.get_editor_property('materials')[0].get_editor_property('material_interface')==material
    assert lib.save_loaded_asset(mesh, False)
    (root/'AI/test_runs/echo_guard_finish_install.json').write_text(json.dumps(dict(
        body=mesh.get_path_name(), material=material.get_path_name(), atlas=atlas.get_path_name(), cutout=.36,
        outline='Texture alpha selects hair and other thin edges. Visible skin and cloth write to depth.'),
        indent=2)+'\n',encoding='utf8')
    unreal.log('[EchoGuard] Saved the corrected guard face')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
