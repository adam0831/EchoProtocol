import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir())
ed=unreal.MaterialEditingLibrary
lib=unreal.EditorAssetLibrary
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
rows=[]
for actor in actors:
    if isinstance(actor,(unreal.Light,unreal.PostProcessVolume,unreal.ExponentialHeightFog,unreal.PlayerStart)):
        data=dict(actor=actor.get_actor_label(),type=actor.get_class().get_name(),location=str(actor.get_actor_location()))
        for attr in ('settings','light_component','component','player_start_tag'):
            try:data[attr]=str(actor.get_editor_property(attr))
            except Exception:pass
        rows.append(data)
mat=lib.load_asset('/Game/Assets/PolyHaven/MansionFinishes/Pilot/white_plaster_02/MI_PilotPlaster')
master=lib.load_asset('/Game/Assets/Surfaces/M_Surface_Master')
materials={}
for label,m in [('plaster',mat),('master',master)]:
    result={}
    for kind in ('scalar','vector','texture'):
        names=getattr(ed,f'get_{kind}_parameter_names')(m)
        vals={}
        for name in names:
            if label=='plaster':v=getattr(ed,f'get_material_instance_{kind}_parameter_value')(m,name)
            else:v=getattr(ed,f'get_material_default_{kind}_parameter_value')(m,name)
            vals[str(name)]=str(v)
        result[kind]=vals
    materials[label]=result
(root/'AI/gallery_finish_inspection.json').write_text(json.dumps(dict(actors=rows,materials=materials),indent=2))
unreal.log('[GalleryFinishInspect] Complete')
unreal.SystemLibrary.quit_editor()
