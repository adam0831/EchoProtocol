import unreal
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actors=sub.get_all_level_actors()
pick=next(a for a in actors if a.get_actor_label()=='Faultline | starter rifle')
start=next(a for a in actors if isinstance(a,unreal.PlayerStart))
start.set_editor_property('tags', [unreal.Name('BLUE'), unreal.Name('RED')])
start.set_actor_location(unreal.Vector(-5000,-6000,120),False,False)
start.set_actor_rotation(unreal.Rotator(pitch=0,yaw=0,roll=0),False)
pick.set_actor_location(unreal.Vector(-4750,-6000,0),False,False)
cls=unreal.load_class(None,'/Game/Variant_Shooter/Blueprints/AI/BP_ShooterNPC.BP_ShooterNPC_C')
for i,(x,y) in enumerate([(-3100,-6000),(-2400,-5300),(-1800,-6500)]):
    label='Combat | enemy %02d' % (i+1)
    a=next((a for a in actors if a.get_actor_label()==label),None)
    if not a:
        a=sub.spawn_actor_from_class(cls,unreal.Vector(x,y,110),unreal.Rotator(pitch=0,yaw=180,roll=0))
        a.set_actor_label(label)
    unreal.log('[Combat] Spawned '+label)
nav=next((a for a in actors if isinstance(a,unreal.NavMeshBoundsVolume)),None)
if not nav:
    unreal.SystemLibrary.execute_console_command(world,'BRUSH ADDVOLUME CLASS=/Script/NavigationSystem.NavMeshBoundsVolume')
    nav=next((a for a in sub.get_all_level_actors() if isinstance(a,unreal.NavMeshBoundsVolume)),None)
if nav:
    nav.set_actor_label('Combat | navigation bounds')
    nav.set_actor_location(unreal.Vector(-2500,-5000,250),False,False)
    nav.set_actor_scale3d(unreal.Vector(40,35,8))
    unreal.log('[Combat] Navigation bounds '+str(nav.get_actor_bounds(False)))
unreal.SystemLibrary.execute_console_command(world,'MAP REBUILD')
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log('[Combat] Saved initial encounter')

