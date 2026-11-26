import unreal
w=unreal.EditorLevelLibrary.get_game_world()
c=unreal.GameplayStatics.get_player_character(w,0)
assert c
p=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Actor) if 'ShooterPickup' in a.get_class().get_name())
v=p.get_actor_location()
c.set_actor_location(unreal.Vector(v.x,v.y,88.15),True,False)
unreal.log('[CombatQA] Overlap weapon='+str(c.get_editor_property('Current Weapon')))
