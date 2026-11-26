"""Pool support room with a recessed glazed south front and supported roof."""

FLOOR=-9
CEILING=281
PORTAL=(-1440,-1260)
WINDOW_X=(-1670,-1040)
ORIGIN=(-1900,4200,FLOOR)
WINDOW_BOTTOM=37
WINDOW_HEIGHT=220


def parts():
    def item(name,boxes,finish,**kwargs):
        return dict(name='SM_MansionPoolHouse'+name,pieces=boxes,finish=finish,
                    origin=ORIGIN,**kwargs)

    lo,hi=PORTAL
    return {
        'floor':item('Foundation',
            [(-1900,4170,-36,-800,4800,FLOOR),(-1530,4080,-39,-1170,4170,FLOOR)],'Pavers',
            flush_joint_planes=((2,FLOOR),)),
        'shell':item('Walls',[
            (-1900,4170,FLOOR-5,-800,4200,CEILING+5),
            (-1900,4200,FLOOR-5,-1865,4765,CEILING+5),
            (-835,4200,FLOOR-5,-800,4765,CEILING+5),
            (-1900,4765,FLOOR-5,-800,4800,CEILING+5),
        ],'Plaster',exterior='south',slots=('Concrete','Plaster'),cuts=[
            (lo,4168,FLOOR-6,hi,4202,FLOOR+223),
            *((x-95,4168,WINDOW_BOTTOM,x+95,4202,WINDOW_BOTTOM+WINDOW_HEIGHT) for x in WINDOW_X),
        ],flush_joint_planes=((2,FLOOR),(2,CEILING))),
        'roof':item('Roof',[(-1920,4080,CEILING,-780,4820,CEILING+25)],'Plaster',upper_finish='Concrete',
                    flush_joint_planes=((2,CEILING),)),
        'column':item('Columns',[
            (x-8,4095,-43,x+8,4111,CEILING+3) for x in (-1870,-830)
        ],'Metal'),
        'edge':item('Coping',[
            (-1920,4080,CEILING+23,-780,4096,CEILING+49),
            (-1920,4804,CEILING+23,-780,4820,CEILING+49),
            (-1920,4096,CEILING+23,-1904,4804,CEILING+49),
            (-796,4096,CEILING+23,-780,4804,CEILING+49),
        ],'Concrete'),
    }
