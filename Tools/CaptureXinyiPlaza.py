import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
controller = unreal.GameplayStatics.get_player_controller(world, 0)
assert pawn and controller
pawn.set_actor_location(unreal.Vector(450, -7350, 90), False, True)
controller.set_control_rotation(unreal.Rotator(pitch=2, yaw=31, roll=0))
unreal.SystemLibrary.execute_console_command(world, 'HighResShot 1600x900 filename=D:/Projects/Faultline/Saved/Screenshots/Xinyi-Plaza-Gameplay.png')
