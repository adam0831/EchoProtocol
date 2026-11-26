import unreal,json
w=unreal.EditorLevelLibrary.get_game_world()
c=unreal.GameplayStatics.get_player_character(w,0)
result={'player_actor':c.get_name(),'player_hp':c.get_editor_property('Current HP'),'enemies':[]}
weapon=c.get_editor_property('Current Weapon')
result['bullets']=weapon.get_editor_property('Current Bullets') if weapon else None
for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Character):
    if 'ShooterNPC' in a.get_class().get_name(): result['enemies'].append({'name':a.get_name(),'hp':a.get_editor_property('Current HP')})
json.dump(result,open('D:/Projects/Faultline/Saved/CombatQA.json','w'),indent=2)
unreal.log('[CombatQA] '+str(result))
