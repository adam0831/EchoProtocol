import json
from pathlib import Path
import os
import unreal

root=Path(unreal.Paths.project_dir()).resolve()
kit=Path.home()/'Downloads'/'BlockoutStarterKit'/'BlockoutStarterKit'
items=[]
def add(asset,x,y,z=0,yaw=0,group='Street',todo='城市街景模組'):
    items.append(dict(asset='SM_BO_'+asset,loc_cm=[x,y,z],yaw=yaw,group=group,replace_with=todo))

for x in range(200,8000,400):
    for y in range(200,6000,400):
        add('Floor_400x400',x,y,-20,todo='柏油／人行鋪面')
for side in (1,-1):
    face=3400 if side==1 else 2600
    for index,left in enumerate((400,3200,6000),1):
        group=('North' if side==1 else 'South')+f'_Shop_{index}'
        for z in (0,300):
            for col in range(4):
                asset=('Wall_Door_400x300' if z==0 else 'Wall_Window_400x300') if col==0 else 'Wall_400x300'
                add(asset,left+200+400*col,face,z,0,group,'兩層店屋臨街門面')
                rear = 'Wall_Door_400x300' if index==2 and col==1 and z==0 else 'Wall_400x300'
                add(rear,left+200+400*col,face+side*2000,z,0,group,'店屋後門' if rear.startswith('Wall_Door') else '店屋後牆')
            for x in (left+10,left+1590):
                for dep in range(200,2000,400):
                    add('Wall_400x300',x,face+side*dep,z,90,group,'店屋側牆')
        for col in range(4):
            for row in range(5):
                x=left+200+400*col
                y=face+side*(200+400*row)
                if col!=1 or row>=2:
                    add('Floor_400x400',x,y,280,0,group,'二樓樓板')
                add('Floor_400x400',x,y,600,0,group,'平屋頂')
        add('Stairs_120x300',left+600,face+side*576,0,90*side,group,'室內樓梯')
for i,x in enumerate(range(780,8000,700)):
    add('Wall_400x300',x,2810 if i%2==0 else 3190,0,90,'Street_Cover','實心街道掩體')
    add('Wall_200x300',x,3290 if i%2==0 else 2710,0,90,'Street_Cover','短掩體')
for x,y in ((2700,5800),(5540,5610),(6900,5800),(2700,200),(5540,390),(6900,200)):
    add('Wall_400x300',x,y,0,90,'Rear_Street','後街視線遮擋')
for y in (5690,310):
    add('Wall_400x300',3800,y,0,0,'Rear_Exits','後門轉角遮擋')
for y in (2900,3450):
    add('Wall_400x300',200,y,0,0,'Spawn_Screen','出生側翼遮擋')
add('Wall_200x300',380,3200,0,90,'Spawn_Screen','出生正面遮擋')
layout=dict(description='信義區商店街；X 0–8000、Y 0–6000 cm；主街 Y 2600–3400；X 2400、5200 為對外巷口。',items=items)
(root/'Layouts'/'block_shopstreet.json').write_text(json.dumps(layout,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

import runpy
runpy.run_path(str(root/'Tools'/'build_sample_layout.py'))


