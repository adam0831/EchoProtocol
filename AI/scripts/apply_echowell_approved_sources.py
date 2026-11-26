"""Replace the measured visitor and receiving models and retire unsourced signage."""
import json
import math
from pathlib import Path

import unreal

ROOT=Path(unreal.Paths.project_dir())
AI=ROOT/'AI'
BUILD=AI/'echowell_build.json'
LIB=unreal.EditorAssetLibrary
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
SCENE=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MESHES=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
V=unreal.Vector
world=EDITOR.get_editor_world()
assert world.get_name()=='L_EchoProtocol_Operations'
assert (AI/'STYLE_GUIDE.md').is_file()
assert (AI/'source_audit_before.json').is_file()
assert any((AI/'backups').glob('echowell-before-approved-pass-*/L_EchoProtocol_Operations.umap'))
record=json.loads(BUILD.read_text(encoding='utf-8'))
stash=ROOT/'SourceArt/PolyHaven/ApprovedPass'
sources=json.loads((stash/'echowell_sources.json').read_text(encoding='utf-8'))
sources={r['key']:r for r in sources if not r.get('issue')}
changes_file=AI/'echowell_approved_changes.json'
work=json.loads(changes_file.read_text(encoding='utf-8')) if changes_file.is_file() else []


def asset_dimensions(mesh):
    bounds=mesh.get_bounding_box()
    return [round(getattr(bounds.max,axis)-getattr(bounds.min,axis),2) for axis in ('x','y','z')]


def import_model(key):
    row=sources.get(key)
    if not row: return None
    assert row['url']==f'https://polyhaven.com/a/{key}' and row['license']=='CC0-1.0'
    folder=f'/Game/Assets/PolyHaven/Props/{key}'
    if not LIB.does_directory_exist(folder) or not LIB.list_assets(folder,recursive=True):
        task=unreal.AssetImportTask()
        task.filename=str(stash/row['filename'])
        task.destination_path=folder
        task.automated=True
        task.save=True
        assert (stash/row['filename']).is_file()
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    meshes=[LIB.load_asset(path) for path in LIB.list_assets(folder,recursive=True) if '/StaticMeshes/' in path]
    meshes=[mesh for mesh in meshes if isinstance(mesh,unreal.StaticMesh)]
    if len(meshes)!=1:
        work.append(dict(action='candidate rejected',key=key,reason=f'{len(meshes)} meshes need assembly review'))
        return None
    mesh=meshes[0]
    assert mesh.get_num_triangles(0)>12
    if MESHES.get_simple_collision_count(mesh)==0:
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    LIB.set_metadata_tag(mesh,'AI_Source',row['url'])
    LIB.set_metadata_tag(mesh,'AI_License',row['license'])
    assert LIB.save_loaded_asset(mesh)
    return mesh


configured=[
    dict(key='modern_coffee_table_01',replaces='coffee_table_round_01',label='Coffee table',
         x=2750,y=875,z=0,yaw=0,room='Ground/Reception and security',max_w=125,max_d=125,max_h=50),
    dict(key='plastic_crate_01',replaces='wooden_crate_01',label='Receiving crate',
         x=3550,y=480,z=0,yaw=0,room='Ground/Delivery staging',max_w=90,max_d=52,max_h=43),
    dict(key='potted_plant_02',replaces='planter_box_02',label='Planter',
         x=2890,y=1250,z=0,yaw=0,room='Ground/Reception and security',max_w=92,max_d=82,max_h=100),
]


def support_and_clearance(cfg,mesh,old):
    size=asset_dimensions(mesh)
    x,y,z=cfg['x'],cfg['y'],cfg['z']
    w,d,h=size
    if not (15<w<=cfg['max_w'] and 15<d<=cfg['max_d'] and 15<h<=cfg['max_h']):
        return f'Native {size} cm does not fit the reserved footprint.'
    x_samples=[x-w*.40,x+w*.40]
    y_samples=[y-d*.40,y+d*.40]
    for xx in x_samples:
        for yy in y_samples:
            trace=unreal.SystemLibrary.line_trace_single_by_profile(world,V(xx,yy,z+3),V(xx,yy,z-2),'Pawn',
                False,[old],unreal.DrawDebugTrace.NONE,True)
            if not trace: return 'Expected floor support was absent under the model footprint.'
    direction=V(0,0,1)
    box=V(w/2-2,d/2-2,h/2-2)
    center=V(x,y,z+h/2+2)
    blocked=unreal.SystemLibrary.box_trace_single_by_profile(world,center,center+direction*.2,box,unreal.Rotator(),
        'Pawn',False,[old],unreal.DrawDebugTrace.NONE,True)
    if blocked: return 'The reserved volume intersects a blocking actor.'
    if cfg['room'].startswith('Ground/Reception') and x-w/2<2555:
        return 'The asset would reduce the main reception route clearance.'
    return ''


def install(cfg,old,mesh):
    bounds=mesh.get_bounding_box()
    center=(bounds.min+bounds.max)/2
    a=math.radians(cfg['yaw'])
    x,y,z=cfg['x'],cfg['y'],cfg['z']
    pos=V(x-center.x*math.cos(a)+center.y*math.sin(a),
          y-center.x*math.sin(a)-center.y*math.cos(a),z-bounds.min.z)
    actor=SCENE.spawn_actor_from_class(unreal.StaticMeshActor,pos,unreal.Rotator(yaw=cfg['yaw']))
    assert actor
    actor.set_actor_label(cfg['label']+' · '+sources[cfg['key']]['name'])
    actor.set_folder_path('Echowell Operations/'+cfg['room'])
    comp=actor.get_component_by_class(unreal.StaticMeshComponent)
    assert comp.set_static_mesh(mesh)
    comp.set_collision_profile_name('BlockAll')
    assert abs(actor.get_actor_scale3d().x-1)<1e-6
    info={key:sources[cfg['key']][key] for key in ('name','license','url','author')}
    old_position=old.get_actor_location()
    assert SCENE.destroy_actor(old)
    size=asset_dimensions(mesh)
    work.append(dict(action='replacement',key=cfg['key'],actor=actor.get_actor_label(),room=cfg['room'],
                     position_cm=[x,y,z],size_cm=size,source=info['url'],
                     before_cm=[old_position.x,old_position.y,old_position.z],scale=[1,1,1]))
    return dict(room=cfg['room'],label=actor.get_actor_label(),key=cfg['key'],asset=mesh.get_path_name(),
                size_cm=size,position_cm=[x,y,z],provider=info)


age=0.0


def apply(dt):
    global age
    age+=dt
    if age<4: return
    unreal.unregister_slate_post_tick_callback(handle)
    try:
        actors=SCENE.get_all_level_actors()
        retained=record['placements'][:]
        with unreal.ScopedEditorTransaction('Fit approved source props and retire non-provider signage'):
            for cfg in configured:
                old=next((a for a in actors if a.get_actor_label()==cfg['label']),None)
                if not old:
                    continue
                mesh=import_model(cfg['key'])
                reason=support_and_clearance(cfg,mesh,old) if mesh else 'Verified download or complete mesh unavailable.'
                if reason:
                    work.append(dict(action='skipped',key=cfg['key'],room=cfg['room'],reason=reason))
                    continue
                replacement=install(cfg,old,mesh)
                retained=[row for row in retained if not (row['key']==cfg['replaces'] and row['label']==cfg['label'])]
                retained.append(replacement)
            retire={row['label']:row for row in retained if row['key'] in ('gallinera_chair','desk','planter_box_02')}
            valid_actors=[a for a in SCENE.get_all_level_actors()]
            for actor in valid_actors:
                label=actor.get_actor_label()
                folder=str(actor.get_folder_path())
                if not folder.startswith('Echowell Operations/'):
                    continue
                if (isinstance(actor,unreal.TextRenderActor) or label.startswith('Evacuation map ·') or label in retire):
                    reason='Project-generated sign or plan graphic' if label not in retire else 'Furniture style rejected by the provider-backed model schedule'
                    p=actor.get_actor_location()
                    work.append(dict(action='removed',actor=label,room=folder,position_cm=[p.x,p.y,p.z],reason=reason))
                    assert SCENE.destroy_actor(actor)
            record['placements']=[row for row in retained if row['label'] not in retire]
        assert LEVELS.save_current_level()
        BUILD.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
        changes_file.write_text(json.dumps(work,indent=2)+'\n',encoding='utf-8')
        unreal.log(f'[ApprovedSourcesApply] Saved level with {len(work)} recorded decisions')
    finally:
        unreal.SystemLibrary.quit_editor()


handle=unreal.register_slate_post_tick_callback(apply)
