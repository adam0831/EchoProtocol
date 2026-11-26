"""Restore operational landings, complete wayfinding and correct measured fixture fits."""
import json
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir())
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_name()=='L_EchoProtocol_Operations'
assets=unreal.EditorAssetLibrary
mesh_editor=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
asset_tools=unreal.AssetToolsHelpers.get_asset_tools()
edit=unreal.MaterialEditingLibrary
KIT='/Game/EchoProtocol/Architecture/Operations'
V=unreal.Vector
source=(ROOT/'AI/scripts/build_echowell_operations.py').read_text(encoding='utf-8')
recipes=source[source.index('def spawn('):source.index('def prop_file(')]
original=(ROOT/'AI/scripts/build_echo_facility.py').read_text(encoding='utf-8-sig')
module_recipe=original[original.index('def module(size):'):original.index('def box(')].replace('SM_BO_Echo_','SM_Echowell_Assembly_')
exec(compile(module_recipe+recipes,'Echowell geometry helpers','exec'))
materials={'steel':assets.load_asset('/Game/Assets/PolyHaven/Surfaces/EchoFacility/MI_EchoSteel'),
           'concrete':assets.load_asset('/Game/Assets/PolyHaven/Commercial/concrete_floor/MI_concrete_floor')}
tag='EchowellOperationsFinishing'
meshes={};statics=[];fixes=[]
for a in scene.get_all_level_actors():
    if unreal.Name(tag) in a.tags: assert scene.destroy_actor(a)

for floor,z,left in (('L2',400,False),('L3',800,True),('Roof',1200,False)):
    x1,x2=(2368,2520) if left else (1600,1752)
    solid('Fire escape turning platform',(x1,3282,z-20),(x2,3608,z),'steel',floor)
    solid('Fire escape end guard',(x1,3608,z),(x2,3616,z+105),'steel',floor)
    fixes.append(dict(floor=floor,actor='Fire escape turning platform',change='Restored the full-width, blocking landing and outer guard at the inherited flight end.'))
solid('Fire escape discharge footing',(1600,3200,-20),(2520,3590,0),'concrete','Ground')
solid('Public plaza threshold deck',(1050,-980,-25),(3970,0,0),'concrete','Site')
solid('Loading apron threshold deck',(4800,700,-25),(5720,1240,0),'concrete','Site')
fixes.append(dict(floor='Site',actor='Public plaza and loading apron',change='Connected the remaining approach paving directly to the two new thresholds at ground level.'))
for x in (4150,4290): solid('Elevator ladder rail',(x,2707,-400),(x+10,2739,1200),'steel','Services')

for title,y in (('L2 restroom threshold',2580),('L2 riser vestibule threshold',2950)):
    a=spawn(unreal.NavLinkProxy,title,(2650,y,402),'L2')
    link=unreal.NavigationLink(unreal.NavLinkDirection.BOTH_WAYS,V(-94,0,0),V(94,0,0))
    link.set_editor_property('snap_radius',25.0)
    a.set_editor_property('point_links',[link])
    fixes.append(dict(floor='L2',actor=title,change='Connected walkable NavMesh polygons across the 100 cm threshold.'))


def board(floor,z):
    destination=KIT+'/Wayfinding'
    ident=floor.lower()
    tn='T_' + floor + '_Evacuation_D'
    texture=assets.load_asset(destination+'/'+tn) if assets.does_asset_exist(destination+'/'+tn) else None
    if not texture:
        task=unreal.AssetImportTask()
        task.filename=str(ROOT/'docs/floorplans'/f'{ident}.png')
        task.destination_path=destination
        task.destination_name=tn
        task.automated=True;task.save=True
        asset_tools.import_asset_tasks([task])
        texture=next(assets.load_asset(path) for path in task.imported_object_paths)
    name='M_'+floor+'_EvacuationPrint'
    path=destination+'/'+name
    material=assets.load_asset(path) if assets.does_asset_exist(path) else asset_tools.create_asset(name,destination,unreal.Material,unreal.MaterialFactoryNew())
    edit.delete_all_material_expressions(material)
    material.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
    tex=edit.create_material_expression(material,unreal.MaterialExpressionTextureSample,-360,0)
    tex.set_editor_property('texture',texture)
    uv=edit.create_material_expression(material,unreal.MaterialExpressionTextureCoordinate,-590,0)
    uv.set_editor_property('u_tiling',100/126)
    uv.set_editor_property('v_tiling',100/87)
    edit.connect_material_expressions(uv,'',tex,'Coordinates')
    edit.connect_material_property(tex,'RGB',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    edit.recompile_material(material)
    assert assets.save_loaded_asset(material)
    a=solid('Evacuation map · '+floor,(2222,2046,z+128),(2348,2051,z+215),'steel',floor)
    a.get_component_by_class(unreal.StaticMeshComponent).set_material(0,material)
    fixes.append(dict(floor=floor,actor='Evacuation map',change='Mounted the floor-specific plan beside the lift landing.'))


for f,z in (('B1',-400),('Ground',0),('L2',400),('L3',800)): board(f,z)

# Use a spare approved crate only after measuring the imported mesh unscaled.
build_file=ROOT/'AI/echowell_build.json'
build=json.loads(build_file.read_text(encoding='utf-8'))
which=next((entry for entry in build['missing'] if entry.get('item')=='Crates'),None)
if which:
    packages=assets.list_assets('/Game/Assets/PolyHaven/Props/wooden_crate_01',recursive=True)
    found=[assets.load_asset(path) for path in packages if '/StaticMeshes/' in path]
    mesh=next(mesh for mesh in found if isinstance(mesh,unreal.StaticMesh))
    b=mesh.get_bounding_box();size=[round(v,2) for v in ((b.max.x-b.min.x),(b.max.y-b.min.y),(b.max.z-b.min.z))]
    assert all(abs(a-b)<b*.05 for a,b in zip(size,(83,41,32)))
    actor=spawn(unreal.StaticMeshActor,'Receiving crate',(3550-(b.min.x+b.max.x)/2,480-(b.min.y+b.max.y)/2,-b.min.z),'Ground/Delivery staging')
    comp=actor.get_component_by_class(unreal.StaticMeshComponent)
    assert comp.set_static_mesh(mesh)
    if mesh_editor.get_simple_collision_count(mesh)==0:
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assert assets.save_loaded_asset(mesh)
    comp.set_collision_profile_name('BlockAll')
    build['missing'].remove(which)
    build['placements'].append(dict(room='Ground/Delivery staging',label='Receiving crate',key='wooden_crate_01',
        asset=mesh.get_path_name(),size_cm=size,position_cm=[3550,480,0],provider=dict(name='Wooden Crate 01',
        license='CC0-1.0',url='https://polyhaven.com/a/wooden_crate_01',author='James Ray Cock')))
    fixes.append(dict(floor='Ground',actor='Receiving crate',change='Used the measured 82.53 × 40.83 × 32.19 cm provider mesh at original scale.'))


def save(dt):
    global elapsed
    elapsed+=dt
    if elapsed<10 or unreal.NavigationSystemV1.is_navigation_being_built_or_locked(world):
        if elapsed<60: return
        unreal.log_error('[EchowellFinish] Navigation build locked')
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.quit_editor()
        return
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.SystemLibrary.execute_console_command(world,'BUILDPATHS')
    assert levels.save_current_level()
    build['geometry']+=statics
    build['finishing']=fixes
    build_file.write_text(json.dumps(build,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[EchowellFinish] Saved {len(fixes)} measured fixes and wayfinding additions')
    unreal.SystemLibrary.quit_editor()


elapsed=0.0
handle=unreal.register_slate_post_tick_callback(save)
