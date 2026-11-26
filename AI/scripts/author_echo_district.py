"""Build measured street infrastructure and industrial district modules in Blender."""
from pathlib import Path
import sys
import bpy

kit_file=Path(__file__).with_name("author_echo_architecture.py")
head=kit_file.read_text(encoding="utf-8-sig").split("for reverse in (False, True):",1)[0]
exec(compile(head,str(kit_file),"exec"))


def piece(name,x,y,z,w,d,h,surface="Concrete",bevel=1.0):
    return solid(name,(x,y,z+h/2),(w,d,h),surface,bevel)


def building(name,width,depth,floors,industrial):
    reset()
    height=floors*400
    piece("Loading foundation",0,0,0,width,depth,35)
    piece("Structural backing",0,0,35,width-24,depth-24,height-35,"Plaster",3)
    bays=round(width/400)
    for sign in (-1,1):
        face=sign*(depth/2+4)
        for floor in range(floors):
            z=floor*400
            piece("Slab edge and drip",0,face,z+32,width,32,25,"Concrete",2)
            for i in range(bays):
                gap=width/bays
                x=-width/2+gap*(i+.5)
                if industrial and floor==0:
                    piece("Ribbed loading shutter",x,face+sign*4,z+50,gap-55,12,290,"Steel",1)
                    for rib in range(18):
                        piece("Shutter slat",x,face+sign*11,z+56+rib*16,gap-59,2,3,"Steel",.4)
                else:
                    piece("Window backing and recess",x,face,z+130,gap-72,13,145,"Window",1)
                    for yoff in (-8,8):
                        piece("Head and sill trim",x,face+sign*7,z+126+(145 if yoff>0 else 0),gap-54,23,10,"Steel",.7)
                    for side in (-1,0,1):
                        piece("Mullion",x+side*(gap-65)/2,face+sign*7,z+129,6,23,151,"Steel",.5)
                    piece("Copings below punched windows",x,face+sign*13,z+115,gap-46,29,8,"Concrete",1)
                piece("External pier",x-gap/2+16,face+sign*9,z+25,32,28,377,"Concrete",2)
    for s in (-1,1):
        piece("Parapet long wall",0,s*(depth/2-18),height,width,36,85,"Concrete",2)
        piece("Parapet short wall",s*(width/2-18),0,height,36,depth-72,85,"Concrete",2)
    piece("Roof membrane and edge cap",0,0,height,width-76,depth-76,15,"Asphalt",1)
    for x in (-width*.22,width*.19):
        piece("Plant curb",x,0,height+15,260,190,20,"Concrete")
        piece("Air handler casing",x,0,height+35,230,155,100,"Steel",4)
        for i in range(12):
            piece("Air handler louver",x,-80,height+44+7*i,200,7,3,"Steel",.4)
    export(name)


building("SM_Echo_LogisticsWarehouse",2500,1400,2,True)
building("SM_Echo_OfficeTower",2000,1700,6,False)
building("SM_Echo_UtilityBuilding",1500,1100,3,True)

reset()
for x in (-150,150):
    piece("Fence post with cap",x,0,0,9,9,281,"Steel",.9)
    for y in (-14,14):
        beam("Fence outrigger", (x,0,271),(x,y,305),3,3,"Steel")
for z in (10,265,305,321):
    beam("Fence tension rail",(-150,0,z),(150,0,z),2.7,2.7,"Steel")
for dx in range(-140,141,14):
    beam("Fence upright", (dx,0,11),(dx,0,265),1.6,1.6,"Steel")
for z in range(20,260,16):
    beam("Fence wire", (-149,0,z),(149,0,z),.9,.9,"Steel")
for dx in range(-140,141,16):
    for z in (305,321):
        beam("Wire barb",(dx,-3,z-3),(dx+4,3,z+3),.8,.8,"Steel")
export("SM_Echo_SecurityFenceBay")

reset()
piece("Bollard socket",0,0,0,22,22,9,"Concrete",1.6)
piece("Steel bollard",0,0,9,13,13,94,"Steel",2.3)
piece("Bollard cap",0,0,103,14,14,5,"Steel",2.2)
export("SM_Echo_Bollard")

reset()
piece("Cast inlet frame",0,0,0,86,64,9,"Concrete",2.2)
piece("Grate seating",0,0,9,78,56,4,"Steel",.8)
for x in range(-34,35,7):
    piece("Heel-safe grate bar",x,0,13,3,51,3,"Steel",.45)
export("SM_Echo_StormInlet")

reset()
piece("Concrete landing",0,0,0,300,220,14,"Concrete",2)
for x in (-140,140):
    piece("Guard post",x,95,14,7,7,105,"Steel",1)
for z in (48,112):
    beam("Guard rail",(-142,95,z),(142,95,z),5,5,"Steel")
for x in range(-120,121,18):
    piece("Guard infill",x,95,46,2.5,2.5,65,"Steel",.4)
export("SM_Echo_RoofServiceGuard")

reset()
# Shallow painted bars on genuine inset pad surface; total width 8.5 m.
piece("Pad structural curb",0,0,-12,850,850,12,"Asphalt",1)
for x in (-90,90):
    piece("Helipad H leg",x,0,0,28,285,0.4,"Marking",.12)
piece("Helipad H crossbar",0,0,0,152,28,0.4,"Marking",.12)
for x,y in ((-410,-410),(-410,410),(410,-410),(410,410),
            (0,-410),(0,410),(-410,0),(410,0)):
    piece("Landing perimeter housing",x,y,0,22,22,8,"Steel",3)
    piece("Landing perimeter lens",x,y,8,16,16,3,"Window",1.2)
export("SM_Echo_HelipadMarkings")

reset()
piece("Roadbed",0,0,-31,1400,700,30,"Asphalt",1)
for y in (-380,380):
    piece("Sidewalk slab",0,y,-28,1400,65,40,"Concrete",1.4)
    piece("Chamfered curb",0,y+(-34 if y>0 else 34),-10,1400,10,23,"Concrete",1.5)
    for x in range(-650,651,100):
        piece("Curb expansion joint",x,y,-4,1,64,15,"Asphalt",.18)
export("SM_Echo_DistrictRoadBay")

reset()
for sign in (-1,1):
    y=sign*185
    piece("Channel retaining wall",0,y,-210,700,20,210,"Concrete",2)
    piece("Channel rim",0,y,0,700,42,12,"Concrete",2)
piece("Concrete storm channel invert",0,0,-227,700,370,25,"Concrete",2)
for x in (-320,0,320):
    piece("Cast channel seam",x,0,-202,4,364,1,"Asphalt",.2)
export("SM_Echo_DrainChannelBay")

reset()
for x in (-48,48):
    piece("Gate jamb",x,-5,0,5,10,205,"Steel",.55)
piece("Gate head tube",0,-5,205,101,10,7,"Steel",.6)
for x in range(-40,41,10):
    piece("Security grate tube",x,-5,12,2,6,188,"Steel",.45)
piece("Kick plate",0,-5,8,96,6,10,"Steel",.45)
export("SM_Echo_SecurityGrate")

reset()
for y in (-72,-54):
    for i in range(8):
        a=i*150
        beam("Galvanized supply line",(a,y,12),(a+148,y,12),7,7,"Steel")
        piece("Pipe flange",a+146,y,5,11,13,14,"Steel",1.9)
        piece("Ceiling hanger",a+75,y,15,3,3,27,"Steel",.5)
for i in range(8):
    x=i*150+72
    piece("Tray rung",x,57,-5,4,33,4,"Steel",.6)
for y in (40,74):
    beam("Cable tray side",(0,y,0),(1200,y,0),6,3,"Steel")
    for x in (120,600,1080):
        piece("Cable tray ceiling support",x,y,1,3,4,41,"Steel",.5)
for y in (-98,98):
    piece("Utility wall skirting",600,y,-181,1200,6,18,"Concrete",.8)
export("SM_Echo_TunnelServices")

reset()
piece("Tapered platform footing",0,0,0,560,470,21,"Concrete",4)
for x in (-255,255):
    for y in (-210,210):
        piece("Kiosk corner frame",x,y,21,22,22,268,"Steel",2)
for y in (-215,215):
    piece("Weathered security booth lower wall",0,y,21,500,30,106,"Concrete",2)
    piece("Weathered security booth top wall",0,y,247,500,25,42,"Concrete",2)
    for x in (-250,0,250):
        piece("Mullion",x,y,127,9,18,120,"Steel",.8)
    for x in (-125,125):
        piece("Tinted security glass",x,y,135,237,3,104,"Window",.4)
for x in (-260,260):
    piece("Booth side wall",x,0,21,25,418,267,"Concrete",2)
piece("Booth roof flashing",0,0,288,572,480,16,"Steel",3)
piece("Barrier pedestal",337,205,0,38,36,113,"Steel",3)
beam("Raised vehicle barrier arm",(337,205,97),(397,205,401),12,8,"Marking")
export("SM_Echo_GuardKiosk")

reset()
piece("Infill frost slab",0,0,-20,1550,1550,19,"Asphalt",.8)
for x in (-748,748):
    piece("Parcel concrete edge",x,0,-4,10,1550,4,"Concrete",.8)
export("SM_Echo_ServiceYardBay")
