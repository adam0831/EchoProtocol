import unreal
w=unreal.EditorLevelLibrary.get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Character):
    if 'ShooterNPC' in a.get_class().get_name() and a.get_controller(): a.get_controller().un_possess()
exec(compile(open('D:/Projects/Faultline/Tools/VerifyPickup.py',encoding='utf-8-sig').read(),'VerifyPickup.py','exec'))
exec(compile(open('D:/Projects/Faultline/Tools/VerifyCombat.py',encoding='utf-8-sig').read(),'VerifyCombat.py','exec'))


