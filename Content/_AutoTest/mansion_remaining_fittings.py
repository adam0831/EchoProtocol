"""Fit approved furniture and mission props, then check actual player clearance."""

import json
import math
from pathlib import Path
import re
import runpy
import sys
import traceback

import unreal


ROOT=Path(unreal.Paths.project_dir())
CMD=unreal.SystemLibrary.get_command_line()
KEY=re.search(r'-MansionFitting=(\w+)',CMD)[1]
MAP='/Game/Maps/L_EchoProtocol_Mansion_Landscape'
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVEL=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LIB=unreal.EditorAssetLibrary
MARK='MansionFitting.'+KEY
V=unreal.Vector
RULES={
    'g_living_sofa':('LIVING','Living room three-seat sofa',(),(853,2198,0),90,'',
                     ((1200,1210),(1200,1325),(1200,1610),(1200,2040),(1140,2240),(958,2240),
                      (1140,2240),(1200,2620),(1200,2240),(1200,1325)),
                     'A full sofa faces the existing conversation group and leaves the main living room route clear.'),
    'g_kitchen_wallcounter':('KITCHEN','Show kitchen sink and wall counter',(),(1640,2414,0),90,'',
                           ((1950,2250),(1950,2330),(1950,2410),(1835,2420),(1730,2414),(1835,2420),(1950,2410),(1950,2330)),
                           'The sink and drawers follow the west wall so the work island retains its walking lanes.'),
    'g_kitchen_cooking':('KITCHEN','Show kitchen cooker',('electric_stove',),(1675,2600,0),-90,'',
                        ((1950,2330),(1950,2425),(1880,2600),(1760,2600),(1880,2600),(1950,2425),(1950,2330)),
                        'A freestanding cooker sits at the west wall and opens toward the kitchen aisle.'),
    'f1_gallery_smallthings':('GALLERY','Family gallery cabinet notebook',('binder_notebook_closed',),(1740,1260,380),0,'GalleryGroup_UpperHallCabinet',
                             ((1450,1150),(1550,1150),(1740,1150),(1875,1150),(2050,1150),(2200,1150),(1740,1150),(1450,1150)),
                             'A family notebook stays on the existing hall sideboard, outside the walking lane.'),
    'f1_a_bed_readinglight':('A_BED','Suite A second bedside table',('side_table_01',),(537,510,380),0,'',
                            ((450,1120),(450,985),(450,900),(305,871),(300,740),(283,535),(445,505),
                             (283,535),(300,740),(305,871),(450,900),(450,985),(450,1120)),
                            'A small bedside table and reading lamp stay outside the room-to-bathroom route.'),
    'f1_panic_primarything':('PANIC','Safe room closed storage',
                            ('modern_wooden_cabinet_body','modern_wooden_cabinet_door_l','modern_wooden_cabinet_door_r'),(3140,2025,380),90,'',
                            ((3350,1730),(3350,1880),(3350,2025),(3232,2025),(3350,2025),(3450,2100),(3350,1880),(3350,1730)),
                            'Closed storage hugs the west wall and leaves the room center free.'),
    'f1_panic_smallthings':('PANIC','Safe room reading material',('binder_notebook_closed',),(3140,1947,380),0,'MansionFitting.f1_panic_primarything',
                           ((3350,1730),(3350,1880),(3350,1980),(3240,1950),(3350,1980),(3350,1880),(3350,1730)),
                           'A short folder is reachable from the cabinet aisle.'),
    'obj_safe':('PANIC','O3 safe room mission document',('binder_notebook_closed',),(3140,2078,380),30,'MansionFitting.f1_panic_primarything',
                ((3350,1730),(3350,1880),(3350,2020),(3240,2080),(3350,2020),(3350,1880)),
                'A distinct document on the cabinet can be approached without crossing furniture.'),
    'obj_server':('SEC','O2 security room mission document',('binder_notebook_closed',),(3182,1977,-360),90,'MansionMonitoringDesk',
                  ((3350,1730),(3350,1880),(3350,1980),(3262,2016),(3350,1980),(3350,1880)),
                  'A document rests beside the display, clear of the chair and door approach.'),
    'obj_study':('STUDY','O1 study safe mission document',('binder_notebook_closed',),(80,386,0),0,'',
                 ((406,620),(376,490),(262,387),(172,386),(240,385),(376,490),(406,620)),
                 'A small document rests inside a real safe in the study rather than on the circulation path.'),
    'power_b1':('PLANT','P0 basement service disconnect',('cable_switch',),(3600,1740,-360),90,'',
                ((3340,1235),(3340,1330),(3340,1575),(3340,1772),(3507,1772),(3507,1740),(3340,1772),(3340,1575)),
                'A reachable wall disconnect sits in the plant room away from the crawl opening.'),
    'power_g':('UTILITY','P1 ground-floor service disconnect',('cable_switch',),(3600,2620,0),90,'',
               ((3400,2255),(3400,2338),(3400,2438),(3505,2530),(3507,2616),(3505,2530),(3400,2438),(3400,2338)),
               'A utility room wall disconnect stays above floor supplies and outside the walking lane.'),
    'power_f1':('CLEAN','P2 upstairs service disconnect',('cable_switch',),(2680,2800,380),180,'',
                ((2940,2600),(2815,2600),(2740,2600),(2620,2600),(2590,2670),(2680,2700),(2590,2670),(2740,2600),(2940,2600)),
                'A wall disconnect is reachable from the upstairs housekeeping room aisle.'),
    'power_r':('PLANT_R','P3 roof plant disconnect',('cable_switch',),(3600,1450,740),90,'',
               ((3350,1150),(3350,1306),(3350,1430),(3504,1450),(3350,1430),(3350,1306),(3350,1150)),
               'A disconnect mounts near the roof equipment where it can be serviced from the floor.'),
}
ROOM,LABEL,IDS,SITE,YAW,SUPPORT,ROUTE,REASON=RULES[KEY]
EXTERNAL={'g_living_sofa':'sofa','g_kitchen_wallcounter':'sink'}
PANEL=KEY.startswith('power_')
READING=KEY=='f1_a_bed_readinglight'
STUDY_SAFE=KEY=='obj_study'
STATE={}
RUNS=[]
RESTART=False


def marker(actor):
    return actor.actor_has_tag(MARK)


def trace(world,a,b,ignored=()):
    hit=unreal.SystemLibrary.line_trace_single_by_profile(world,V(*a),V(*b),'Pawn',True,list(ignored),unreal.DrawDebugTrace.NONE,True)
    return hit.to_tuple() if hit else None


def import_fitted_source(x,y,z,key=None,yaw=None):
    source_dir=ROOT/'SourceArt/MansionFittings'/(key or EXTERNAL[KEY])
    yaw=YAW if yaw is None else yaw
    record=json.loads((source_dir/'source.json').read_text(encoding='utf-8'))
    folder=f'/Game/Assets/Sketchfab/MansionFittings/{record["name"]}'
    existing=LIB.list_assets(folder,recursive=True) if LIB.does_directory_exist(folder) else []
    assembly_revision=str(record.get('changes',''))
    meshes=[LIB.load_asset(path) for path in existing if '/StaticMeshes/' in path]
    if not meshes or any(LIB.get_metadata_tag(mesh,'AI_Desc')!=record['author']+'. '+assembly_revision for mesh in meshes):
        task=unreal.AssetImportTask()
        task.filename=str(source_dir/f'{record["name"]}.glb')
        task.destination_path=folder
        task.automated=True
        task.save=True
        task.replace_existing=bool(existing)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    assets=[LIB.load_asset(path) for path in LIB.list_assets(folder,recursive=True)]
    mesh,=[asset for asset in assets if isinstance(asset,unreal.StaticMesh)]
    bounds=mesh.get_bounding_box()
    size=bounds.max-bounds.min
    want=record['size_cm']
    assert min((size-V(*want)).length(),(size-V(want[1],want[0],want[2])).length())<1.5,(size,want)
    assert mesh.get_num_triangles(0)>200
    mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if key=='safe':mesh.get_editor_property('body_setup').set_editor_property('double_sided_geometry',True)
    for asset in assets:
        LIB.set_metadata_tag(asset,'AI_Source',record['source'])
        LIB.set_metadata_tag(asset,'AI_License',record['license'])
        LIB.set_metadata_tag(asset,'AI_Desc',record['author']+'. '+record['changes'])
        assert LIB.save_loaded_asset(asset)
    rot=unreal.Rotator(yaw=yaw)
    pivot=(bounds.min+bounds.max)*.5
    angle=math.radians(yaw)
    dx=pivot.x*math.cos(angle)-pivot.y*math.sin(angle)
    dy=pivot.x*math.sin(angle)+pivot.y*math.cos(angle)
    actor=ACTORS.spawn_actor_from_class(unreal.StaticMeshActor,V(x-dx,y-dy,z-bounds.min.z),rot)
    actor.static_mesh_component.set_static_mesh(mesh)
    actor.static_mesh_component.set_collision_profile_name('BlockAll')
    actor.tags=[MARK]
    center,half=actor.get_actor_bounds(False)
    low,high=center-half,center+half
    receipt=dict(record,paths=[mesh.get_path_name()],minimum_cm=[low.x,low.y,low.z],maximum_cm=[high.x,high.y,high.z],reason=REASON)
    runpy.run_path(str(ROOT/'AI/export_asset_manifest.py'),run_name='__main__')
    return receipt,[actor]


def install():
    world=EDITOR.get_editor_world()
    assert world.get_name()==MAP.rsplit('/',1)[-1]
    source=(ROOT/'AI/scripts/place_gallery_furniture.py').read_text(encoding='utf-8-sig')
    definitions=source[:source.index("if STAGE!='comparison':")]
    definitions=re.sub(r'^STAGE=.*$',"STAGE='remaining-fittings'",definitions,flags=re.M)
    helper={}
    exec(compile(definitions,'place_gallery_furniture.py','exec'),helper)
    helper['TAG']=MARK
    for actor in ACTORS.get_all_level_actors():
        if marker(actor) or any(actor.actor_has_tag(MARK+suffix) for suffix in ('.Lamp','.Light','.Safe')):
            assert ACTORS.destroy_actor(actor)
    x,y,z=SITE
    if STUDY_SAFE:
        safe_info,(safe,)=import_fitted_source(x,y,z,'safe',90)
        safe.tags=[MARK+'.Safe']
        safe.set_actor_label('Study safe with its door open')
        safe.set_folder_path('Mansion/Study/Storage')
        off_x,off_y=safe_info['body_center_offset_cm']
        x,y=x-off_y,y+off_x
        shelf=trace(world,(x,y,18),(x,y,.3))
        z=shelf[5].z if shelf and shelf[9]==safe else 1.345
    if PANEL:
        z+=107.
        # The back of the native casing extends to +X after a quarter turn,
        # or to +Y after a half turn. Seat it 0.05 cm into the wall face.
        col=[row for row in helper['manifest'] if row['id']==IDS[0] and '/StaticMeshes/' in row['path']]
        panel,=[LIB.load_asset(row['path']) for row in col]
        bounds=panel.get_bounding_box()
        depth=bounds.max.y-bounds.min.y
        axis=int(YAW==180)
        a,b=[x,y,z+17.],[x,y,z+17.]
        a[axis]-=20.
        b[axis]+=12.
        wall=trace(world,a,b)
        if wall:
            if axis:y=wall[5].y-depth/2+.05
            else:x=wall[5].x-depth/2+.05
        elif axis:y-=depth/2-.05
        else:x-=depth/2-.05
    if SUPPORT:
        hit=trace(world,(x,y,z+130),(x,y,z+15))
        matching=[]
        for actor in ACTORS.get_all_level_actors():
            if not actor.actor_has_tag(SUPPORT):
                continue
            middle,half=actor.get_actor_bounds(False)
            if abs(x-middle.x)<half.x-5 and abs(y-middle.y)<half.y-5:
                matching.append((actor,middle.z+half.z))
        assert matching,('No fitted furniture under the object',SITE)
        if hit and hit[9].actor_has_tag(SUPPORT):
            z=hit[5].z
        else:
            # Some imported furniture only registers complex collision in play.
            # The nine real contact traces must still pass after saving.
            z=max(top for _,top in matching)
    if KEY in EXTERNAL:
        receipt,actors=import_fitted_source(x,y,z)
    else:
        receipt,actors=helper['group'](LABEL,IDS,x,y,yaw=YAW,z=z,edge='center',reason=REASON,support=SUPPORT or 'floor')
    if STUDY_SAFE:
        receipt['safe']=safe_info
        receipt['interior_support_center']=[x,y]
    if READING:
        tabletop=receipt['maximum_cm'][2]
        light_asset,(lamp,)=import_fitted_source(x,y,tabletop,'lamp',90)
        lamp.tags=[MARK+'.Lamp']
        lamp.set_actor_label('Suite A bedside reading lamp')
        lamp.set_folder_path('Mansion/Anterooms/A_BED/Fittings')
        bulb=ACTORS.spawn_actor_from_class(unreal.PointLight,V(x-18,y,tabletop+30))
        bulb.set_actor_label('Suite A bedside reading light')
        bulb.set_folder_path('Mansion/Anterooms/A_BED/Fittings')
        bulb.tags=[MARK+'.Light']
        component=bulb.get_component_by_class(unreal.PointLightComponent)
        for name,value in (('intensity_units',unreal.LightUnits.LUMENS),('intensity',180.),('attenuation_radius',239.),
                           ('use_temperature',True),('temperature',3500.),('cast_shadows',True)):
            component.set_editor_property(name,value)
        receipt['reading_fixture']=light_asset
    for index,actor in enumerate(actors,1):
        actor.set_actor_label(LABEL+(f' {index:02d}' if len(actors)>1 else ''))
        actor.set_folder_path(f'Mansion/Anterooms/{ROOM}/Fittings')
        if KEY.startswith('obj_'):
            code=LABEL.split()[0]
            actor.tags=[*actor.tags,'MansionMissionPoint','MansionMissionPoint.Objective','MansionMissionPoint.'+code]
        if PANEL:
            code=LABEL.split()[0]
            actor.tags=[*actor.tags,'MansionMissionPoint','MansionMissionPoint.Breaker','MansionMissionPoint.'+code]
            assert actor.get_actor_location().z>z-30
    assert unreal.EditorLoadingAndSavingUtils.save_map(world,MAP)
    (ROOT/f'AI/{KEY}_fitting.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    unreal.SystemLibrary.quit_editor()


def check(world,player):
    objects=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor) if marker(actor)]
    rec=json.loads((ROOT/f'AI/{KEY}_fitting.json').read_text(encoding='utf-8'))
    assert len(objects)==len(rec['paths'])
    assert sorted(actor.static_mesh_component.static_mesh.get_path_name() for actor in objects)==sorted(rec['paths'])
    for actor in objects:
        assert actor.get_actor_scale3d()==V(1,1,1)
        assert str(actor.static_mesh_component.get_collision_profile_name())=='BlockAll'
        if KEY.startswith('obj_'):
            assert actor.actor_has_tag('MansionMissionPoint.Objective')
    ignored=[player,*objects,*unreal.GameplayStatics.get_all_actors_of_class(world,unreal.PlayerStart)]
    x,y,_=SITE
    if STUDY_SAFE:
        safe,=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
               if actor.actor_has_tag(MARK+'.Safe')]
        assert safe.get_actor_scale3d()==V(1,1,1)
        floor=trace(world,(x,y,4),(x,y,-4),[player,safe,*objects])
        assert floor and abs(floor[5].z)<.25,('Study safe does not rest on the floor',floor)
        x,y=rec['interior_support_center']
    z=rec['minimum_cm'][2]
    contacts=0
    width=rec['maximum_cm'][0]-rec['minimum_cm'][0]
    depth=rec['maximum_cm'][1]-rec['minimum_cm'][1]
    if PANEL:
        panel,=objects
        assert panel.actor_has_tag('MansionMissionPoint.Breaker')
        axis=int(YAW==180)
        middle,half=panel.get_actor_bounds(False)
        for h in (-8.,0.,8.):
            a,b=[middle.x,middle.y,middle.z+h],[middle.x,middle.y,middle.z+h]
            bound=middle+half
            face=(bound.x,bound.y)[axis]
            a[axis],b[axis]=face-2.,face+4.
            wall=trace(world,a,b,ignored)
            assert wall and abs([wall[5].x,wall[5].y][axis]-face)<.35,('Switch casing does not touch the wall',a,b,wall)
            contacts+=1
    else:
        for fx in (-.28,0,.28):
            for fy in (-.28,0,.28):
                px,py=x+fx*width,y+fy*depth
                hit=trace(world,(px,py,z+2),(px,py,z-2),ignored)
                assert hit and abs(hit[5].z-z)<.25,('Floating or sunk fixture',px,py,z,hit)
                if SUPPORT:assert hit[9].actor_has_tag(SUPPORT),('Incorrect support',hit[9])
                if STUDY_SAFE:assert hit[9]==safe,('Document is outside the safe',hit[9])
                contacts+=1
    if READING:
        lamp,=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
               if actor.actor_has_tag(MARK+'.Lamp')]
        table,=objects
        center,half=lamp.get_actor_bounds(False)
        bottom=center.z-half.z
        assert lamp.get_actor_scale3d()==V(1,1,1)
        for fx in (-12,0,12):
            hit=trace(world,(center.x+fx,center.y,bottom+3),(center.x+fx,center.y,bottom-3),[player,lamp])
            assert hit and hit[9]==table and abs(hit[5].z-bottom)<.2,('Reading lamp base lacks table support',hit)
            contacts+=1
        emitter,=[actor for actor in unreal.GameplayStatics.get_all_actors_of_class(world,unreal.PointLight)
                  if actor.actor_has_tag(MARK+'.Light')]
        assert emitter.get_component_by_class(unreal.PointLightComponent).get_editor_property('intensity')==180
    route=[]
    for rx,ry in ROUTE:
        ground=trace(world,(rx,ry,SITE[2]+12),(rx,ry,SITE[2]-14),ignored)
        assert ground,('Route floor is missing',rx,ry)
        route.append((rx,ry,ground[5].z))
    return route,contacts


def finish(error=None):
    (ROOT/f'AI/test_runs/mansion_fitting_{KEY}.json').write_text(
        json.dumps(dict(label=LABEL,passed=error is None,runs=RUNS,error=error),indent=2)+'\n',encoding='utf-8')
    if error:unreal.log_error(error)
    unreal.unregister_slate_post_tick_callback(TOKEN)
    LEVEL.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()


def tick(_delta):
    global RESTART
    try:
        world=EDITOR.get_game_world()
        if RESTART:
            if world is None:
                STATE.clear()
                RESTART=False
                LEVEL.editor_request_begin_play()
            return
        if world is None:return
        now=unreal.GameplayStatics.get_time_seconds(world)
        if now<1:return
        player=unreal.GameplayStatics.get_player_character(world,0)
        assert player and player.get_class().get_name()=='EchoTraversalCharacter'
        movement=player.get_component_by_class(unreal.CharacterMovementComponent)
        if not STATE:
            capsule=player.get_component_by_class(unreal.CapsuleComponent)
            assert capsule.get_scaled_capsule_radius()==42 and capsule.get_scaled_capsule_half_height()==90
            route,contacts=check(world,player)
            x,y,z=route[0]
            assert player.set_actor_location(V(x,y,z+93),False,True)
            movement.stop_movement_immediately()
            STATE.update(route=route,contacts=contacts,index=0,started=now)
            return
        x,y,z=STATE['route'][STATE['index']]
        here=player.get_actor_location()
        dx,dy=x-here.x,y-here.y
        distance=math.hypot(dx,dy)
        assert now-STATE['started']<7,('Could not reach a walking stop',here,(x,y,z))
        assert here.z-z>65,('Player dropped below the room',here,(x,y,z))
        if distance<7 and abs(here.z-z-90)<6 and movement.is_moving_on_ground():
            movement.stop_movement_immediately()
            STATE.update(index=STATE['index']+1,started=now)
            if STATE['index']==len(STATE['route']):
                RUNS.append(dict(run=len(RUNS)+1,contacts=STATE['contacts'],stops=STATE['index']))
                old=sys.argv
                try:
                    sys.argv=['checklist','--checks-passed',str(len(RUNS))]
                    runpy.run_path(str(ROOT/'AI/scripts/mansion_live_checklist.py'),run_name='__main__')
                finally:
                    sys.argv=old
                if len(RUNS)==5:finish()
                else:
                    RESTART=True
                    LEVEL.editor_request_end_play()
        elif distance>.1:
            player.add_movement_input(V(dx/distance,dy/distance,0),min(1.,max(.19,distance/60.)),True)
    except Exception:
        finish(traceback.format_exc())


if '-InstallMansionFitting' in CMD:
    try:
        install()
    except Exception:
        unreal.log_error(traceback.format_exc())
        unreal.SystemLibrary.quit_editor()
else:
    TOKEN=unreal.register_slate_post_tick_callback(tick)
    LEVEL.editor_request_begin_play()
