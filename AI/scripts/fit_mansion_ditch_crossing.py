"""Fit original-size outlet sections to the surveyed water-only run."""
import json
import math
from pathlib import Path
import traceback
import unreal

ROOT=Path(unreal.Paths.project_dir())
AI=ROOT/'AI'
MAP='/Game/Maps/L_EchoProtocol_Mansion_Landscape'
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEVELS=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LIB=unreal.EditorAssetLibrary
V=unreal.Vector


def place(mesh,location,rotation,label,tag):
    a=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,location,rotation)
    a.set_actor_label(label)
    a.set_folder_path('Mansion/East drainage')
    a.tags=['MansionDitchCrossing',tag]
    c=a.get_component_by_class(unreal.StaticMeshComponent)
    assert c.set_static_mesh(mesh),label
    c.set_collision_profile_name('BlockAll')
    return a


def structure_mesh(name,finish='Concrete'):
    package='/Game/EchoProtocol/Mansion/Basement'
    options=unreal.FbxImportUI()
    options.set_editor_property('import_mesh',True)
    options.set_editor_property('import_materials',False)
    options.set_editor_property('import_textures',False)
    options.set_editor_property('automated_import_should_detect_type',False)
    options.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
    options.static_mesh_import_data.set_editor_property('generate_lightmap_u_vs',False)
    options.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
    task=unreal.AssetImportTask()
    task.filename=str(ROOT/f'SourceArt/MansionBasement/{name}.fbx')
    task.destination_path=package
    task.destination_name=name
    task.options=options
    task.automated=True
    task.replace_existing=True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    mesh=LIB.load_asset(f'{package}/{name}')
    assert isinstance(mesh,unreal.StaticMesh)
    slug={'Concrete':'smooth_concrete_floor','Plaster':'white_plaster_02'}[finish]
    asset=LIB.load_asset(f'/Game/Assets/PolyHaven/MansionFinishes/Pilot/{slug}/MI_Pilot{finish}')
    assert asset
    mesh.set_material(0,asset)
    mesh.get_editor_property('body_setup').set_editor_property(
        'collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/MansionBasement')
    LIB.set_metadata_tag(mesh,'AI_License','Project original')
    LIB.set_metadata_tag(mesh,'AI_Desc','Fitted mansion approach structure at native scale')
    assert LIB.save_loaded_asset(mesh)
    return mesh


def fit():
    world=EDITOR.get_editor_world()
    assert world.get_name()==MAP.rsplit('/',1)[-1],world.get_name()
    existing=ACTORS.get_all_level_actors()
    assert len([a for a in existing if isinstance(a,unreal.Landscape)])==1
    for a in existing:
        if 'MansionDitchCrossing' in [str(t) for t in a.tags]:
            assert ACTORS.destroy_actor(a)
    bed=structure_mesh('SM_Mansion_DitchPipeBedding')
    place(bed,V(4780,2360,-390),unreal.Rotator(),'East water outlet bedding','Bedding')
    choices=json.loads((AI/'mansion_outlet_pipe_fit.json').read_text(encoding='utf-8'))
    lengths=sum(choices['parts'][key]['length_cm'] for key in choices['ordering'])
    length=math.hypot(1,.02)
    direction=V(1/length,0,.02/length)
    rotation=unreal.MathLibrary.make_rot_from_yz(direction,V(0,0,1))
    right=unreal.MathLibrary.get_right_vector(rotation)
    forward=unreal.MathLibrary.get_forward_vector(rotation)
    up=unreal.MathLibrary.get_up_vector(rotation)
    assert (right-direction).length()<.001 and up.z>.99,rotation
    centre=V(4975,2360,-385.74+17.5)
    point=centre-right*(lengths/2)
    head=point
    receipt=[]
    for i,key in enumerate(choices['ordering'],1):
        row=choices['parts'][key]
        mesh=LIB.load_asset(row['path'])
        assert mesh and LIB.get_metadata_tag(mesh,'AI_Source')==choices['source'],key
        b=mesh.get_bounding_box()
        origin=point-forward*((b.min.x+b.max.x)/2)-right*b.min.y-up*((b.min.z+b.max.z)/2)
        a=place(mesh,origin,rotation,f'East water outlet section {i}','WaterPipe')
        end=point+right*(b.max.y-b.min.y)
        receipt.append(dict(name=a.get_actor_label(),path=row['path'],start_cm=[point.x,point.y,point.z],
                            end_cm=[end.x,end.y,end.z],scale=[1,1,1]))
        point=end
    assert abs((point-head).length()-lengths)<.03
    assert LEVELS.save_current_level()
    (AI/'mansion_ditch_crossing_fit.json').write_text(
        json.dumps(dict(map=MAP,source=choices['source'],pieces=receipt,fall_percent=2,
                        bedding_top_at_4800=-389.5),indent=2)+'\n',encoding='utf-8')
    unreal.log('[MansionDitchCrossing] Saved fitted outlet')


if __name__!='mansion_approach_components':
    try:
        fit()
    except Exception:
        unreal.log_error(traceback.format_exc())
    finally:
        unreal.SystemLibrary.quit_editor()
