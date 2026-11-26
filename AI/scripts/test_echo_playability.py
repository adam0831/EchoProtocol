"""Exercise real Echo pawn physics and sweep structural meshes in Unreal PIE."""
import json
from pathlib import Path
import unreal

levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actor_editor=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
root=Path(unreal.Paths.project_dir())
assert editor.get_editor_world().get_name()=="L_EchoProtocol_Facility"
scene=[(a.get_actor_label(),a.get_actor_bounds(False),a.get_name()) for a in actor_editor.get_all_level_actors()
       if isinstance(a,unreal.StaticMeshActor) and not a.get_editor_property("hidden") and
       any(t in a.get_actor_label().lower() for t in ("deck","facade","wall","partition","invert","apron","road","parapet","landing"))]
levels.editor_request_begin_play()
state={"time":0.0,"stage":"boot","peak":0,"physics":{},"collision":[]}
v=unreal.Vector

def tick(dt):
    try:
        world=editor.get_game_world()
        if not world:return
        p=unreal.GameplayStatics.get_player_character(world,0)
        if not p:return
        m=p.get_character_movement() if hasattr(p,"get_character_movement") else p.get_component_by_class(unreal.CharacterMovementComponent)
        state["time"]+=dt
        stage=state["stage"]
        if stage=="boot" and state["time"]>1.5:
            c=p.get_component_by_class(unreal.CapsuleComponent)
            state["physics"].update(pawn=p.get_class().get_name(),mode=str(m.movement_mode),
                gravity=m.gravity_scale,radius=c.get_scaled_capsule_radius(),height=2*c.get_scaled_capsule_half_height())
            assert state["physics"]["pawn"]=="EchoTraversalCharacter",state["physics"]
            assert state["physics"]["radius"]==42 and state["physics"]["height"]==180
            assert m.gravity_scale==1 and m.is_moving_on_ground()
            state["base"]=p.get_actor_location().z
            p.try_jump()
            state.update(stage="jump", time=0)
        elif stage=="jump":
            state["peak"]=max(state["peak"],p.get_actor_location().z-state["base"])
            if state["time"]>1.1:
                state["physics"]["jump_cm"]=round(state["peak"],2)
                assert 40<=state["peak"]<=50,state
                assert m.is_moving_on_ground()
                p.set_crouching(True)
                state.update(stage="crouch",time=0)
        elif stage=="crouch" and state["time"]>.25:
            c=p.get_component_by_class(unreal.CapsuleComponent)
            state["physics"]["crouched_height"]=2*c.get_scaled_capsule_half_height()
            assert c.get_scaled_capsule_half_height()<90
            p.set_crouching(False)
            pool=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.StaticMeshActor)
            for label,(center,extent),name in scene:
                axis=min(range(3),key=lambda i:(extent.x,extent.y,extent.z)[i])
                normal=(v(1,0,0),v(0,1,0),v(0,0,1))[axis]
                half=(extent.x,extent.y,extent.z)[axis]
                # Ignore adjacent meshes to prove the intended surface blocks on its own.
                ignored=[a for a in pool if a.get_name()!=name]
                start=center+normal*(half+110)
                stop=center-normal*(half+110)
                hit=unreal.SystemLibrary.capsule_trace_single(world,start,stop,42,90,
                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,False,ignored+[p],unreal.DrawDebugTrace.NONE,True)
                if not hit:
                    state["collision"].append(dict(actor=label,component=name,location=[center.x,center.y,center.z]))
            state["physics"]["surfaces_tested"]=len(scene)
            report()
    except Exception as exc:
        state["error"]=repr(exc)
        report()

def report():
    unreal.unregister_slate_post_tick_callback(handle)
    (root/"AI/echo_playability_audit.json").write_text(json.dumps(state,indent=2)+"\n",encoding="utf-8")
    unreal.log(f"[EchoPhysics] {state['physics']} misses={len(state['collision'])} error={state.get('error')}")
    levels.editor_request_end_play()
    unreal.SystemLibrary.quit_editor()

handle=unreal.register_slate_post_tick_callback(tick)
