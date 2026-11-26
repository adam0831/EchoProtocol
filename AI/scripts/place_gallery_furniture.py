"""Place native CC0 Poly Haven assemblies without changing their shared origins."""
import json, math, re
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir())
STAGE=re.search(r'-GalleryStage=(\w+)',unreal.SystemLibrary.get_command_line())[1]
LIB=unreal.EditorAssetLibrary
SCENE=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
STATIC=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
manifest=json.loads((ROOT/'AI/asset_manifest.json').read_text(encoding='utf-8-sig'))['assets']
V=unreal.Vector
TAG='GalleryFurniture'
records=[]

def group(name,ids,x,back,yaw=0,z=0,reason='',edge='north',support='floor'):
    rows=[next(r for r in manifest if r['id']==key and '/Game/Assets/PolyHaven/Props/' in r['path'] and '/StaticMeshes/' in r['path']) for key in ids]
    meshes=[LIB.load_asset(r['path']) for r in rows]
    assert all(isinstance(m,unreal.StaticMesh) for m in meshes)
    for row in rows:
        assert row['source'] and 'CC0' in row['license'],row
    angle=math.radians(yaw)
    def rot(a,b):return a*math.cos(angle)-b*math.sin(angle),a*math.sin(angle)+b*math.cos(angle)
    corners=[]
    for mesh in meshes:
        b=mesh.get_bounding_box()
        corners += [( *rot(a,c),d) for a in (b.min.x,b.max.x) for c in (b.min.y,b.max.y) for d in (b.min.z,b.max.z)]
    lo=[min(c[i] for c in corners) for i in range(3)]
    hi=[max(c[i] for c in corners) for i in range(3)]
    anchor={'north':hi[1],'south':lo[1],'center':(lo[1]+hi[1])*.5}[edge]
    origin=V(x-(lo[0]+hi[0])/2,back-anchor,z-lo[2])
    actors=[]
    for row,mesh in zip(rows,meshes):
        if STATIC.get_simple_collision_count(mesh)==0:
            backup=ROOT/'AI/backups/mansion-guest-gallery/furniture/source_meshes'/Path(row['path'].split('.')[0].replace('/Game/','Content/')+'.uasset')
            source=ROOT/Path(row['path'].split('.')[0].replace('/Game/','Content/')+'.uasset')
            if not backup.exists():
                import shutil
                backup.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(source,backup)
            body=mesh.get_editor_property('body_setup')
            body.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            assert LIB.save_loaded_asset(mesh)
        a=SCENE.spawn_actor_from_class(unreal.StaticMeshActor,origin,unreal.Rotator(yaw=yaw))
        a.set_actor_label('Gallery_'+name+'_'+row['id'])
        a.set_folder_path('Mansion/Guest Gallery/Furniture')
        a.tags=[TAG,'GalleryGroup_'+name]
        c=a.static_mesh_component
        assert c.set_static_mesh(mesh)
        c.set_collision_profile_name('BlockAll')
        assert all('/Game/Assets/PolyHaven/' in c.get_material(i).get_path_name() for i in range(c.get_num_materials()))
        actors.append(a)
    record=dict(group=name,ids=ids,paths=[r['path'] for r in rows],source=[r['source'] for r in rows],license='CC0-1.0',
        origin_cm=[origin.x,origin.y,origin.z],yaw=yaw,minimum_cm=[lo[i]+[origin.x,origin.y,origin.z][i] for i in range(3)],
        maximum_cm=[hi[i]+[origin.x,origin.y,origin.z][i] for i in range(3)],reason=reason,support=support)
    records.append(record)
    return record,actors

if STAGE!='comparison':
    with unreal.ScopedEditorTransaction('Furnish the guest gallery with native Poly Haven models'):
        for actor in SCENE.get_all_level_actors():
            if actor.actor_has_tag(TAG):SCENE.destroy_actor(actor)
        cabinet,cabinet_actors=group('Cabinet',['modern_wooden_cabinet_body','modern_wooden_cabinet_door_l','modern_wooden_cabinet_door_r'],770,1288,reason='Low guest storage against a solid wall, away from all door approaches.')
        group('ChairWest',['dining_chair_02_1k'],1400,1012,0,edge='south',reason='Compact leather seat for guests waiting outside the living room.')
        group('ChairEast',['dining_chair_02_1k'],1750,1012,0,edge='south',reason='Second guest seat, facing the gallery rather than obstructing a doorway.')
        group('Table',['modern_coffee_table_01_1k'],1575,1012,90,edge='south',reason='Low table between the guest seats, within their wall-side furniture bay.')
        if STAGE=='details':
            group('Plant',['potted_plant_02_pot','potted_plant_02_dirt','potted_plant_02_leaves'],2190,1288,reason='One complete indoor plant at the end of the guest circulation space.')
            world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
            hit=unreal.SystemLibrary.line_trace_single_by_profile(world,V(790,1260,120),V(790,1260,40),'Pawn',True,[],unreal.DrawDebugTrace.NONE,True)
            assert hit and hit.to_tuple()[9] in cabinet_actors,'Cabinet top must support the note pad'
            top=hit.to_tuple()[5].z
            group('GuestTray',['metal_office_desk_tray_01'],790,1282,90,z=top,reason='Low correspondence tray on the guest credenza for incoming mail; no filler on the walking route.',support='Cabinet')
    assert LEVEL.save_current_level()
    (ROOT/'AI/gallery_furniture_layout.json').write_text(json.dumps(dict(stage=STAGE,groups=records,protected_route_y_cm=[1080,1220]),indent=2)+'\n')
unreal.log('[MansionGallery] Saved '+STAGE)
unreal.SystemLibrary.quit_editor()
