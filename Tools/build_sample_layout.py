import json
from pathlib import Path
import unreal

root=Path(unreal.Paths.project_dir()).resolve()
kit=Path.home()/'Downloads'/'BlockoutStarterKit'/'BlockoutStarterKit'
items=json.loads((root/'Layouts'/'block_shopstreet.json').read_text(encoding='utf-8'))['items']
# Run the starter kit builder against the shop JSON in the current map.
levels=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
path='/Game/Maps/L_Xinyi_ShopStreet'
assert levels.load_level(path)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for actor in actors.get_all_level_actors():
    if isinstance(actor,unreal.StaticMeshActor) and (unreal.Name('ShopStreetLayout') in actor.tags or unreal.Name('Blockout') in actor.tags):
        assert actors.destroy_actor(actor)
script=(kit/'build_sample_layout.py').read_text(encoding='utf-8')
script=script.replace('os.path.join(KIT_DIR, "sample_layout.json")','SHOP_LAYOUT_FILE')
# ActorFactory for mesh objects is unavailable in some commandlet builds.
script=script.replace('spawn_actor_from_object(\n            mesh,','spawn_actor_from_class(\n            unreal.StaticMeshActor,')
script=script.replace('        group = it.get','        component = actor.get_component_by_class(unreal.StaticMeshComponent)\n        component.set_static_mesh(mesh)\n        component.set_collision_profile_name("BlockAll")\n        group = it.get')
assert 'spawn_actor_from_class' in script
exec(compile(script,str(kit/'build_sample_layout.py'),'exec'),
     dict(__file__=str(kit/'build_sample_layout.py'),SHOP_LAYOUT_FILE=str(root/'Layouts'/'block_shopstreet.json')))
for actor in actors.get_all_level_actors():
    label=actor.get_actor_label()
    if unreal.Name("TODO:店屋側牆") in actor.tags:
        group = str(actor.get_folder_path()).rsplit("/", 1)[-1]
        side = 1 if group.startswith("North_Shop_") else -1
        front = 3400 if side == 1 else 2600
        position = actor.get_actor_location()
        depth = round((position.y - front) * side)
        if depth in (200, 1800):
            position.y += side * (5 if depth == 200 else -5)
            actor.set_actor_scale3d(unreal.Vector(0.975, 1, 1))
            assert actor.set_actor_location(position, False, False)
    if label.startswith('Alley '):
        x=2400 if ' A ' in label else 5200
        p=actor.get_actor_location()
        actor.set_actor_location(unreal.Vector(x,p.y,p.z),False,False)
    if isinstance(actor, unreal.PlayerStart) and label=='Shop Street start':
        actor.set_actor_location(unreal.Vector(170,3230,110),False,False)
    if label=='Player-02':
        actor.set_actor_location(unreal.Vector(600,3100,170),False,False)
    if label=='Player-03':
        actor.set_actor_location(unreal.Vector(1000,3620,170),False,False)
assert levels.save_current_level()
unreal.log('[ShopKit] Saved '+str(len(items))+' kit modules')




