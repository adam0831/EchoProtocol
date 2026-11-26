"""Join the surveyed service approach to the first fitted facade bay."""
import json
from pathlib import Path
import runpy
import traceback
import unreal

ROOT=Path(unreal.Paths.project_dir())
AI=ROOT/'AI'
tools=runpy.run_path(str(AI/'scripts/fit_mansion_ditch_crossing.py'),run_name='mansion_approach_components')
LIB=tools['LIB']
ACTORS=tools['ACTORS']
LEVELS=tools['LEVELS']
EDITOR=tools['EDITOR']
V=unreal.Vector


def place(mesh,location,label,yaw=0,role='ServiceStructure'):
    a=tools['place'](mesh,V(*location),unreal.Rotator(yaw=yaw),label,role)
    a.tags=['MansionE2Fit',role]
    a.set_folder_path('Mansion/Service entrance E2')
    return a


def fit():
    world=EDITOR.get_editor_world()
    assert world.get_name()=='L_EchoProtocol_Mansion_Landscape'
    for a in ACTORS.get_all_level_actors():
        if 'MansionE2Fit' in [str(t) for t in a.tags]:
            assert ACTORS.destroy_actor(a)
    starts=unreal.GameplayStatics.get_all_actors_of_class(world,unreal.PlayerStart)
    assert len(starts)==1,starts
    starts[0].set_editor_property('player_start_tag','Lobby')
    a=ACTORS.spawn_actor_from_class(unreal.PlayerStart,V(4100,1150,75),unreal.Rotator(yaw=180))
    a.set_actor_label('E2 approach review start')
    a.set_folder_path('Mansion/Service entrance E2')
    a.set_editor_property('player_start_tag','E2')
    a.tags=['MansionE2Fit','ServiceStart']
    landing=tools['structure_mesh']('SM_Mansion_E2_Landing')
    bay=tools['structure_mesh']('SM_Mansion_E2_FacadeBay','Plaster')
    place(landing,(3400,1000,0),'E2 service landing')
    place(bay,(3400,1000,0),'E2 first facade bay')
    results=[]
    for part,yaw,y in (('Frame',90,1150),('Left',180,1075),('Right',0,1225)):
        # The same native-width door opens into the vestibule at E2.
        name=f'SM_Mansion_WideDoor{part}'
        path=f'/Game/Assets/PolyHaven/MansionBasement/Doors/{name}'
        mesh=LIB.load_asset(path)
        assert mesh and LIB.get_metadata_tag(mesh,'AI_License')=='CC0-1.0',path
        leaf=place(mesh,(3600,y,0),f'E2 door {part}',yaw,part)
        if part!='Frame':
            leaf.get_component_by_class(unreal.StaticMeshComponent).set_mobility(unreal.ComponentMobility.MOVABLE)
        results.append(dict(part=part,path=mesh.get_path_name(),pos=[3600,y,0],yaw=yaw))
    assert LEVELS.save_current_level()
    (AI/'mansion_e2_service_fit.json').write_text(json.dumps(dict(map=world.get_name(),opening_cm=180,
                         parts=results,landing_x_cm=[3400,3920],start=[4100,1150,75]),indent=2)+'\n',encoding='utf-8')
    runpy.run_path(str(AI/'export_asset_manifest.py'),run_name='__main__')
    unreal.log('[MansionE2] Saved fitted service bay')


try:
    fit()
except Exception:
    unreal.log_error(traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
