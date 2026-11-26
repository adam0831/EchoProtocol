"""Solid landing parts and the opening shared by both floors."""

SHAFT = (2820, 1480, 2950, 1790)
GROUND_DECK = dict(
    name='SM_Mansion_GroundLiftDeck',
    pieces=[(2794,1300,-25,3100,1850,0)],
    cuts=[(SHAFT[0],SHAFT[1],-26,SHAFT[2],SHAFT[3],1)],
    finish='Concrete', flush_joint_planes=((1,1300),(0,3100),(2,0)),
)
UPPER_LIFT_DECK = dict(
    name='SM_Mansion_GroundLiftCeiling',
    pieces=[(2794,1300,355,3100,1850,380)],
    cuts=[(SHAFT[0],SHAFT[1],354,SHAFT[2],SHAFT[3],381)],
    finish='Plaster',upper_finish='Tile',flush_joint_planes=((1,1300),(0,3100),(2,380)),
)
ROOF_LIFT_DECK = dict(
    name='SM_Mansion_UpperLiftCeiling',
    pieces=[(2794,1300,715,3100,1850,740),(2794,1291,703,3100,1309,716)],
    cuts=[(SHAFT[0],SHAFT[1],714,SHAFT[2],SHAFT[3],741)],
    finish='Plaster',upper_finish='Concrete',flush_joint_planes=((1,1300),(0,3100),(2,740)),
)


def ground_shaft_guard(z=0, roof_gate=False):
    """Welded rails with floor-mounted posts around the opening."""
    left,front,right,back=SHAFT
    x0,y0,x1,y1=left-8,front-8,right+8,back+8
    rails=[]
    for low,high in ((50,55),(100,105)):
        if not roof_gate:
            rails.append((x0,y0,low,x1,y0+4,high))
        rails.extend(((x0,y1-4,low,x1,y1,high),(x0,y0,low,x0+4,y1,high),
                      (x1-4,y0,low,x1,y1,high)))
    posts=[(x,y,-2,x+4,y+4,102) for x in (x0,x1-4)
           for y in (y0,y0+105,y0+210,y1-4)]
    name={0:'SM_Mansion_GroundLiftShaftGuard',380:'SM_Mansion_UpperLiftShaftGuard',
          740:'SM_Mansion_RoofLiftShaftGuard'}[z]
    pieces=[(a,b,c+z,d,e,f+z) for a,b,c,d,e,f in rails+posts]
    return dict(name=name,pieces=pieces,finish='Metal')
