"""Place the main-map ladder and verify steps against the saved playable shaft."""

import json
from pathlib import Path
import re
import runpy
import sys
import traceback

import unreal


ROOT=Path(unreal.Paths.project_dir())
sys.path.insert(0,str(ROOT/'AI/scripts'))
import mansion_lift_route as route

MAP='/Game/Maps/L_EchoProtocol_Mansion_Landscape'
COMMAND=unreal.SystemLibrary.get_command_line()
STEP=re.search(r'-MansionLift=(\w+)',COMMAND)[1]
ASSETS=ROOT/'SourceArt/MansionLift'
FOLDER='/Game/EchoProtocol/Mansion/Lift'
PROVIDER='/Game/Assets/PolyHaven/MansionLift'
METAL='/Game/Assets/PolyHaven/MansionFinishes/Pilot/metal_plate_02/MI_PilotMetal'
ANCHOR='MansionLiftTraversal'
ROOF='SM_Mansion_RoofLiftShaftGuard'
GATE='MansionLiftSafetyGate'
BASEMENT_BEARING='SM_Mansion_B1_StairCore'
LIB=unreal.EditorAssetLibrary
V=unreal.Vector
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LADDER=unreal.load_class(None,'/Script/Faultline.EchoLadder')
ROWS=[]
STATE={}
RESTART=False


def tagged(world,tag,cls=unreal.Actor):
    return [a for a in unreal.GameplayStatics.get_all_actors_of_class(world,cls) if a.actor_has_tag(tag)]


def trace(world,a,b,ignore=()):
    result=unreal.SystemLibrary.line_trace_single_by_profile(
        world,V(*a),V(*b),'Pawn',True,list(ignore),unreal.DrawDebugTrace.NONE,True)
    return result.to_tuple() if result else None


def import_static(source,name,folder):
    task=unreal.AssetImportTask()
    task.filename=str(ASSETS/source)
    task.destination_path=folder
    task.destination_name=name
    task.automated=True
    task.replace_existing=True
    task.save=False
    if source.endswith('.fbx'):
        opt=unreal.FbxImportUI()
        opt.set_editor_property('automated_import_should_detect_type',False)
        opt.set_editor_property('mesh_type_to_import',unreal.FBXImportType.FBXIT_STATIC_MESH)
        opt.set_editor_property('import_mesh',True)
        opt.set_editor_property('import_materials',False)
        opt.set_editor_property('import_textures',False)
        opt.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
        task.options=opt
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    meshes=[item for item in task.get_objects() if isinstance(item,unreal.StaticMesh)]
    mesh,=meshes
    assert mesh.get_num_triangles(0)>12
    mesh.get_editor_property('body_setup').set_editor_property(
        'collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    return mesh


def place(world,mesh,tag,label,position,yaw=0,movable=False):
    old=tagged(world,tag,unreal.StaticMeshActor)
    assert len(old)<=1
    if old:
        actor=old[0]
    else:
        actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(*position),unreal.Rotator(yaw=yaw))
    actor.tags=[tag]
    actor.set_actor_label(label)
    actor.set_folder_path('Mansion/Traversal/Lift')
    component=actor.static_mesh_component
    if movable:
        component.set_mobility(unreal.ComponentMobility.MOVABLE)
    component.set_static_mesh(mesh)
    component.set_collision_profile_name('BlockAll')
    return actor


def install():
    world=EDITOR.get_editor_world()
    assert world.get_name()==MAP.rsplit('/',1)[-1]
    anchors=tagged(world,ANCHOR)
    assert len(anchors)<=1
    if STEP=='lift_opening':
        unreal.SystemLibrary.execute_console_command(world,'Faultline.EstateRegrade')
        current=next(actor.static_mesh_component.static_mesh for actor in ACTORS.get_all_level_actors()
                     if isinstance(actor,unreal.StaticMeshActor) and actor.static_mesh_component.static_mesh
                     and actor.static_mesh_component.static_mesh.get_name()==BASEMENT_BEARING)
        material=current.get_material(0)
        mesh=import_static(BASEMENT_BEARING+'.fbx',BASEMENT_BEARING,current.get_path_name().rsplit('/',1)[0])
        assert mesh==current
        mesh.set_material(0,material)
        assert LIB.save_loaded_asset(mesh)
        closed_floor_names={'SM_Mansion_GroundLiftDeck','SM_Mansion_B1_Foundation',
                            'SM_Mansion_BasementLiftLandingCeiling'}
        for actor in ACTORS.get_all_level_actors():
            if isinstance(actor,unreal.StaticMeshActor):
                installed=actor.static_mesh_component.static_mesh
                if installed and installed.get_name() in closed_floor_names and not actor.actor_has_tag('EstateBasement'):
                    actor.tags=[*actor.tags,'EstateBasement']
    if STEP=='lift_ladder':
        old=[asset for path in LIB.list_assets(PROVIDER,recursive=True)
             if isinstance(asset:=LIB.load_asset(path),unreal.StaticMesh)] if LIB.does_directory_exist(PROVIDER) else []
        rung=old[0] if old else import_static('LiftRungs.glb',route.RUNG_MESH,PROVIDER)
        for path in LIB.list_assets(PROVIDER,recursive=True):
            asset=LIB.load_asset(path)
            LIB.set_metadata_tag(asset,'AI_Source',route.RUNG_CREDIT)
            LIB.set_metadata_tag(asset,'AI_License','CC0-1.0')
            LIB.set_metadata_tag(asset,'AI_Desc','Juniix Modular Fire Escape rung at its original dimensions, repeated in the mansion shaft.')
            assert LIB.save_loaded_asset(asset)
        rung.get_editor_property('body_setup').set_editor_property(
            'collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assert LIB.save_loaded_asset(rung)
        rail=import_static(route.FRAME_MESH+'.fbx',route.FRAME_MESH,FOLDER)
        rail.set_material(0,LIB.load_asset(METAL))
        assert LIB.save_loaded_asset(rail)
        place(world,rung,ANCHOR+'Rung','Mansion Lift Ladder | Native rungs',route.LADDER_ORIGIN,route.LADDER_YAW)
        place(world,rail,ANCHOR+'Frame','Mansion Lift Ladder | Steel stringers',route.LADDER_ORIGIN,route.LADDER_YAW)
        anchor=anchors[0] if anchors else ACTORS.spawn_actor_from_class(LADDER,V(route.X,route.Y,route.BOTTOM))
        for key,value in {'lower_landing':V(*route.LOWER_LANDING),'upper_landing':V(*route.UPPER_LANDING),
                          'rise':float(route.TOP-route.BOTTOM),'facing':V(*route.PLAYER_FACING)}.items():
            anchor.set_editor_property(key,value)
        anchor.tags=[ANCHOR]
        anchor.set_actor_label('Mansion Lift | Climbable shaft')
        anchor.set_folder_path('Mansion/Traversal/Lift')
    if STEP=='lift_top':
        anchor,=anchors
        guard,=[actor for actor in ACTORS.get_all_level_actors()
                if isinstance(actor,unreal.StaticMeshActor) and actor.static_mesh_component.static_mesh
                and actor.static_mesh_component.static_mesh.get_name()==ROOF]
        current=guard.static_mesh_component.static_mesh
        guard_material=guard.static_mesh_component.get_material(0)
        mesh=import_static(ROOF+'.fbx',ROOF,current.get_path_name().rsplit('/',1)[0])
        assert mesh==current
        mesh.set_material(0,guard_material)
        assert LIB.save_loaded_asset(mesh)
        gate_mesh=import_static(route.GATE_MESH+'.fbx',route.GATE_MESH,FOLDER)
        gate_mesh.set_material(0,LIB.load_asset(METAL))
        assert LIB.save_loaded_asset(gate_mesh)
        gate=place(world,gate_mesh,GATE,'Mansion Lift | Roof safety gate',route.GATE_ORIGIN,movable=True)
        anchor.set_editor_property('upper_safety_gate',gate)
        design=ROOT/'docs/floorplans/mansion_design.json'
        plan=json.loads(design.read_text(encoding='utf-8'))
        plan['mansion_lift_top_open']=True
        design.write_text(json.dumps(plan,indent=2)+'\n',encoding='utf-8')
    assert unreal.EditorLoadingAndSavingUtils.save_map(world,MAP)
    runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    unreal.log(f'[MansionLift] Saved {STEP}.')


def verify_fixture(world,player,anchor):
    rung,=tagged(world,ANCHOR+'Rung',unreal.StaticMeshActor)
    frame,=tagged(world,ANCHOR+'Frame',unreal.StaticMeshActor)
    for item in (rung,frame):
        assert item.get_actor_scale3d()==V(1,1,1)
        assert str(item.static_mesh_component.get_collision_profile_name())=='BlockAll'
    assert anchor.get_actor_location()==V(route.X,route.Y,route.BOTTOM)
    hits=0
    for i in range(route.RUNG_COUNT):
        z=route.RUNG_FIRST+i*route.PITCH_CM
        along=trace(world,(2837,route.Y,z),(2817,route.Y,z),[player,frame])
        assert along and along[9]==rung,(i,z,along)
        hits+=1
    for z in (route.BOTTOM+6,-180,30,390,748):
        clearance=unreal.SystemLibrary.capsule_trace_single_by_profile(
            world,V(route.X,route.Y,z+93),V(route.X,route.Y,z+93.5),42,90,'Pawn',False,[player],
            unreal.DrawDebugTrace.NONE,True)
        if clearance:
            hit=clearance.to_tuple()
            other=hit[9]
            mesh=other.static_mesh_component.static_mesh.get_name() if isinstance(other,unreal.StaticMeshActor) else other.get_name()
            raise AssertionError(f'Shaft clearance from feet {z} cm blocked by {mesh} at {hit[5]}')
    return hits


def face(pawn):
    rotation=unreal.Rotator(yaw=180)
    assert pawn.set_actor_rotation(rotation,True)
    pawn.get_controller().set_control_rotation(rotation)


def finish(error=None):
    receipt=ROOT/f'AI/test_runs/mansion_{STEP}.json'
    receipt.write_text(json.dumps({'step':STEP,'passed':error is None,'runs':ROWS,'error':error},
                                  indent=2)+'\n',encoding='utf-8')
    if error:unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def pass_run(foot):
    global RESTART
    row={'run':len(ROWS)+1,'rungs':STATE['rungs'],'end_feet_cm':[round(value,2) for value in (foot.x,foot.y,foot.z)]}
    ROWS.append(row)
    original=sys.argv
    try:
        sys.argv=['mansion_live_checklist.py','--checks-passed',str(len(ROWS))]
        runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'),run_name='__main__')
    finally:
        sys.argv=original
    if len(ROWS)==5:
        finish()
    else:
        RESTART=True
        LEVEL.editor_request_end_play()


def test(_):
    global RESTART
    try:
        world=EDITOR.get_game_world()
        if RESTART:
            if world is None:
                STATE.clear()
                RESTART=False
                LEVEL.editor_request_begin_play()
            return
        if world is None:
            return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1:return
        if not STATE:
            anchor,=tagged(world,ANCHOR)
            player=unreal.GameplayStatics.get_player_character(world,0)
            hits=verify_fixture(world,player,anchor)
            positions={'lift_ladder':(route.X,route.Y,route.BOTTOM),
                       'lift_opening':(route.X,route.Y,route.BOTTOM),
                       'lift_bottom':(route.X,route.Y,route.BOTTOM+220),
                       'lift_top':(route.X,route.Y,route.BOTTOM),
                       'lift_drop':(route.X,route.Y,route.BOTTOM+235)}
            x,y,z=positions[STEP]
            pawn=unreal.GameplayStatics.get_game_mode(world).spawn_route_pawn(V(x,y,z+93))
            assert pawn and pawn.get_class().get_name()=='EchoTraversalCharacter'
            face(pawn)
            assert pawn.attach_ladder(anchor),('Ladder did not latch',STEP,pawn.get_actor_location())
            if STEP=='lift_top':
                gate,=tagged(world,GATE,unreal.StaticMeshActor)
                assert anchor.get_editor_property('upper_safety_gate')==gate
                assert abs(gate.get_actor_rotation().yaw)<.1
            STATE.update(pawn=pawn,anchor=anchor,started=now,rungs=hits,stage=0)
            pawn.set_traversal_input(-1 if STEP=='lift_bottom' else 1,0)
            return
        pawn=STATE['pawn']
        here=pawn.get_actor_location()
        foot=here-V(0,0,90)
        assert now-STATE['started']<11.,('Ladder timed out',STEP,STATE['stage'],foot,pawn.is_climbing())
        if STEP in ('lift_ladder','lift_opening'):
            assert pawn.is_climbing()
            if foot.z>route.BOTTOM+280:pass_run(foot)
        elif STEP=='lift_bottom':
            if not pawn.is_climbing():
                pawn.set_traversal_input(0,0)
                landing=V(*route.LOWER_LANDING)
                if abs(foot.z-landing.z)<4 and abs(foot.y-landing.y)<12:pass_run(foot)
        elif STEP=='lift_top':
            gate,=tagged(world,GATE,unreal.StaticMeshActor)
            if STATE['stage']==0 and not pawn.is_climbing() and abs(foot.z-route.TOP)<4:
                assert abs(gate.get_actor_rotation().yaw)<.1
                assert abs(foot.y-route.UPPER_LANDING[1])<14
                face(pawn)
                assert pawn.attach_ladder(STATE['anchor']),'Roof start could not attach back to the ladder'
                assert abs(abs(gate.get_actor_rotation().yaw)-90)<.1
                STATE['stage']=1
                pawn.set_traversal_input(-1,0)
            if STATE['stage']==1 and foot.z<route.TOP-230:
                assert pawn.is_climbing() and abs(gate.get_actor_rotation().yaw)<.1
                pass_run(foot)
        elif STEP=='lift_drop':
            if STATE['stage']==0 and foot.z>route.BOTTOM+285:
                pawn.try_jump()
                assert not pawn.is_climbing()
                STATE['stage']=1
                STATE['jumped']=now
            if STATE['stage']==1:
                assert not pawn.is_climbing(),'Jump was followed by an unwanted reattach'
                if now-STATE['jumped']>.27:
                    pawn.set_traversal_input(0,0)
                    if foot.z<route.BOTTOM+6:pass_run(foot)
    except Exception:
        finish(traceback.format_exc())


def capture():
    records=(('lower',(2920,1380,-195),(2827,1560,-85)),
             ('roof',(2895,1333,905),(2870,1550,793)))
    path=ROOT/'AI/references/mansion-lift-ladder'
    camera=ACTORS.spawn_actor_from_class(unreal.CameraActor,V())
    camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(72)
    files=[path/f'{STEP}_{name}.png' for name,_,_ in records]
    for file in files:file.unlink(missing_ok=True)
    elapsed=0
    waiting=False
    current=0

    def next_view(delta):
        nonlocal elapsed,current,waiting
        elapsed+=delta
        if waiting and files[current].is_file():
            waiting=False
            current+=1
        if current==len(files) or elapsed>65:
            unreal.log(f'[MansionLift] Captured {STEP}: {current==len(files)}')
            unreal.unregister_slate_post_tick_callback(handle)
            unreal.SystemLibrary.quit_editor()
        elif elapsed>4 and not waiting:
            _,eye,target=records[current]
            camera.set_actor_location(V(*eye),False,True)
            camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(V(*eye),V(*target)),False)
            unreal.AutomationLibrary.take_high_res_screenshot(1440,900,str(files[current]),camera,delay=1.5)
            waiting=True

    handle=unreal.register_slate_post_tick_callback(next_view)


if '-CaptureMansionLift' in COMMAND:
    capture()
elif '-InstallMansionLift' in COMMAND:
    try:
        install()
    except Exception:
        unreal.log_error(traceback.format_exc())
    finally:
        unreal.SystemLibrary.quit_editor()
else:
    TOKEN=unreal.register_slate_post_tick_callback(test)
    LEVEL.editor_request_begin_play()
