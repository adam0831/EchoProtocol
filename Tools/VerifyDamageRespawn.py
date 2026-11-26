import unreal,time,json
w=unreal.EditorLevelLibrary.get_game_world()
c=unreal.GameplayStatics.get_player_character(w,0)
npc=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Character) if a.get_name()=='BP_ShooterNPC_C_0')
result={'enemy_hp_after_mouse_shot':npc.get_editor_property('Current HP'),'ammo_after_mouse_shot':c.get_editor_property('Current Weapon').get_editor_property('Current Bullets'),'old_player':c.get_name()}
unreal.log('[CombatQA] '+str(result))
unreal.GameplayStatics.apply_damage(c,1000.0,npc.get_controller(),npc,unreal.DamageType)
started=time.monotonic()
def check(dt):
    if time.monotonic()-started<8: return
    unreal.unregister_slate_post_tick_callback(handle)
    new=unreal.GameplayStatics.get_player_character(w,0)
    result['respawned_player']=new.get_name() if new else None
    result['respawn_changed_actor']=bool(new and new.get_name()!=result['old_player'])
    if new:
        result['respawn_hp']=new.get_editor_property('Current HP')
    json.dump(result,open('D:/Projects/Faultline/Saved/CombatQA.json','w'),indent=2)
    unreal.log('[CombatQA] '+str(result))
handle=unreal.register_slate_post_tick_callback(check)
