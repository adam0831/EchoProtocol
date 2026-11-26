"""Import the district's graded terrain without closing the facility or drain."""
import json
from pathlib import Path

import unreal

root=Path(unreal.Paths.project_dir())
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_name()=='L_EchoProtocol_Operations'
assets=unreal.EditorAssetLibrary
task=unreal.AssetImportTask()
task.filename=str(root/'SourceArt/EchoProtocol/Operations/SM_Echowell_GradedSite.fbx')
task.destination_path='/Game/EchoProtocol/Architecture/Operations'
task.automated=True
task.save=True
options=unreal.FbxImportUI()
options.import_materials=False
options.import_textures=False
options.static_mesh_import_data.set_editor_property('auto_generate_collision', False)
task.options=options
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
name='/Game/EchoProtocol/Architecture/Operations/SM_Echowell_GradedSite'
mesh=assets.load_asset(name)
material=assets.load_asset('/Game/Assets/AmbientCG/Commercial/Ground037/MI_Ground037')
assert mesh and material and mesh.get_num_triangles(0)>1000
mesh.set_material(0,material)
mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
assets.set_metadata_tag(mesh,'AI_Desc','Graded site and continuous ground between the commercial parcels.')
assets.set_metadata_tag(mesh,'AI_Surface','https://ambientcg.com/view?id=Ground037')
assert assets.save_loaded_asset(mesh)
label='Site grade · commercial parcels'
actor=next((a for a in scene.get_all_level_actors() if a.get_actor_label()==label),None)
assert not actor
V=unreal.Vector
actor=scene.spawn_actor_from_class(unreal.StaticMeshActor,V(0,0,0))
actor.set_actor_label(label)
actor.set_folder_path('Echowell Operations/Site')
c=actor.get_component_by_class(unreal.StaticMeshComponent)
assert c.set_static_mesh(mesh)
c.set_collision_profile_name('BlockAll')
elapsed=0.0


def verify(dt):
    global elapsed
    elapsed+=dt
    if elapsed<5: return
    unreal.unregister_slate_post_tick_callback(handle)
    try:
        points = [
            ('visitor parking', 2300,-2650,True),
            ('north parcels', 4900,5250,True),
            ('warehouse grade', 8870,2470,True),
            ('drain relief', -3900,1500,False),
            ('elevator core reservation', 2250,2200,False),
        ]
        def check():
            actual={}
            for name,x,y,expected in points:
                hits=unreal.SystemLibrary.line_trace_multi_by_profile(world,V(x,y,150),V(x,y,-80),'Pawn',
                    True,[a for a in scene.get_all_level_actors() if a!=actor],unreal.DrawDebugTrace.NONE,True)
                actual[name]=bool(hits)
            return actual
        actual=check()
        if not all(actual[name]==expected for name,_,_,expected in points):
            actor.set_actor_rotation(unreal.Rotator(pitch=180,yaw=180),False)
            actual=check()
        assert all(actual[name]==expected for name,_,_,expected in points), actual
        report_path=root/'AI/echowell_build.json'
        report=json.loads(report_path.read_text(encoding='utf-8'))
        report['visual_review'].append('Replaced the blue void between district roads and neighboring buildings with a continuous collision grade. The building core and storm channel remain carved out of the terrain.')
        report['site_grade']=dict(asset=mesh.get_path_name(),surface=material.get_path_name(),checks=actual)
        unreal.SystemLibrary.execute_console_command(world,'BUILDPATHS')
        assert levels.save_current_level()
        report_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        unreal.log(f'[EchowellSite] Saved terrain with collision checks {actual}')
    finally:
        unreal.SystemLibrary.quit_editor()


handle=unreal.register_slate_post_tick_callback(verify)
