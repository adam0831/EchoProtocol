"""Generate the plan data and scaled sheets used by the Echowell Unreal map."""
import json
import math
import sys
from collections import deque
from html import escape
from pathlib import Path

ROOT = Path(sys.argv[1])
OUT = ROOT / 'docs/floorplans'
OUT.mkdir(parents=True, exist_ok=True)
FLOOR = {'B1': -400, 'Ground': 0, 'L2': 400, 'L3': 800, 'Roof': 1200}
COLS = [(x, y) for x in range(800, 4800, 800) for y in (800, 1600, 2400)]
STAIRS = [(300, 300, 920, 640), (3100, 2560, 3720, 2900)]
MAINTENANCE_SHAFT = (4100, 2490, 4350, 2740)
LIFT_BANK = (1800, 2060, 2650, 2370)


def room(key, title, rect, use='work'):
    return dict(key=key, title=title, rect=rect, use=use)


def door(a, b, x, y, axis, width=100, swing=None, kind='steel', height=210):
    return dict(a=a, b=b, x=x, y=y, axis=axis, width=width, height=height, swing=swing or b, kind=kind)


def fixture(space, title, x, y, w, d, h, key=None, yaw=0, lift=0):
    return dict(space=space, title=title, x=x, y=y, size=[w,d,h], key=key, yaw=yaw, lift=lift)


COMMON = [
    room('sw', 'Stair A · southwest', (0,0,1080,880), 'stair'),
    room('west', 'West exit lobby', (0,880,1080,1400), 'circulation'),
    room('spine', 'Main corridor', (0,1400,4800,1640), 'circulation'),
    room('elev', 'Passenger / freight lobby', (1800,1640,2650,2060), 'circulation'),
    room('lifts', 'Lift banks & shaft', LIFT_BANK, 'shaft'),
    room('wc', 'Stacked restrooms', (1800,2370,2650,2760), 'service'),
    room('risers', 'Plumbing / IT risers', (1800,2760,2650,3200), 'service'),
    room('north', 'Core service passage', (2650,1640,2890,3200), 'circulation'),
    room('east', 'East exit lobby', (2890,1640,3900,2400), 'circulation'),
    room('ne', 'Stair B · northeast', (2890,2400,3900,3200), 'stair'),
    room('shaft', 'Lift maintenance access', (3900,2400,4800,3200), 'service'),
]
COMMON_DOORS = [
    door('sw','west',200,880,'H',swing='sw',kind='fire'),
    door('west','spine',200,1400,'H',180,kind='open'),
    door('spine','elev',2130,1640,'H',180,kind='open'),
    door('elev','lifts',1990,2060,'H',100,kind='lift'),
    door('elev','lifts',2420,2060,'H',180,kind='lift'),
    door('spine','north',2770,1640,'H',180,kind='open'),
    door('north','wc',2650,2580,'V',100),
    door('north','risers',2650,2950,'V',100),
    door('spine','east',3350,1640,'H',180,kind='open'),
    door('east','ne',3060,2400,'H',100,swing='ne',kind='fire'),
]

SOUTH = {
    'B1': [('switch','Main electrical switchgear',1080,2150,'plant'),('battery','UPS batteries',2150,3100,'plant'),('work','Maintenance workshop',3100,4000,'service'),('store','Spare-parts store',4000,4800,'service')],
    'L2': [('westoffice','Daylit workstations',1080,2600,'work'),('secure','Secure records room',2600,3300,'secure'),('break','Break room / kitchenette',3300,4050,'work'),('focus','Project room',4050,4800,'work')],
    'L3': [('staging','Equipment staging',1080,2160,'service'),('store','Spares / tape library',2160,3100,'service'),('ops','Operations office',3100,4000,'work'),('telecom','Network meet-me room',4000,4800,'secure')],
}
WEST_NORTH = {
    'B1': [room('plant','Mechanical plant',(0,1640,950,3200),'plant'),room('ups','UPS equipment',(950,1640,1800,3200),'plant')],
    'Ground': [room('security','Security office',(0,1640,930,3200),'secure'),room('training','Visitor briefing room',(930,1640,1800,3200),'work')],
    'L2': [room('northoffice','Open office',(0,1640,1130,3200),'work'),room('meeting','Glazed meeting room',(1130,1640,1800,3200),'work')],
    'L3': [room('server','Server hall · hot/cold aisles',(0,1640,1320,3200),'secure'),
           room('trap','Credential mantrap',(1320,1640,1800,1970),'secure'),
           room('noc','Network operations control',(1320,1970,1800,2600),'work'),
           room('cool','Cooling distribution',(1320,2600,1800,3200),'plant')],
}


def level(name):
    rooms = COMMON + WEST_NORTH[name] + [room('eastservice', {'B1':'Drain / sump controls','Ground':'Receiving inspection','L2':'Print / IT support','L3':'Network service room'}[name], (3900,1640,4800,2400), 'service')]
    doors = [dict(d) for d in COMMON_DOORS]
    doors += [door('east','eastservice',3900,2070,'V'), door('eastservice','shaft',4510,2400,'H')]
    if name == 'Ground':
        rooms += [room('support','Visitor support / baggage',(1080,0,1830,1400),'service'),
                  room('west_wait','Visitor waiting',(1830,0,2200,300),'work'),
                  room('vest','Public vestibule',(2200,0,2660,300),'circulation'),
                  room('east_wait','Visitor waiting',(2660,0,3020,300),'work'),
                  room('lobby','Reception and security',(1830,300,3020,1400),'public'),
                  room('receive','Delivery staging',(3020,0,4000,1400),'service'),
                  room('dock','Loading dock',(4000,0,4800,1400),'service')]
        doors += [door('out','vest',2430,0,'H',180,kind='lobby glass'),door('vest','lobby',2430,300,'H',180,kind='lobby glass'),
                  door('west_wait','lobby',2015,300,'H',180,kind='open'),door('east_wait','lobby',2840,300,'H',180,kind='open'),
                  door('lobby','spine',2430,1400,'H',180,kind='turnstiles'),
                  door('spine','support',1510,1400,'H'), door('spine','receive',3530,1400,'H',180),
                  door('dock','receive',4000,960,'V',180,kind='industrial'),door('out','dock',4800,950,'V',300,kind='roller shutter',height=350),
                  door('sw','out',205,0,'H',100,swing='out',kind='fire')]
    else:
        for key, title, xa, xb, use in SOUTH[name]:
            rooms.append(room(key,title,(xa,0,xb,1400),use))
            doors.append(door('spine',key,round((xa+xb)/2),1400,'H',180 if key in ('switch','staging','westoffice') else 100))
    if name == 'L3':
        doors += [door('spine','trap',1560,1640,'H'),door('trap','server',1320,1810,'V'),
                  door('trap','noc',1590,1970,'H'),door('server','cool',1320,2900,'V'),
                  door('spine','server',450,1640,'H',swing='spine',kind='fire')]
    else:
        for item in WEST_NORTH[name]:
            x0,y0,x1,_ = item['rect']
            doors.append(door('spine',item['key'],round((x0+x1)/2),y0,'H',180 if item['key'] in ('plant','northoffice') else 100))
    if name == 'B1': doors.append(door('out','spine',0,1500,'V',100,kind='grille'))
    if name == 'Ground': doors.append(door('ne','out',3550,3200,'H',100,kind='fire'))
    if name in ('Ground','L2','L3'):
        doors.append(door('risers','out',2060,3200,'H',140,kind='fire'))
    windows = []
    if name != 'B1':
        for item in rooms:
            key = item['key']
            if item['use'] not in ('work','public'): continue
            x0,y0,x1,y1 = item['rect']
            if y0 == 0 or y1 == 3200:
                y = 0 if y0 == 0 else 3200
                xs = [x for x in range(math.ceil((x0+180)/400)*400, x1-160, 400)]
                if not xs: xs = [(x0+x1)//2]
                windows += [dict(x=x,y=y,axis='H',width=180,sill=90,head=230,kind='exterior window') for x in xs]
    if name == 'L2': windows.append(dict(x=1130,y=2350,axis='V',width=460,sill=90,head=230,kind='meeting glazing'))
    if name == 'L3': windows.append(dict(x=1320,y=2275,axis='V',width=390,sill=90,head=230,kind='control glazing'))
    holes = [] if name == 'B1' else [*STAIRS, MAINTENANCE_SHAFT]
    if name == 'L2': holes.append((1900,350,2500,1000))
    return dict(name=name,z=FLOOR[name],rooms=rooms,doors=doors,windows=windows,holes=holes,fixtures=[],routes=[])


plans = {name:level(name) for name in ('B1','Ground','L2','L3')}
roof = dict(name='Roof', z=1200, holes=STAIRS, windows=[], fixtures=[], doors=[
    door('sw','roofwalk',350,880,'H',kind='fire'), door('ne','roofwalk',3060,2400,'H',kind='fire')],
    rooms=[COMMON[0],COMMON[9],room('roofwalk','Protected roof walk',(0,880,4800,2400),'circulation'),
           room('pad','Helipad · primary extraction',(400,940,2200,2740),'public'),
           room('plantroof','Mechanical plant zone',(3010,250,4630,1150),'plant'),
           room('roofdeck','Roof access and service deck',(0,0,4800,3200),'roof')], routes=[])
plans['Roof'] = roof

plans['B1']['fixtures'] = [fixture('plant','Portable service generator',540,2700,82,57,58,'generator'),
                            fixture('plant','Maintenance pumps',360,2830,115,68,105),
                            fixture('switch','Switchgear cabinets',1720,370,260,65,205),
                            fixture('switch','Service isolator',1250,290,92,43,112,'utility_box_02'),
                            fixture('battery','Battery banks',2700,380,240,80,195),
                            fixture('work','Workbench',3570,420,180,75,87),
                            fixture('store','Parts shelf',4370,240,235,72,231,'steel_frame_shelves_03')]
plans['Ground']['fixtures'] = [fixture('lobby','Reception desk',2020,520,200,92,79,'desk'),
    fixture('lobby','Laptop',2010,535,35,27,25,'laptop',lift=79),fixture('lobby','Reception chair',2020,650,62,62,95),
    fixture('lobby','Modern waiting chair',2930,735,82,99,102,'modern_arm_chair_01',yaw=-90),
    fixture('lobby','Modern waiting chair',2930,1010,82,99,102,'modern_arm_chair_01',yaw=-90),
    fixture('lobby','Coffee table',2750,880,130,130,49,'coffee_table_round_01'),
    fixture('lobby','Visitor chair',2730,1045,58,60,103,'gallinera_chair',yaw=180),
    fixture('lobby','Planter',2890,1250,125,47,45,'planter_box_02',yaw=90),
    fixture('lobby','Security turnstiles',2430,1180,285,105,110),fixture('lobby','Entrance bin',2705,392,42,42,74),
    fixture('security','Security work desk',380,2540,200,92,79,'desk'),fixture('security','Laptop',380,2540,35,27,25,'laptop',lift=79),
    fixture('receive','Receiving pallet',3300,420,120,80,15),fixture('receive','Receiving crate',3550,480,83,41,32,'wooden_crate_01'),
    fixture('dock','Pallet jack',4460,590,155,68,115),fixture('dock','Hand truck',4080,420,59,69,140,'hand_truck'),
    fixture('dock','Work bench',4440,306,180,70,90),
    fixture('training','Briefing table',1330,2130,240,110,75)]

plans['L2']['fixtures'] = [fixture('northoffice','Desk',x,y,160,80,75) for x in (255,640,910) for y in (1980,2270,2680)]
plans['L2']['fixtures'] += [fixture('westoffice','Desk',x,y,160,80,75) for x in (1290,1720) for y in (440,900)]
plans['L2']['fixtures'] += [fixture('northoffice','Chair',x,y+86,58,63,102) for x in (255,640,910) for y in (1980,2270,2680)]
plans['L2']['fixtures'] += [fixture('meeting','Eight-person meeting table',1460,2390,280,112,75,yaw=90),
    fixture('meeting','Display',1570,2980,140,10,90,lift=120),fixture('break','Kitchenette',3615,160,360,65,90),
    fixture('break','Break table',3700,630,145,85,75),fixture('secure','Lockable records cabinet',3060,460,100,55,190),
    fixture('break','Break chair',3610,735,58,60,103,'gallinera_chair'),fixture('break','Break chair',3800,735,58,60,103,'gallinera_chair'),
    fixture('meeting','Meeting chair',1305,2320,58,60,103,'gallinera_chair',yaw=90),
    fixture('meeting','Meeting chair',1305,2450,58,60,103,'gallinera_chair',yaw=90),
    fixture('meeting','Meeting chair',1615,2320,58,60,103,'gallinera_chair',yaw=-90),
    fixture('meeting','Meeting chair',1615,2450,58,60,103,'gallinera_chair',yaw=-90)]
plans['L3']['fixtures'] = [fixture('server','42U server rack',x,y,60,120,200,yaw=90 if i%2 else -90)
    for i,x in enumerate((300,568,845,1115)) for y in (2050,2190,2330,2470,2610,2750,2890)]
plans['L3']['fixtures'] += [fixture('noc','NOC operator desk',1560,2390,200,92,79,'desk'),
    fixture('noc','Laptop',1560,2395,35,27,25,'laptop',lift=79),fixture('noc','NOC screen wall',1730,2470,220,14,105,yaw=90,lift=105),
    fixture('cool','Cooling distribution unit',1590,2940,125,74,208),fixture('staging','Receiving pallet',1460,560,120,80,15),
    fixture('ops','Operations workstation',3590,850,200,92,79,'desk')]
roof['fixtures'] = [fixture('plantroof','HVAC condenser',x,660,80,38,93,'hvac') for x in (3540,4040,4380)]

plans['B1']['routes'] = [('Drain entry / backup exit',[(-550,1500),(190,1500),(200,1140),(200,520)]),
                         ('Shaft escape',[(3380,1510),(3380,2040),(4510,2040),(4510,2470),(4225,2620)])]
plans['Ground']['routes'] = [('Public route',[(2430,-460),(2430,150),(2430,620),(2430,1350),(2430,1530),(2130,1830)]),
    ('Freight route',[(5230,950),(4470,950),(3770,950),(3530,1510),(2420,1510),(2420,1960)]),
    ('Stair A discharge',[(2770,3010),(2770,1530),(200,1530),(200,860),(205,-220)])]
plans['L2']['routes'] = [('Secure room objective',[(2130,1800),(2130,1510),(2950,1510),(2950,840)])]
plans['L3']['routes'] = [('Drive / control objectives',[(200,780),(200,1500),(1560,1500),(1560,1810),(1060,1810),(760,2350)]),
                           ('Freight to mantrap',[(2420,1970),(2130,1800),(2130,1530),(1560,1530),(1560,1810)])]
roof['routes'] = [('Primary extraction',[(350,740),(350,920),(970,1320),(1350,1500)]),
                  ('Fire escape / roof ladder',[(2050,3140),(2050,2300),(4350,2200),(4670,2200)])]

site = dict(name='Site', z=0, holes=[], doors=[], windows=[], fixtures=[], rooms=[
    room('building','Echowell Systems · 48 × 32 m',(0,0,4800,3200),'roof'),
    room('front','Public plaza and pedestrian approach',(1050,-980,3970,0),'public'),
    room('parking','Visitor parking',(1400,-2300,3900,-1090),'service'),
    room('guard','Gatehouse and vehicle control',(1250,-920,1810,-430),'secure'),
    room('loading','Loading apron and freight road',(4810,0,6990,3150),'service'),
    room('power','Emergency generator yard',(5100,2250,6150,3140),'plant'),
    room('alley','Fire escape discharge alley',(1580,3200,2680,4870),'circulation'),
    room('exitwalk','Southwest stair discharge walk',(0,-460,1100,0),'circulation'),
    room('northwalk','Northeast stair discharge walk',(3180,3200,3960,3710),'circulation'),
    room('drain','Storm channel and grate',(-5800,1315,0,1685),'plant'),
    room('road','Public road',(-2600,-2700,7000,-2300),'circulation'),
    room('neighbor','Industrial neighbor', (5200,3650,7650,5100),'service'),
    room('westparcel','Utility parcel',(-3800,1880,-940,3870),'service')], routes=[
    ('Lobby entry',[(2430,-2250),(2430,-820),(2430,0)]),
    ('Loading entry',[(6730,-500),(6730,950),(4800,950)]),
    ('Drain entry / exit',[(-5250,1500),(-3600,1500),(-200,1500)]),
    ('Fire escape discharge',[(2070,3220),(2070,3870),(2070,4630),(2640,4630)])])
site['fixtures'] = [fixture('guard','Badge gate',1840,-675,550,470,300),fixture('power','Standby generator',5520,2720,405,165,230),
                    fixture('power','Fuel tank',5820,2740,260,120,146),fixture('loading','Box truck',5800,1250,620,250,285),
                    fixture('parking','Visitor car',1850,-1800,460,182,140),fixture('parking','Visitor car',2250,-1800,460,182,140)]
plans['Site'] = site


def inside(rect, x, y):
    a,b,c,d=rect
    return a<x<c and b<y<d


def walls(level):
    rooms = level['rooms']
    xs = sorted({x for r in rooms for x in r['rect'][::2]})
    ys = sorted({y for r in rooms for y in r['rect'][1::2]})
    result=[]
    def side(x,y):
        return next((r['key'] for r in rooms if inside(r['rect'],x,y)), 'out')
    for axis, along, across in [('H',xs,ys),('V',ys,xs)]:
        for fixed in across:
            run=None
            for start,end in zip(along,along[1:]):
                p=(start+end)/2
                pair=(side(p,fixed-1),side(p,fixed+1)) if axis=='H' else (side(fixed-1,p),side(fixed+1,p))
                if pair[0]==pair[1]:
                    if run: result.append(run); run=None
                    continue
                if run and run['rooms']==pair: run['end']=end
                else:
                    if run: result.append(run)
                    run=dict(axis=axis,fixed=fixed,start=start,end=end,rooms=pair)
            if run: result.append(run)
    for d in level['doors']:
        along = d['x'] if d['axis']=='H' else d['y']
        fixed = d['y'] if d['axis']=='H' else d['x']
        match=[w for w in result if w['axis']==d['axis'] and w['fixed']==fixed and w['start']<=along-d['width']/2 and along+d['width']/2<=w['end'] and set(w['rooms'])=={d['a'],d['b']}]
        assert len(match)==1, (level['name'],d,match)
        match[0].setdefault('doors',[]).append(d)
    return result


def check(level):
    names = {r['key'] for r in level['rooms']}
    edges={key:set() for key in names}
    for d in level['doors']:
        if d['a'] in edges and d['b'] in edges:
            edges[d['a']].add(d['b']); edges[d['b']].add(d['a'])
    seen={'spine'}
    queue=deque(seen)
    while queue:
        for neighbor in edges[queue.popleft()]-seen:
            seen.add(neighbor); queue.append(neighbor)
    assert names==seen, (level['name'],names-seen)
    step = 20
    walkable = {}
    for x in range(10,4800,step):
        for y in range(10,3200,step):
            if level['name']=='L2' and inside((1900,350,2500,1000),x,y): continue
            walkable[x,y] = next(r['key'] for r in level['rooms'] if inside(r['rect'],x,y) or
                                 (r['rect'][0]<=x<r['rect'][2] and r['rect'][1]<=y<r['rect'][3]))
    links={frozenset((d['a'],d['b'])):[] for d in level['doors']}
    for d in level['doors']: links[frozenset((d['a'],d['b']))].append(d)
    distance={(200-10,850):0,(3060-10,2430):0}
    visits=deque(distance)
    while visits:
        x,y=visits.popleft()
        for nx,ny in ((x+step,y),(x-step,y),(x,y+step),(x,y-step)):
            if (nx,ny) in distance or (nx,ny) not in walkable: continue
            a,b = walkable[x,y], walkable[nx,ny]
            if a!=b and not any((abs(x-d['x'])<=d['width']/2-20 and min(y,ny)<=d['y']<=max(y,ny)) if d['axis']=='H'
                                else (abs(y-d['y'])<=d['width']/2-20 and min(x,nx)<=d['x']<=max(x,nx))
                                for d in links.get(frozenset((a,b)),[])):
                continue
            distance[nx,ny]=distance[x,y]+step
            visits.append((nx,ny))
    assert len(distance)==len(walkable), (level['name'],len(distance),len(walkable))
    worst=max(distance.values())
    assert worst<=4500,(level['name'],worst)
    level['max_plan_travel_cm']=worst
    return sorted(seen)


for plan in plans.values():
    if plan['name'] in ('B1','Ground','L2','L3'):
        plan['walls']=walls(plan)
        plan['reachable_room_keys']=check(plan)
        for f in plan['fixtures']:
            r=next(r for r in plan['rooms'] if r['key']==f['space'])
            assert inside(r['rect'],f['x'],f['y']), f


PALETTE={'stair':'#fde9df','circulation':'#ebedf0','work':'#e7f0fc','public':'#e0f1eb','service':'#e7ecf0','plant':'#f9ebcb','secure':'#e9e3f4','roof':'#f1f0ec','shaft':'#e2e5ea'}


def render(plan):
    large=plan['name']=='Site'
    minx,miny,maxx,maxy=(-5900,-2800,7800,5200) if large else (-650,-600,5400,3520)
    width,height=1580,1090
    s=min(1140/(maxx-minx),825/(maxy-miny))
    ox,oy=85-minx*s,150+maxy*s
    def xy(x,y): return ox+x*s,oy-y*s
    rows=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
          '<rect width="100%" height="100%" fill="#f8f9f9"/>',
          '<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="5" refY="3.5" orient="auto"><path d="M0 0L7 3.5L0 7z" fill="#02766b"/></marker></defs>']
    def line(x1,y1,x2,y2,color='#263644',stroke=1,dash=''):
        a,b=xy(x1,y1);c,d=xy(x2,y2)
        rows.append(f'<line x1="{a:.2f}" y1="{b:.2f}" x2="{c:.2f}" y2="{d:.2f}" stroke="{color}" stroke-width="{stroke}" {dash}/>')
    def rect(bounds,fill,stroke='none',sw=1):
        a,b,c,d=bounds;x,y=xy(a,d)
        rows.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{(c-a)*s:.2f}" height="{(d-b)*s:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def label(x,y,value,size=15,color='#233448',anchor='start',weight=400):
        rows.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>')
    label(70,56,'ECHOWELL SYSTEMS',20,'#185b62',weight=700)
    label(70,107,f'{plan["name"]}  /  Facility floor plan',37,weight=700)
    label(1285,68,'ECHO PROTOCOL',15,'#185b62',weight=700)
    label(1285,94,'Fictional operations facility',13)
    roomdraw=list(reversed(plan['rooms'])) if plan['name']=='Roof' else plan['rooms']
    for r in roomdraw: rect(r['rect'],PALETTE[r['use']], '#83949e' if 'walls' not in plan else 'none', .7)
    for x in range((minx//100+1)*100,maxx,100): line(x,miny,x,maxy,'#b5c1c7',0.78 if x%800==0 else .32)
    for y in range((miny//100+1)*100,maxy,100): line(minx,y,maxx,y,'#b5c1c7',0.78 if y%800==0 else .32)
    for f in plan['fixtures']:
        w,d,h=f['size'];cx,cy=f['x'],f['y']
        if abs(f['yaw'])%180==90: w,d=d,w
        rows.append(f'<g><title>{escape(f["title"])} · {f["size"][0]} × {f["size"][1]} × {h} cm</title>')
        rect((cx-w/2,cy-d/2,cx+w/2,cy+d/2),'#6b9498' if f['key'] else '#bac9cc','#54787d',.7)
        rows.append('</g>')
    if not large:
        for x,y in COLS: rect((x-20,y-20,x+20,y+20),'#596773')
    for h in plan['holes']:
        rect(h,'#c4cbd0','#697985',1)
        if h==(1900,350,2500,1000):
            x,y=xy(2200,665);label(x,y,'LOBBY ATRIUM VOID',10,anchor='middle',weight=700)
        if h in STAIRS:
            for t in range(h[0],h[2],36): line(t,h[1],t,h[3],'#7c8992',.9)
    if plan['name']=='L3': rect((210,1760,1270,3150),'none','#9879a5',1.4)
    for w in plan.get('walls',[]):
        for a,b in [(w['start'],w['end'])]:
            slots=sorted([(d['x'] if w['axis']=='H' else d['y'],d['width']) for d in w.get('doors',[])])
            cur=a
            for m,wide in slots+[(b,0)]:
                last=m-wide/2
                if w['axis']=='H': line(cur,w['fixed'],last,w['fixed'],'#2b3d4b',3)
                else: line(w['fixed'],cur,w['fixed'],last,'#2b3d4b',3)
                cur=m+wide/2
    for w in plan['windows']:
        a=w['width']/2;x=w['x'];y=w['y']
        if w['axis']=='H': line(x-a,y,x+a,y,'#347da8',4)
        else: line(x,y-a,x,y+a,'#347da8',4)
    titles={r['key']:r for r in plan['rooms']}
    for d in plan['doors']:
        if d['kind'] in ('open','turnstiles','lift','roller shutter','grille'): continue
        x,y,w=d['x'],d['y'],d['width'];r=titles.get(d['swing'])
        cx,cy=((r['rect'][0]+r['rect'][2])/2,(r['rect'][1]+r['rect'][3])/2) if r else (x,-100 if y==0 else 3330)
        if d['axis']=='H':
            hinge=(x-w/2,y); closed=(x+w/2,y); opened=(x-w/2,y+w*(1 if cy>y else -1));direction=0 if cy>y else 1
        else:
            hinge=(x,y-w/2); closed=(x,y+w/2); opened=(x+w*(1 if cx>x else -1),y-w/2);direction=1 if cx>x else 0
        line(*hinge,*opened,'#9c5134',1.05)
        a,b,c,e=(*xy(*closed),*xy(*opened))
        rows.append(f'<path d="M {a:.1f} {b:.1f} A {w*s:.1f} {w*s:.1f} 0 0 {direction} {c:.1f} {e:.1f}" fill="none" stroke="#9c5134" stroke-width=".95"/>')
    for idx,(key,route) in enumerate(plan['routes'],1):
        spots=' '.join(f'{x:.1f},{y:.1f}' for x,y in (xy(*point) for point in route))
        rows.append(f'<polyline points="{spots}" fill="none" stroke="#02766b" stroke-width="2.3" stroke-dasharray="7 5" marker-end="url(#arrow)"/>')
        x,y=xy(*route[0]);label(x+4,y-7,f'R{idx}',12,'#02766b',weight=700)
        label(1285,569+(idx-1)*24,f'R{idx}  {key}',12,'#02766b')
    for i,r in enumerate(roomdraw,1):
        a,b,c,d=r['rect']; x,y=xy((a+c)/2,(b+d)/2)
        name=r['title']; real=f'{(c-a)/100:g} × {(d-b)/100:g} m'
        if (c-a)*s < 120 or (d-b)*s<37 or len(name)>25:
            tag=f'{i:02d}'
            label(x,y,tag,14,anchor='middle',weight=700)
        else:
            label(x,y,name,13,anchor='middle',weight=700);label(x,y+16,real,11,anchor='middle')
        label(1285,130+(i-1)*17,f'{i:02d}  {name}  {real}',10.5)
    label(1285,499,'PLAN KEY',14,weight=700)
    label(1285,523,'Blue  /  proposed glazing',12,'#347da8')
    label(1285,541,'Brown arc  /  door swing',12,'#9c5134')
    label(1285,695,'Teal  /  known provider footprint',12,'#54787d')
    label(1285,715,'Grey  /  equipment allowance',12)
    label(1285,735,'Small dark square  /  column grid',12)
    label(1285,776,'Hover over a fixture for dimensions.',12)
    label(1285,796,'Unfilled openings await sized assets.',12)
    label(1285,837,'↑ N  ·  Grid squares are 1 m',14,'#185b62',weight=700)
    by=miny+180;bx=minx+150
    line(bx,by,bx+1000,by,'#233448',3)
    for x,t in ((bx,'0'),(bx+500,'5'),(bx+1000,'10 m')):
        line(x,by-24,x,by+24,'#233448',2);tx,ty=xy(x,by);label(tx,ty+23,t,11)
    label(70,1041,'ARCHITECTURAL PLAN  /  centimetres in Unreal  /  4.0 m floor-to-floor  /  8.0 m structural grid',13,'#506474')
    rows.append('</svg>')
    safe=plan['name'].lower()
    (OUT/f'{safe}.svg').write_text('\n'.join(rows),encoding='utf-8')


for plan in plans.values(): render(plan)
data=dict(plans=plans,columns=COLS,stairs=STAIRS,maintenance_shaft=MAINTENANCE_SHAFT,
          lift_bank=LIFT_BANK,footprint=[0,0,4800,3200])
(OUT/'echowell_plan.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
print(', '.join(f'{key}: {len(p["rooms"])} named spaces' for key,p in plans.items()))
