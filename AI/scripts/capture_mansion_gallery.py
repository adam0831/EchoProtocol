"""Matched eye-height game views, temporary unsaved camera only."""
from pathlib import Path
import re
import runpy
import unreal

stage = re.search(r'-GalleryStage=(\w+)',unreal.SystemLibrary.get_command_line())[1]
folder = Path(unreal.Paths.project_dir())/'AI/references/mansion-guest-gallery'
folder.mkdir(parents=True,exist_ok=True)
runpy.run_path(str(Path(unreal.Paths.project_dir())/'AI/export_asset_manifest.py'),run_name='__main__')
views = [('connection',(1000,850,165),(1000,1200,150)),
         ('west',(2290,1150,165),(150,1150,165)),
         ('east',(160,1150,165),(2250,1150,165)),
         ('return',(1000,1200,165),(1000,740,150))]
if stage in ('ceiling','joins','frames','ceilingfinish','wallfinish','lighting','lightcheck'):
    views += [('ceiling_corner',(70,1065,165),(280,1260,355)),
              ('bridge_join',(1100,1150,165),(1420,1000,355))] if stage!='frames' else [
              ('small_frame',(150,1180,165),(150,1000,145)),
              ('service_frame',(2240,1150,165),(2400,1150,155))]
if stage in ('furniture','details','comparison'):
    views += [('cabinet',(1040,1100,165),(770,1260,70)),
              ('seating',(1960,1210,165),(1550,1040,65))]
if stage.startswith('study') and stage != 'study':
    folder=Path(unreal.Paths.project_dir())/'AI/references/mansion-study'
    views=[('threshold',(770,400,165),(300,400,30)),
           ('towards_hall',(160,480,165),(685,400,20)),
           ('slab',(320,-250,530),(320,345,0))]
    if stage in ('studynorth','studyeast','studysouth','studywest','studyceiling'):
        views=[('north',(190,225,165),(385,695,145)),
               ('east',(280,530,165),(620,405,135)),
               ('south',(450,475,165),(270,-10,145))]
    if stage=='studywest':views[0]=('west',(465,545,165),(0,390,155))
    if stage=='studyceiling':views[0]=('ceiling',(395,425,165),(30,100,340))
    if stage in ('studybeforedoor','studydoor'):
        views=[('east',(280,530,165),(620,405,135)),
               ('from_hall',(850,400,165),(420,400,135)),
               ('threshold',(755,440,165),(590,400,0))]
    if stage=='studyedgefloor':
        views=[('south',(400,170,165),(255,5,5)),
               ('north',(415,510,165),(253,689,5)),
               ('threshold',(770,400,165),(555,400,2))]
    if stage=='studyedgewalls':
        views=[('southwest',(220,280,165),(10,2,140)),
               ('northwest',(220,410,165),(10,690,140)),
               ('northeast',(410,410,165),(590,689,140))]
    if stage=='studyedgetop':
        views=[('southwest',(395,425,165),(30,15,350)),
               ('northwest',(320,415,165),(20,685,350)),
               ('northeast',(295,420,165),(585,685,350))]
    if stage.startswith('studywindow'):
        views=[('south',(450,475,165),(270,-10,145)),
               ('west',(465,545,165),(0,390,155)),
               ('from_hall',(850,400,165),(420,400,135))]
    if stage.startswith('studyfinish'):
        detail=('floor',(430,400,165),(230,330,15)) if stage=='studyfinishfloor' else (
            ('ceiling',(395,425,165),(30,100,340)) if stage=='studyfinishceiling' else
            ('north',(430,320,165),(250,685,140)))
        views=[('south',(450,475,165),(270,-10,145)),('west',(465,545,165),(0,390,155)),detail]
    if stage in ('studyfurniture','studydetails','studylight','studylightcheck','studymatch'):
        views=[('from_door',(555,400,165),(210,205,120)),
               ('reading',(455,470,165),(115,520,85)),
               ('writing',(365,355,165),(215,180,81))]
files = [folder/f'{stage}_{name}.png' for name,*_ in views]
for file in files:
    file.unlink(missing_ok=True)
camera = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.CameraActor,unreal.Vector())
camera.get_component_by_class(unreal.CameraComponent).set_field_of_view(78)
index,elapsed,waiting = 0,0.,False
def tick(delta):
    global index,elapsed,waiting
    elapsed += delta
    if elapsed < 5:
        return
    if waiting and files[index].is_file():
        index += 1
        waiting = False
    if index == len(views) or elapsed > 80:
        unreal.log(f'[GalleryShots] {stage} {index} of {len(views)}')
        unreal.unregister_slate_post_tick_callback(callback)
        unreal.SystemLibrary.quit_editor()
        return
    if not waiting:
        _,loc,target = views[index]
        a,b = unreal.Vector(*loc),unreal.Vector(*target)
        camera.set_actor_location(a,False,True)
        camera.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a,b),False)
        waiting = True
        unreal.AutomationLibrary.take_high_res_screenshot(1440,900,str(files[index]),camera,delay=1.25)
callback = unreal.register_slate_post_tick_callback(tick)
