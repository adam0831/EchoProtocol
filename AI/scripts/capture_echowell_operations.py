"""Capture every room on the reviewed plan from approximately player eye height."""
import json
import math
import re
from pathlib import Path
import unreal

root=Path(unreal.Paths.project_dir())
data=json.loads((root/'docs/floorplans/echowell_plan.json').read_text(encoding='utf-8'))['plans']
scene=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_name()=='L_EchoProtocol_Operations'
folder_arg=re.search(r'-EchoShotSet=([\w-]+)',unreal.SystemLibrary.get_command_line())
out=root/'AI/screenshots'/(folder_arg[1] if folder_arg else 'echowell_operations')
out.mkdir(parents=True,exist_ok=True)
passages={('Ground','vest'):(2430,82,170,90),('Ground','lobby'):(2300,390,170,63),
          ('Ground','receive'):(3800,920,170,213),('B1','plant'):(710,1790,-230,102),
          ('B1','switch'):(1570,1170,-230,-100),('L2','northoffice'):(760,1740,570,105),
          ('L3','server'):(430,1830,988,72),('L3','noc'):(1580,2070,968,90),
          ('Ground','sw'):(205,365,170,0),('Ground','ne'):(3015,2660,170,5),
          ('Roof','pad'):(750,1160,1370,22),('Roof','ne'):(3080,2450,1370,51),
          ('Roof','sw'):(410,746,1370,222),('Roof','roofdeck'):(2800,1450,1370,65),
          ('Site','building'):(3500,-835,170,117),('Site','front'):(2430,-680,170,90),
          ('Site','drain'):(-1750,1500,-230,0),('Site','alley'):(2070,4030,170,-90),
          ('Site','loading'):(5600,950,170,180),('Site','power'):(5660,2510,170,22)}
views=[]
for floor,plan in data.items():
    rooms=list(reversed(plan['rooms'])) if floor=='Roof' else plan['rooms']
    for number,room in enumerate(rooms,1):
        x0,y0,x1,y1=room['rect']
        x=x0+min(140,(x1-x0)*.2);y=y0+min(150,(y1-y0)*.21)
        yaw=math.degrees(math.atan2((y1+y0)/2-y,(x1+x0)/2-x))
        x,y,z,yaw=passages.get((floor,room['key']),(x,y,plan['z']+170,yaw))
        slug=re.sub(r'[^a-z0-9]+','-',room['title'].lower()).strip('-')
        name=f'{floor}-{number:02d}-{slug}.png'
        views.append(dict(floor=floor,room=room['title'],key=room['key'],plan_number=number,camera_cm=[x,y,z],yaw=yaw,file=name))

selected=re.search(r'-EchoShotFloor=(\w+)',unreal.SystemLibrary.get_command_line())
keys=re.search(r'-EchoShotKeys=([\w,]+)',unreal.SystemLibrary.get_command_line())
selected_keys=keys[1].split(',') if keys else []
queue=[view for view in views if (not selected or view['floor']==selected[1]) and
       (not selected_keys or view['key'] in selected_keys)]
assert queue, 'No screenshots match the requested floor'
state={'index':0,'elapsed':0.0,'camera':None,'output':None,'busy':False}


def tick(dt):
    if state['busy']:
        return
    state['busy']=True
    try:
        capture_next(dt)
    finally:
        state['busy']=False


def capture_next(dt):
    state['elapsed']+=dt
    if state['camera']:
        if not state['output'].is_file():
            if state['elapsed']<24: return
            unreal.log_error(f"[EchowellShots] Capture timeout for {state['output'].name}")
            unreal.unregister_slate_post_tick_callback(handle)
            unreal.SystemLibrary.quit_editor()
            return
        camera=state['camera']
        state['camera']=None
        scene.destroy_actor(camera)
        unreal.log(f"[EchowellShots] Captured {state['output'].name}")
    if state['index']==len(queue):
        assert all((out / view['file']).is_file() for view in views)
        (out/'index.json').write_text(json.dumps(views,indent=2)+'\n',encoding='utf-8')
        unreal.unregister_slate_post_tick_callback(handle)
        unreal.SystemLibrary.quit_editor()
        return
    if state['elapsed']<(4.0 if state['index']==0 else 1.20): return
    view=queue[state['index']];target=out/view['file'];target.unlink(missing_ok=True)
    camera=scene.spawn_actor_from_class(unreal.CameraActor,unreal.Vector(*view['camera_cm']),
        unreal.Rotator(pitch=4 if view['key'] in ('building','alley') else -2,yaw=view['yaw']),transient=True)
    state.update(index=state['index']+1,elapsed=0.0,output=target,camera=camera)
    unreal.AutomationLibrary.take_high_res_screenshot(1280,720,str(target),camera,delay=.36)


handle=unreal.register_slate_post_tick_callback(tick)
