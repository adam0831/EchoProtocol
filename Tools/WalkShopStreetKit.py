import unreal

levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert levels.load_level('/Game/Maps/L_Xinyi_ShopStreet')
levels.editor_request_begin_play()
state=dict(index=0,leg=-1,world_time=0,started=0)
def tick(dt):
    try:
        world=editor.get_game_world()
        if not world:
            return
        player=unreal.GameplayStatics.get_player_character(world,0)
        if not player:
            return
        state['world_time']+=dt
        if state['world_time']<1:
            return
        i=state['index']
        leg=state['leg']
        if leg==-1:
            n=0
            for x in range(30,4001,200):
                for y in range(2610,3400,65):
                    for yy in range(2610,3400,65):
                        hit=unreal.SystemLibrary.line_trace_single(world,unreal.Vector(x,y,170),unreal.Vector(x+4000,yy,170),
                            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[player],unreal.DrawDebugTrace.NONE,False)
                        assert hit,(x,y,yy)
                        n+=1
            unreal.log(f'[KitWalk] {n} sampled 40 m sightlines blocked')
            def blocked(a,b):
                return unreal.SystemLibrary.line_trace_single(world,unreal.Vector(*a,170),unreal.Vector(*b,170),
                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[player],unreal.DrawDebugTrace.NONE,False)
            rear_count=0
            for band in (range(25,590,45),range(5415,6000,45)):
                for x in range(25,2001,125):
                    for y in band:
                        for yy in band:
                            assert blocked((x,y),(x+6000,yy)), ('rear sightline',x,y,yy)
                            rear_count+=1
            for source in ((250,100),(250,5900),(7900,3230),(1500,3230)):
                assert blocked(source,(170,3230)), ('spawn sightline',source)
            unreal.log(f'[KitWalk] {rear_count} rear sightlines blocked at 60 m; four spawn approaches blocked')
            barriers = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor)
                        if unreal.Name("ShopStreetArt") in a.tags and
                        "ConcreteRoadBarrier02" in a.get_component_by_class(unreal.StaticMeshComponent)
                        .get_editor_property("static_mesh").get_name()]
            if barriers:
                assert len(barriers) == 6, len(barriers)
                for barrier in barriers:
                    center, extent = barrier.get_actor_bounds(True)
                    assert abs(center.z - extent.z) < 0.2, barrier
                    start = unreal.Vector(center.x + 65, center.y, 45)
                    end = unreal.Vector(center.x - 5, center.y, 45)
                    for profile in ("Pawn", "Projectile"):
                        args = (world, start, end, unreal.Name(profile), False)
                        assert unreal.SystemLibrary.line_trace_single_by_profile(
                            *args, [player], unreal.DrawDebugTrace.NONE, False), (barrier, profile)
                        assert not unreal.SystemLibrary.line_trace_single_by_profile(
                            *args, [player, barrier], unreal.DrawDebugTrace.NONE, False), (barrier, profile)
                unreal.log("[KitWalk] All six art barriers grounded and block Pawn and Projectile profiles")
            state['leg']=leg=0
        if i==13:
            unreal.log('[KitWalk] PASS six front doors and stairs, two alleys, two rear exits, two spawn exits and full main street')
            unreal.unregister_slate_post_tick_callback(handle)
            levels.editor_request_end_play()
            return
        side=1 if i<3 or i==8 else -1
        x=(400,3200,6000)[i%3]
        face=3400 if side==1 else 2600
        alley=6<=i<8
        ax=(2400,5200)[i%2]
        rear=i in (8,9)
        spawn=i in (10,11)
        main_street=i==12
        if rear:
            waypoints=[(4100,face+side*1550),(3800,face+side*1550),(3800,face+side*2130),
                       (4110,face+side*2130),(4110,face+side*2270)]
        if spawn:
            waypoints=[(245,3370),(460,3370),(590,3300)] if i==10 else [(235,3010),(500,3010),(590,3060)]
        if main_street:
            waypoints=[]
            for index, cover_x in enumerate(range(780,8000,700)):
                lane_y=3100 if index%2==0 else 2900
                waypoints.extend(((cover_x-140,lane_y),(cover_x+140,lane_y)))
            waypoints.append((7920,3100))
        if leg==0:
            player.get_component_by_class(unreal.CharacterMovementComponent).stop_movement_immediately()
            start=unreal.Vector(ax,100,94) if alley else unreal.Vector(x+200,face-side*90,94)
            if rear:
                start=unreal.Vector(4100,face+side*1250,94)
            if spawn:
                start=unreal.Vector(170,3230,94)
            if main_street:
                start=unreal.Vector(590,3100,94)
            player.set_actor_location(start,False,True)
            state['target']=unreal.Vector(ax,5900,0) if alley else unreal.Vector(x+200,face+side*220,0)
            if rear or spawn or main_street:
                state['target']=unreal.Vector(*waypoints[0],0)
            state['leg']=leg=1
            state['started']=state['world_time']
        target=state['target']
        p=player.get_actor_location()
        delta=unreal.Vector(target.x-p.x,target.y-p.y,0)
        assert state['world_time']-state['started']<(35 if main_street else 25), (i,leg,p,target)
        if delta.length()<24:
            if rear or spawn or main_street:
                if leg<len(waypoints):
                    state['target']=unreal.Vector(*waypoints[leg],0)
                    state['leg']+=1
                else:
                    unreal.log(f'[KitWalk] Route {i+1} reached {p}')
                    state['index']+=1
                    state['leg']=0
                return
            if not alley and leg==1:
                state['target']=unreal.Vector(x+600,face+side*220,0)
                state['leg']=2
            elif not alley and leg==2:
                state['target']=unreal.Vector(x+600,face+side*1100,0)
                state['leg']=3
            else:
                assert alley or p.z>380, (i,p)
                unreal.log(f'[KitWalk] Route {i+1} reached {p}')
                state['index']+=1
                state['leg']=0
            return
        player.add_movement_input(delta/delta.length(),1,True)
    except Exception as error:
        unreal.log_error('[KitWalk] FAIL '+repr(error))
        unreal.unregister_slate_post_tick_callback(handle)
        levels.editor_request_end_play()
handle=unreal.register_slate_post_tick_callback(tick)


