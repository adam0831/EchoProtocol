from pathlib import Path
import unreal,re
stage=re.search(r'-UpperStage=(\w+)',unreal.SystemLibrary.get_command_line())[1]
folder=Path(unreal.Paths.project_dir())/'AI/references/mansion-upstairs'
views=[('stairs',(1110,930,165),(1400,570,220)),('landing',(1480,950,545),(1280,600,450))]
if stage!='access':views += [('gallery',(200,1150,545),(2200,1150,520)),('lounge',(2110,1390,545),(2170,1900,460)),('lounge_reverse',(2260,2170,545),(2050,1650,460)),('connection',(1470,1070,545),(1410,900,490))]
files=[folder/f'{stage}_{n}.png' for n,*_ in views]
for f in files:f.unlink(missing_ok=True)
cam=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.CameraActor,unreal.Vector())
cam.get_component_by_class(unreal.CameraComponent).set_field_of_view(78)
index=0;elapsed=0.;waiting=False
def tick(dt):
 global index,elapsed,waiting
 elapsed+=dt
 if elapsed<5:return
 if waiting and files[index].exists():index+=1;waiting=False
 if index==len(views) or elapsed>85:
  unreal.log(f'[UpperShots] {stage} {index}/{len(views)}');unreal.unregister_slate_post_tick_callback(callback);unreal.SystemLibrary.quit_editor();return
 if not waiting:
  _,a,b=views[index];a,b=unreal.Vector(*a),unreal.Vector(*b)
  cam.set_actor_location(a,False,True);cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a,b),False)
  unreal.AutomationLibrary.take_high_res_screenshot(1440,900,str(files[index]),cam,delay=1.25);waiting=True
callback=unreal.register_slate_post_tick_callback(tick)
