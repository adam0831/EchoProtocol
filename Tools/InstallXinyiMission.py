import unreal

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world or world.get_name() != 'L_Xinyi_CivicPlaza':
    assert levels.load_level('/Game/Maps/L_Xinyi_CivicPlaza')

placed = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
enemies = [placed[f'Combat | enemy {i:02d}'] for i in range(1, 4)]
cls = unreal.load_class(None, '/Script/Faultline.MissionDirector')
assert cls
director = placed.get('Mission | Rain Aftermath')
if not director:
    director = actors.spawn_actor_from_class(cls, unreal.Vector(), unreal.Rotator())
    director.set_actor_label('Mission | Rain Aftermath')
director.set_editor_property('enemies', enemies)
director.set_editor_property('radio_point', placed['02 | Secure plaza crossing'])
director.set_editor_property('extraction_point', placed['03 | Evacuation rendezvous'])
assert levels.save_current_level()
unreal.log('[MissionSetup] Saved 3 enemies, radio point and extraction point')
