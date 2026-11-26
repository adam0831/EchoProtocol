"""Generate the shop street layout in centimeters."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
mesh = "/Game/Blockout/SM_ShopStreetBlock"
objects = []
def box(name,x0,x1,y0,y1,z0,z1,kind):
    lo, hi = (x0,y0,z0), (x1,y1,z1)
    assert 0 <= x0 < x1 <= 8000 and 0 <= y0 < y1 <= 6000 and z1 > z0
    objects.append(dict(label=name, asset=mesh, location=[(a+b)/2 for a,b in zip(lo,hi)],
                        size_cm=[b-a for a,b in zip(lo,hi)], rotation=[0,0,0],
                        tags=["TODO:"+kind]))

box("Street foundation",0,8000,0,6000,-35,0,"street_surface")
for side in ("North","South"):
    north = side == "North"
    front, rear = (3400,5350) if north else (650,2600)
    street_wall = front if north else rear-20
    back_wall = rear-20 if north else front
    def depth(a,b):
        return (front+a,front+b) if north else (rear-b,rear-a)
    for index,(left,right) in enumerate(((250,2200),(3100,4900),(5800,7750)),1):
        prefix = f"{side} Shop {index}"
        door = left+510
        for name,x0,x1,z0,z1 in (
            ("Facade left",left,door-100,0,600),
            ("Facade right",door+100,right,0,600),
            ("Door lintel",door-100,door+100,230,600)):
            box(prefix+" "+name,x0,x1,street_wall,street_wall+20,z0,z1,"shop_facade")
        box(prefix+" rear",left,right,back_wall,back_wall+20,0,600,"shop_rear")
        for x in (left,right-20):
            box(prefix+f" side {x}",x,x+20,front+20,rear-20,0,600,"shop_side")
        # Window-level slab leaves the full approach and stair run open.
        sx0,sx1 = left+840,left+1080
        y0,y1 = depth(20,1100)
        box(prefix+" floor west",left+20,sx0,y0,y1,280,300,"upper_floor")
        box(prefix+" floor east",sx1,right-20,y0,y1,280,300,"upper_floor")
        y0,y1 = depth(1100,1930)
        box(prefix+" upper landing",left+20,right-20,y0,y1,280,300,"upper_floor")
        for stair in range(20):
            y0,y1=depth(380+36*stair,416+36*stair)
            box(prefix+f" stair {stair+1:02}",sx0,sx1,y0,y1,0,(stair+1)*15,"stair_tread")
        box(prefix+" roof",left,right,front,rear,600,625,"roof")
        # Rails run alongside the opening, leaving the rear landing and stair foot clear.
        for x in (sx0-12,sx1):
            y0,y1=depth(240,1100)
            box(prefix+f" stair guard {x}",x,x+12,y0,y1,300,390,"stair_guard")

# Tall screens alternate sides. Between consecutive screens the clear side switches.
for i,x in enumerate(range(550,8000,680)):
    y0,y1=(2600,3170) if i%2==0 else (2830,3400)
    box(f"Street cover {i+1:02}",x-45,x+45,y0,y1,0,225,"street_cover")

markers = [
    dict(label="Alley A connection",location=[2650,5900,100]),
    dict(label="Alley B connection",location=[5350,100,100])
]
cameras = [
    dict(name="Overhead-01", location=[4000,3000,9400], rotation=[-90,-90,0], fov=76),
    dict(name="Overhead-02", location=[2400,1550,5100], rotation=[-72,90,0], fov=78),
    dict(name="Overhead-03", location=[5600,4500,5100], rotation=[-72,-90,0], fov=78),
    dict(name="Player-01", location=[180,3280,170], rotation=[0,-5,0], fov=94),
    dict(name="Player-02", location=[760,3020,170], rotation=[0,90,0], fov=92),
    dict(name="Player-03", location=[1210,3690,170], rotation=[10,90,0], fov=92),
]
layout=dict(schema_version=1,map="/Game/Maps/L_Xinyi_ShopStreet",units="cm",
            bounds_cm=dict(x=[0,8000],y=[0,6000]),objects=objects,connections=markers,cameras=cameras)
path=root/"Layouts"/"block_shopstreet.json"
path.parent.mkdir(exist_ok=True)
path.write_text(json.dumps(layout,indent=2)+"\n",encoding="utf-8")


