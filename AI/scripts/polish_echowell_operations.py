"""Correct exposure and make the installed wayfinding readable in the Operations map."""
import json
import math
from pathlib import Path
import unreal

root=Path(unreal.Paths.project_dir())
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_name()=='L_EchoProtocol_Operations'
assets=unreal.EditorAssetLibrary
asset_tools=unreal.AssetToolsHelpers.get_asset_tools()
mesh_editor=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
V=unreal.Vector
build_path=root/'AI/echowell_build.json'
build=json.loads(build_path.read_text(encoding='utf-8'))
updates=[]
carpet=assets.load_asset('/Game/Assets/PolyHaven/Commercial/dirty_carpet/MI_dirty_carpet')
assert carpet

for actor in scene.get_all_level_actors():
    name=actor.get_actor_label(); folder=str(actor.get_folder_path())
    if name.startswith('Fixture lamp'):
        c=actor.get_component_by_class(unreal.PointLightComponent)
        c.set_editor_property('intensity',190.0 if folder.endswith('/B1') else 240.0 if folder.endswith('/L3') else 210.0)
        c.set_editor_property('attenuation_radius',850.0)
        c.set_editor_property('cast_shadows',True)
    elif name=='Structural deck' and folder=='Echowell Operations/L2':
        actor.get_component_by_class(unreal.StaticMeshComponent).set_material(0,carpet)
    elif isinstance(actor,unreal.TextRenderActor) and folder.startswith('Echowell Operations/'):
        c=actor.get_component_by_class(unreal.TextRenderComponent)
        value=str(c.get_editor_property('text'))
        color=(34,128,78) if 'EXIT' in value else (199,230,217) if folder.endswith('/B1') else (24,48,62)
        c.set_text_render_color(unreal.Color(*color,255))
        if name=='Corridor direction':
            p=actor.get_actor_location();p.y=1413
            actor.set_actor_location(p,False,True)
    elif name=='Main switchboard' and isinstance(actor,unreal.TargetPoint):
        actor.set_actor_location(V(1720,370,-305),False,True)
    elif name.startswith('Modern waiting chair'):
        assert scene.destroy_actor(actor)
    elif name=='Visitor sofa' and folder=='Echowell Operations/Ground/Reception and security':
        assert scene.destroy_actor(actor)

updates.append('Reduced ceiling-fixture brightness after reviewing blown-out rooms, replaced the high-contrast floor pattern on L2, and aligned sign color and facing with the visible room side.')
build['placements']=[r for r in build['placements'] if r['key'] not in ('sofa_03','modern_arm_chair_01')]
if not any(r.get('item')=='Modern visitor sofa' for r in build['missing']):
    build['missing'].append(dict(floor='Ground',room='Reception and security',item='Modern visitor sofa',size_cm=[200,88,85],
        search='Fab or CC-BY Sketchfab contract office reception upholstered couch 200 cm',reason='Removed the documented trial sofa after the room view showed ornate residential styling.'))
key='modern_arm_chair_01'
asset_folder='/Game/Assets/PolyHaven/Props/'+key
path=root/'SourceArt/PolyHaven/Models'/key/f'{key}_1k.gltf'
if path.is_file():
    if not assets.does_directory_exist(asset_folder) or not assets.list_assets(asset_folder,recursive=True):
        task=unreal.AssetImportTask();task.filename=str(path);task.destination_path=asset_folder;task.automated=True;task.save=True
        asset_tools.import_asset_tasks([task])
    rows=[assets.load_asset(p) for p in assets.list_assets(asset_folder,recursive=True) if '/StaticMeshes/' in p]
    rows=[m for m in rows if isinstance(m,unreal.StaticMesh)]
    if len(rows)==1:
        mesh=rows[0];b=mesh.get_bounding_box()
        size=[round(b.max.x-b.min.x,2),round(b.max.y-b.min.y,2),round(b.max.z-b.min.z,2)]
        if 70<size[0]<105 and 65<size[1]<105 and 65<size[2]<115:
            if mesh_editor.get_simple_collision_count(mesh)==0:
                mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            info=dict(name='Modern Arm Chair 01',license='CC0-1.0',url='https://polyhaven.com/a/'+key,author='Vibrant Nordic')
            assets.set_metadata_tag(mesh,'AI_Source',info['url']); assets.set_metadata_tag(mesh,'AI_License',info['license'])
            assert assets.save_loaded_asset(mesh)
            yaw=-90; angle=math.radians(yaw); dx=(b.min.x+b.max.x)/2;dy=(b.min.y+b.max.y)/2
            for index,y in enumerate((735,1010),1):
                x=2930
                label=f'Modern waiting chair {index}'
                pos=V(x-dx*math.cos(angle)+dy*math.sin(angle),y-dx*math.sin(angle)-dy*math.cos(angle),-b.min.z)
                a=scene.spawn_actor_from_class(unreal.StaticMeshActor,pos,unreal.Rotator(yaw=yaw))
                a.set_actor_label(label);a.set_folder_path('Echowell Operations/Ground/Reception and security')
                c=a.get_component_by_class(unreal.StaticMeshComponent)
                c.set_static_mesh(mesh); c.set_collision_profile_name('BlockAll')
                build['placements'].append(dict(room='Ground/Reception and security',label=label,key=key,asset=mesh.get_path_name(),
                    size_cm=size,position_cm=[x,y,0],provider=info))
            updates.append(f'Installed two original-scale commercial waiting seats with measured bounds {size} cm.')
        else:
            updates.append(f'Waiting chair candidate rejected due to measured bounds {size} cm.')


def finish(dt):
    global elapsed
    elapsed+=dt
    if elapsed<12 or unreal.NavigationSystemV1.is_navigation_being_built_or_locked(world):
        if elapsed<60:return
        unreal.log_error('[EchowellPolish] Navigation did not finish loading')
        unreal.unregister_slate_post_tick_callback(handle);unreal.SystemLibrary.quit_editor();return
    unreal.unregister_slate_post_tick_callback(handle)
    unreal.SystemLibrary.execute_console_command(world,'BUILDPATHS')
    nav=next(a for a in scene.get_all_level_actors() if isinstance(a,unreal.RecastNavMesh))
    for x,y in ((2770,1910),(2770,2300),(2770,2580),(2560,2580),(2220,2580),(2770,2950),(2560,2950),(2220,2950)):
        point=V(x,y,410)
        snapped=unreal.NavigationSystemV1.project_point_to_navigation(world,point,nav,None,V(68,68,70))
        path=unreal.NavigationSystemV1.find_path_to_location_synchronously(world,V(1210,1505,410),point,nav)
        unreal.log(f'[EchowellCore] {x}, {y}: {snapped}, full={bool(path and path.is_valid() and not path.is_partial())}')
    assert levels.save_current_level()
    build['visual_review']=updates
    build_path.write_text(json.dumps(build,indent=2)+'\n',encoding='utf-8')
    unreal.log(f'[EchowellPolish] Saved the room review corrections {updates}')
    unreal.SystemLibrary.quit_editor()


elapsed=0.0
handle=unreal.register_slate_post_tick_callback(finish)
