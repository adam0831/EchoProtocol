import unreal
w=unreal.EditorLevelLibrary.get_game_world()
c=unreal.GameplayStatics.get_player_character(w,0)
pc=unreal.GameplayStatics.get_player_controller(w,0)
weapon=c.get_editor_property('Current Weapon')
unreal.log('[CombatQA] Bullets after mouse fire='+str(weapon.get_editor_property('Current Bullets'))+' player tags='+str(c.tags))
npc=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Character) if 'ShooterNPC' in a.get_class().get_name())
npc.get_component_by_class(unreal.CharacterMovementComponent).disable_movement()
npc.set_actor_location(c.get_actor_location()+unreal.Vector(600,0,0),False,False)
cam=unreal.GameplayStatics.get_player_camera_manager(w,0)
pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(cam.get_camera_location(),npc.get_actor_location()+unreal.Vector(0,0,35)))
unreal.log('[CombatQA] Target='+npc.get_name()+' HP='+str(npc.get_editor_property('Current HP')))

