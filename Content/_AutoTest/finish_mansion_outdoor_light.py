"""Compare matched exterior frames with softer daylight on the Windows mansion."""

import json
from pathlib import Path
import re

import unreal


ROOT=Path(unreal.Paths.project_dir())
MODE=re.search(r'-MansionExterior=(\w+)',unreal.SystemLibrary.get_command_line())[1]
MAP='/Game/Maps/L_EchoProtocol_Mansion_Landscape'
EDITOR=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
ACTORS=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
V=unreal.Vector
WORLD=EDITOR.get_editor_world()
assert WORLD.get_name()==MAP.rsplit('/',1)[-1]
FOLDER=ROOT/'AI/references/mansion-landscape'
VIEWS=(
    ('front',(1590,-2850,164),(1480,70,167)),
    ('pool',(-2050,3420,155),(-1050,4218,110)),
    ('ditch',(5570,1460,4),(5225,1750,-304)),
    ('culvert',(5410,1513,-135),(5094,1565,-262)),
    ('helipad',(4210,4435,141),(5330,4760,-20)),
    ('roof',(1880,930,915),(1880,-2680,306)),
)
FLOOR_VIEWS=(
    ('basement',(3400,2090,-195),(3215,1935,-280)),
    ('entry',(1190,810,165),(960,10,84)),
    ('upstairs',(515,855,545),(230,410,498)),
    ('roof',(2930,2210,905),(3520,2460,820)),
)
TRANSLUCENT_MESHES={
    'electric_stove','NearbyModernHouse','korean_fire_extinguisher_01_1k','SM_PH_StudyWindowDouble01',
    'SM_PH_UpperWindow','SM_UrbanApartmentsFacade_WindowCenteredLarge01','MansionGuardBooth','WineBottles',
}


def settings():
    sun_actor,=[actor for actor in ACTORS.get_all_level_actors() if actor.get_actor_label()=='Estate daylight']
    sky_actor,=[actor for actor in ACTORS.get_all_level_actors() if actor.get_actor_label()=='Estate sky fill']
    sun=sun_actor.get_component_by_class(unreal.DirectionalLightComponent)
    sky=sky_actor.get_component_by_class(unreal.SkyLightComponent)
    info={'sun':float(sun.get_editor_property('intensity')),'source_angle':float(sun.get_editor_property('light_source_angle')),
          'sky':float(sky.get_editor_property('intensity')),'hdr':sky.get_editor_property('cubemap').get_path_name()}
    assert 'puresky' in info['hdr']
    (FOLDER/f'daylight_{MODE}.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
    return sun,sky


sun,sky=settings()
if MODE=='glass':
    fixed=[]
    for actor in ACTORS.get_all_level_actors():
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            mesh=component.static_mesh
            if not mesh:continue
            conflicting=mesh.get_name() in TRANSLUCENT_MESHES
            conflicting=conflicting or any(
                (material:=component.get_material(index)) and material.get_name()=='M_MonitoringFluorescentDiffuser'
                for index in range(component.get_num_materials()))
            if conflicting:
                component.set_editor_property('disallow_nanite',True)
                fixed.append((actor.get_actor_label(),mesh.get_name()))
    assert fixed
    (FOLDER/'map_translucency_fixes.json').write_text(json.dumps(fixed,indent=2)+'\n',encoding='utf-8')
    assert unreal.EditorLoadingAndSavingUtils.save_map(WORLD,MAP)
    unreal.log(f'[MansionExterior] Saved glass rendering fixes for {len(fixed)} components.')
    unreal.SystemLibrary.quit_editor()
if MODE in ('preview','install'):
    sun.set_editor_property('intensity',2350.)
    sun.set_editor_property('light_source_angle',18.)
    sky.set_editor_property('intensity',1.24)
    sky.recapture_sky()
    if MODE=='install':
        assert unreal.EditorLoadingAndSavingUtils.save_map(WORLD,MAP)
        unreal.log('[MansionExterior] Saved softer daylight.')
        unreal.SystemLibrary.quit_editor()


def capture():
    views=FLOOR_VIEWS if MODE=='floors' else VIEWS
    camera=ACTORS.spawn_actor_from_class(unreal.CameraActor,V(*views[0][1]))
    camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(84)
    paths=[FOLDER/f'daylight_{MODE}_{key}.png' for key,*_ in views]
    for path in paths:path.unlink(missing_ok=True)
    index=0
    waiting=0.
    queued=False

    def tick(dt):
        nonlocal index,waiting,queued
        waiting+=dt
        if waiting>65:
            unreal.log_error(f'[MansionExterior] Capture incomplete at {paths[index].name}.')
            unreal.unregister_slate_post_tick_callback(token)
            unreal.SystemLibrary.quit_editor()
            return
        if waiting>(7 if index==0 else 3) and not queued:
            _,point,target=views[index]
            camera.set_actor_location(V(*point),False,False)
            camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(V(*point),V(*target)),False)
            unreal.AutomationLibrary.take_high_res_screenshot(1440,810,str(paths[index]),camera,delay=.5)
            queued=True
        if paths[index].is_file():
            index+=1
            waiting=0.
            queued=False
        if index==len(paths):
            unreal.log(f'[MansionExterior] Captured {len(paths)} matching {MODE} views.')
            unreal.unregister_slate_post_tick_callback(token)
            unreal.SystemLibrary.quit_editor()

    token=unreal.register_slate_post_tick_callback(tick)


if MODE not in ('install','glass'):capture()
