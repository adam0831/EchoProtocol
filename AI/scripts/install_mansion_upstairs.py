"""Approved Option C structure, native provider stairs and native CC0 furnishings."""
import json,math,re,runpy,traceback
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir());SOURCE=ROOT/'SourceArt/MansionUpstairs'
STAGE=re.search(r'-UpperStage=(\w+)',unreal.SystemLibrary.get_command_line())[1]
LIB=unreal.EditorAssetLibrary;SCENE=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
TOOLS=unreal.AssetToolsHelpers.get_asset_tools(); V=unreal.Vector
TARGET='/Game/EchoProtocol/Mansion/Upstairs'
manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
FINISHES=dict(Oak='/Game/Assets/PolyHaven/MansionFinishes/BedroomOak/MI_MansionBedroomOak',
 Plaster='/Game/Assets/PolyHaven/MansionGallery/Finishes/MI_GalleryWalls',
 Concrete='/Game/Assets/PolyHaven/Commercial/concrete_wall_008/MI_concrete_wall_008',
 Metal='/Game/Assets/PolyHaven/MansionFinishes/Pilot/metal_plate_02/MI_PilotMetal')
records=[]
def spawn(mesh,label,at=(0,0,0),yaw=0,tag='UpperStructure'):
    a=SCENE.spawn_actor_from_class(unreal.StaticMeshActor,V(*at),unreal.Rotator(yaw=yaw))
    a.set_actor_label(label);a.set_folder_path('Mansion/Upstairs');a.tags=[tag]
    a.static_mesh_component.set_static_mesh(mesh);a.static_mesh_component.set_collision_profile_name('BlockAll')
    return a
def imported(row):
    name=row['name'];task=unreal.AssetImportTask();task.filename=str(SOURCE/(name+'.fbx'))
    task.destination_path=TARGET;task.destination_name=name;task.replace_existing=True;task.automated=True;task.save=False
    opts=unreal.FbxImportUI();opts.automated_import_should_detect_type=False;opts.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH
    opts.import_mesh=True;opts.import_materials=False;opts.import_textures=False
    opts.static_mesh_import_data.combine_meshes=True;opts.static_mesh_import_data.generate_lightmap_u_vs=False;opts.static_mesh_import_data.auto_generate_collision=False
    task.options=opts;TOOLS.import_asset_tasks([task]);mesh=LIB.load_asset(TARGET+'/'+name)
    assert mesh and mesh.get_num_triangles(0)>12
    body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)
    for i,slot in enumerate(mesh.get_editor_property('static_materials')):
        key=str(slot.material_slot_name);material=LIB.load_asset(FINISHES[key]);assert material,FINISHES[key];mesh.set_material(i,material)
    LIB.set_metadata_tag(mesh,'AI_Source','Faultline/MansionUpstairs');LIB.set_metadata_tag(mesh,'AI_License','Project original')
    LIB.set_metadata_tag(mesh,'AI_Desc','Approved Option C fitted solid structure; bevelled edges, metre UVs, native scale, Poly Haven scans')
    LIB.save_loaded_asset(mesh);return mesh
def clear(tag):
    for a in SCENE.get_all_level_actors():
        if a.actor_has_tag(tag):SCENE.destroy_actor(a)
def access():
    clear('UpperAccess')
    for a in SCENE.get_all_level_actors():
        if isinstance(a,unreal.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name()=='SM_Mansion_FrontHallCeiling':SCENE.destroy_actor(a)
    for row in json.loads((SOURCE/'structure.json').read_text(encoding='utf-8')):
        if row['name'] in ('SM_Mansion_UpperBridge','SM_Mansion_UpperGuards','SM_Mansion_UpperCoping'):
            a=spawn(imported(row),row['name'],tag='UpperAccess')
            if row['name']=='SM_Mansion_UpperBridge':a.static_mesh_component.set_material(0,LIB.load_asset(FINISHES['Oak']))
    geometry=json.loads((ROOT/'SourceArt/MansionPilot/geometry.json').read_text(encoding='utf-8'))
    for row in geometry:
        if not row['name'].startswith('SM_Pilot_Upper_'):continue
        asset=next(r for r in manifest if r['id']==row['name']);mesh=LIB.load_asset(asset['path']);assert mesh
        x,y,z=row['origin_cm'];spawn(mesh,'Grand stair '+row['name'],(1200+y,1250-x,z),270,'UpperAccess')
    # Reuse the existing shared gallery slab as the upper walking surface, without a duplicate layer.
    for a in SCENE.get_all_level_actors():
        if isinstance(a,unreal.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name()=='SM_Mansion_GuestGalleryCeiling':
            a.static_mesh_component.set_material(0,LIB.load_asset(FINISHES['Oak']))
def rooms():
    clear('UpperStructure');clear('UpperWindow');clear('UpperFrame')
    for row in json.loads((SOURCE/'structure.json').read_text(encoding='utf-8')):
        if row['name'] not in ('SM_Mansion_UpperBridge','SM_Mansion_UpperGuards','SM_Mansion_UpperCoping'):
            a=spawn(imported(row),row['name'])
            if row['name']=='SM_Mansion_UpperCeiling':a.static_mesh_component.set_material(1,LIB.load_asset('/Game/Assets/PolyHaven/MansionGallery/Finishes/MI_GalleryCeiling'))
    source=next(r for r in manifest if r['id']=='modular_urban_apartments_facade/window_centered_large_01')
    assert 'CC0' in source['license'];path='/Game/Assets/PolyHaven/MansionUpstairs/SM_PH_UpperWindow'
    mesh=LIB.load_asset(path) if LIB.does_asset_exist(path) else LIB.duplicate_asset(source['path'],path)
    assert mesh
    mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    mesh.get_editor_property('body_setup').set_editor_property('double_sided_geometry',True)
    glass=LIB.load_asset('/Game/EchoProtocol/Mansion/Pilot/M_PilotClearGlass')
    for i in range(mesh.get_num_sections(0)):
        material=mesh.get_material(i)
        if material and 'glass' in material.get_name().lower():mesh.set_material(i,glass)
    LIB.set_metadata_tag(mesh,'AI_Source',source['source']);LIB.set_metadata_tag(mesh,'AI_License','CC0-1.0');LIB.save_loaded_asset(mesh)
    b=mesh.get_bounding_box();cx=(b.min.x+b.max.x)/2;cy=(b.min.y+b.max.y)/2
    for name,x,y,yaw in [('West gallery',0,1150,90),('Lounge east south',2400,1600,90),('Lounge east north',2400,2050,90),('Lounge north',2150,2300,0),('Stair south',1400,0,0)]:
        a=math.radians(yaw);dx=cx*math.cos(a)-cy*math.sin(a);dy=cx*math.sin(a)+cy*math.cos(a)
        spawn(mesh,name+' framed window',(x-dx,y-dy,435-b.min.z),yaw,'UpperWindow')
    frame=LIB.load_asset('/Game/Assets/PolyHaven/MansionGallery/Frames/SM_PH_GalleryFrame_140');assert frame
    for x,y in ((1410,992.5),(2100,1292.5)):spawn(frame,'Upper framed opening '+str(x),(x,y,380),0,'UpperFrame')
def furnish():
    clear('UpperFurniture');clear('UpperLight')
    # Reuse the measured native-assembly placement helper without executing the gallery installation.
    code=(ROOT/'AI/scripts/place_gallery_furniture.py').read_text(encoding='utf-8');code=code[:code.index("if STAGE!='comparison':")]
    code=code.replace("STAGE=re.search(r'-GalleryStage=(\\w+)',unreal.SystemLibrary.get_command_line())[1]","STAGE='upper'")
    env={};exec(code,env);env['TAG']='UpperFurniture';group=env['group']
    group('UpperSeatWestSouth',['modern_arm_chair_01_1k'],1967,1670,270,z=380,reason='Modern family armchair facing the conversation table from the west wall.')
    group('UpperSeatWestNorth',['modern_arm_chair_01_1k'],1967,1930,270,z=380,reason='Second modern family armchair completes the west pair.')
    group('UpperSeatSouth',['modern_arm_chair_01_1k'],2325,1670,90,z=380,reason='Armchair faces the opposite seats across the conversation table.')
    group('UpperSeatNorth',['modern_arm_chair_01_1k'],2325,1930,90,z=380,reason='Second armchair completes the family seating bay.')
    group('UpperTable',['modern_coffee_table_01_1k'],2165,1820,0,z=380,reason='Low table within the seating bay, outside the west through-route.')
    group('UpperCabinet',['modern_wooden_cabinet_body','modern_wooden_cabinet_door_l','modern_wooden_cabinet_door_r'],1943,2240,90,z=380,reason='Family storage against the west wall, clear of the window.')
    group('UpperPlant',['potted_plant_02_pot','potted_plant_02_dirt','potted_plant_02_leaves'],2325,2250,z=380,reason='Complete indoor plant beside the north window.')
    group('UpperHallCabinet',['modern_wooden_cabinet_body','modern_wooden_cabinet_door_l','modern_wooden_cabinet_door_r'],1740,1288,z=380,reason='Hall storage in a solid wall bay, clear of the stair and family-room door.')
    group('UpperHallSeat',['dining_chair_02_1k'],750,1012,z=380,edge='south',reason='Compact seat facing the upstairs passage.')
    records.extend(env['records'])
    fixture=LIB.load_asset('/Game/Assets/PolyHaven/Props/mounted_fluorescent_lights/mounted_fluorescent_lights_1k/StaticMeshes/mounted_fluorescent_lights_a')
    b=fixture.get_bounding_box()
    sites=[(x,1150,3500) for x in range(150,2400,300)]+[(x,y,3000) for x in (2030,2270) for y in (1480,1800,2130)]+[(1400,170,3000),(1400,920,3000)]
    for x,y,lumens in sites:
        spawn(fixture,'Upper fitted ceiling light',(x-(b.min.x+b.max.x)/2,y-(b.min.y+b.max.y)/2,680-b.max.z),tag='UpperLight')
        light=SCENE.spawn_actor_from_class(unreal.RectLight,V(x,y,676),unreal.Rotator(pitch=-90,yaw=90));light.tags=['UpperLight'];light.set_folder_path('Mansion/Upstairs/Lighting')
        c=light.get_component_by_class(unreal.RectLightComponent)
        for k,v in dict(mobility=unreal.ComponentMobility.MOVABLE,intensity_units=unreal.LightUnits.LUMENS,intensity=float(lumens),use_temperature=True,temperature=4000.,source_width=80.,source_height=3.,attenuation_radius=600.,cast_shadows=True).items():c.set_editor_property(k,v)
    (ROOT/'AI/upstairs_furniture_layout.json').write_text(json.dumps(records,indent=2))
def refit_lounge_support():
    rows=json.loads((SOURCE/'structure.json').read_text(encoding='utf-8'))
    for name in ('SM_Mansion_UpperLoungeSupport','SM_Mansion_UpperLoungeFoundation'):
        actor, = [a for a in SCENE.get_all_level_actors() if isinstance(a,unreal.StaticMeshActor)
                  and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name()==name]
        row=next(r for r in rows if r['name']==name)
        assert actor.static_mesh_component.static_mesh==imported(row)

try:
    {'access':access,'rooms':rooms,'furnish':furnish,'support':refit_lounge_support}[STAGE]()
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert unreal.EditorLoadingAndSavingUtils.save_map(world,'/Game/Maps/L_EchoProtocol_Mansion_Landscape')
    runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    unreal.log('[UpperInstall] Saved '+STAGE)
except Exception:unreal.log_error(traceback.format_exc())
finally:unreal.SystemLibrary.quit_editor()
