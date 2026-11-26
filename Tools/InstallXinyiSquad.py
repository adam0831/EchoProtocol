import unreal

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert levels.load_level('/Game/Maps/L_Xinyi_CivicPlaza')
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
placed = {a.get_actor_label(): a for a in actors.get_all_level_actors()}
director = placed['Mission | Rain Aftermath']
npc = unreal.load_class(None, '/Game/Variant_Shooter/Blueprints/AI/BP_ShooterNPC.BP_ShooterNPC_C')
controller = unreal.load_class(None, '/Script/AIModule.AIController')
allies = []
for i, y in enumerate((-6420, -5580)):
    label = f'Squad | Ally {i + 1}'
    ally = placed.get(label) or actors.spawn_actor_from_class(npc, unreal.Vector(-5480,y,105), unreal.Rotator())
    ally.set_actor_label(label)
    ally.set_folder_path('Mission/Squad')
    ally.set_editor_property('ai_controller_class', controller)
    ally.set_editor_property('auto_possess_ai', unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
    ally.set_editor_property('tags', [unreal.Name('Player'), unreal.Name('SquadAlly')])
    allies.append(ally)
for name, actor in placed.items():
    if name in {f'Squad | Cover {i}-{j}' for i in (1, 2) for j in (1, 2, 3)}:
        assert actors.destroy_actor(actor)
# Reposition two existing barriers without introducing or resizing meshes.
for label, y in (('Road barrier 01', -6420), ('Road barrier 02', -5580)):
    barrier = placed[label]
    barrier.set_actor_location(unreal.Vector(-5000, y, barrier.get_actor_location().z), False, False)
director.set_editor_property('allies', allies)
director.set_editor_property('covers', [a for name,a in placed.items() if name.startswith(('Road barrier', 'Cover planter', 'Tower', 'Mall mass', 'Transit hub mass'))])
nav = placed['Combat | navigation bounds']
nav.set_actor_location(unreal.Vector(0,-1500,250),False,False)
nav.set_actor_scale3d(unreal.Vector(67,65,8))
director.rebuild_mission_navigation()
assert levels.save_current_level()
unreal.log('[SquadSetup] Saved two allies, existing cover references and expanded navigation')





