"""Fit the sourced furnishings and practical light fixtures in the mansion study."""

import json
import math
from pathlib import Path
import re
import runpy
import shutil
import traceback

import unreal


ROOT=Path(unreal.Paths.project_dir())
STAGE=re.search(r'-GalleryStage=(\w+)',unreal.SystemLibrary.get_command_line())[1]
LIB=unreal.EditorAssetLibrary
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
TOOLS=unreal.AssetToolsHelpers.get_asset_tools()
STATIC=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
WORLD=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
V=unreal.Vector
SOURCE=ROOT/'SourceArt/PolyHaven/MansionStudy'
MANIFEST=ROOT/'AI/export_asset_manifest.py'
RECORD=ROOT/'AI/study_furnishings.json'


def import_asset(key):
    source=next(row for row in json.loads((SOURCE/'sources.json').read_text(encoding='utf-8-sig')) if row['key']==key)
    assert source['license']=='CC0-1.0' and source['url']==f'https://polyhaven.com/a/{key}'
    folder=f'/Game/Assets/PolyHaven/Props/{key}'
    if not LIB.list_assets(folder,recursive=True):
        task=unreal.AssetImportTask()
        task.filename=str(SOURCE/source['filename'])
        task.destination_path=folder
        task.automated=True
        task.save=True
        TOOLS.import_asset_tasks([task])
    meshes=[]
    for path in LIB.list_assets(folder,recursive=True):
        asset=LIB.load_asset(path)
        if not isinstance(asset,(unreal.StaticMesh,unreal.MaterialInterface,unreal.Texture)):
            continue
        LIB.set_metadata_tag(asset,'AI_Source',source['url'])
        LIB.set_metadata_tag(asset,'AI_License',source['license'])
        LIB.set_metadata_tag(asset,'AI_Desc',f'{key} by {source["credit"]}; original 2K provider scan')
        assert LIB.save_loaded_asset(asset)
        if isinstance(asset,unreal.StaticMesh):meshes.append(asset)
    if key=='binder_notebook':
        meshes=[mesh for mesh in meshes if 'closed' not in mesh.get_name().lower()]
    mesh,=meshes
    return mesh


def existing_mesh(key):
    rows=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
    row,=[entry for entry in rows if entry['id']==key and '/PolyHaven/Props/' in entry['path']
          and 'CC0' in entry['license']]
    return LIB.load_asset(row['path'])


def install_mesh(mesh,name,x,y,z,yaw,kind):
    """Place at a chosen footprint center and align with a real floor, table or ceiling."""
    assert isinstance(mesh,unreal.StaticMesh) and mesh.get_num_triangles(0)>12,name
    if not STATIC.get_simple_collision_count(mesh):
        body=mesh.get_editor_property('body_setup')
        flag=unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
        if body.get_editor_property('collision_trace_flag')!=flag:
            relative=Path(mesh.get_path_name().split('.')[0].replace('/Game/','Content/')+'.uasset')
            backup=ROOT/'AI/backups/mansion-study-furnishings'/relative
            if not backup.exists():
                backup.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(ROOT/relative,backup)
            body.set_editor_property('collision_trace_flag',flag)
            assert LIB.save_loaded_asset(mesh)
    bounds=mesh.get_bounding_box()
    rotation=unreal.Rotator(yaw=yaw)
    center=(bounds.min+bounds.max)*.5
    angle=math.radians(yaw)
    center_x=center.x*math.cos(angle)-center.y*math.sin(angle)
    center_y=center.x*math.sin(angle)+center.y*math.cos(angle)
    anchor=bounds.max.z if kind=='ceiling' else bounds.min.z
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x-center_x,y-center_y,z-anchor),rotation)
    actor.set_actor_label(name)
    actor.set_folder_path('Mansion/Study/Furnishings')
    actor.tags=['MansionStudyItem','MansionStudyItem'+kind.title(),name.replace(' ','_')]
    component=actor.static_mesh_component
    assert component.set_static_mesh(mesh)
    component.set_collision_profile_name('BlockAll')
    origin,extent=actor.get_actor_bounds(False)
    lo,hi=origin-extent,origin+extent
    return actor,dict(name=name,path=mesh.get_path_name(),kind=kind,z=z,center=[x,y],
                      minimum=[lo.x,lo.y,lo.z],maximum=[hi.x,hi.y,hi.z])


def clear(kind):
    for actor in ACTORS.get_all_level_actors():
        if actor.actor_has_tag('MansionStudyItem'+kind.title()):assert ACTORS.destroy_actor(actor)


def furniture():
    clear('floor')
    table=import_asset('wooden_table_02')
    supports=[
        install_mesh(table,'Study writing table',215,180,0,0,'floor'),
        install_mesh(existing_mesh('dining_chair_02_1k'),'Study writing chair',215,279,0,180,'floor'),
        install_mesh(existing_mesh('modern_arm_chair_01_1k'),'Study reading chair',115,530,0,-90,'floor'),
        install_mesh(existing_mesh('modern_coffee_table_01_1k'),'Study reading table',230,552,0,0,'floor'),
    ]
    return [record for _,record in supports]


def detail():
    clear('desk')
    mesh=import_asset('binder_notebook')
    desk,=[actor for actor in ACTORS.get_all_level_actors() if actor.actor_has_tag('Study_writing_table')]
    x,y=228,181
    hit=unreal.SystemLibrary.line_trace_single_by_profile(WORLD,V(x,y,90),V(x,y,65),'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
    assert hit and hit.to_tuple()[9]==desk,'Missing writing surface'
    _,record=install_mesh(mesh,'Study open notebook',x,y,hit.to_tuple()[5].z,10,'desk')
    return [record]


def lighting():
    clear('ceiling')
    clear('light')
    mesh=import_asset('modern_ceiling_lamp_01')
    rows=[]
    for index,(x,y) in enumerate(((215,220),(365,505)),1):
        _,record=install_mesh(mesh,f'Study pendant {index}',x,y,355,0,'ceiling')
        z=record['minimum'][2]-1
        light=ACTORS.spawn_actor_from_class(unreal.RectLight,V(x,y,z),unreal.Rotator(pitch=-90,yaw=90))
        light.set_actor_label(f'Study pendant bulb {index}')
        light.set_folder_path('Mansion/Study/Furnishings')
        light.tags=['MansionStudyItemLight']
        component=light.get_component_by_class(unreal.RectLightComponent)
        for name,value in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity_units=unreal.LightUnits.LUMENS,
                               intensity=5600.,use_temperature=True,temperature=3900.,source_width=30.,source_height=30.,
                               attenuation_radius=650.,cast_shadows=True).items():
            component.set_editor_property(name,value)
        rows.append(dict(record,light_location=[x,y,z],lumens=5600,kelvin=3900))
    return rows


try:
    sections={'studyfurniture':('furniture',furniture),'studydetails':('details',detail),'studylight':('lighting',lighting)}
    key,place=sections[STAGE]
    record=json.loads(RECORD.read_text(encoding='utf-8')) if RECORD.exists() else {}
    record[key]=place()
    assert unreal.EditorLoadingAndSavingUtils.save_map(WORLD,'/Game/Maps/L_EchoProtocol_Mansion_Landscape')
    RECORD.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    runpy.run_path(str(MANIFEST),run_name='__main__')
    unreal.log(f'[MansionGallery] Saved {STAGE}')
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
