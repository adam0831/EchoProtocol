"""Validate and draw original meter-based mansion plans for design review."""
import argparse
import json
import math
import textwrap
from collections import defaultdict, deque
from itertools import combinations
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from mansion_plan_data import CORES, ENTRIES, EXITS, FLOORS, FURNITURE, HOOKS, PLOT, SITE, SOUND


ROOT = Path(__file__).resolve().parent
COLORS = {
    'public':'#e7d5ac','private':'#dfcfde','service':'#d1d9d6','security':'#efc5b7',
    'leisure':'#c4dfe4','core':'#b8c3dc','outside':'#dbe6c7',
}
FONT_DIR = Path('C:/Windows/Fonts')
PROJECT_NAME = 'Echo Protocol'


def font(size, bold=False):
    return ImageFont.truetype(str(FONT_DIR / ('segoeuib.ttf' if bold else 'segoeui.ttf')), size)


def overlap(a, b):
    x, y, w, d = a
    u, v, s, t = b
    return min(x+w,u+s) - max(x,u) > 1e-7 and min(y+d,v+t) - max(y,v) > 1e-7


def side(bounds, direction):
    x, y, w, d = bounds
    return {'N':('H',y+d,x,x+w), 'S':('H',y,x,x+w), 'E':('V',x+w,y,y+d), 'W':('V',x,y,y+d)}[direction]


def opening_points(bounds, direction, center, width):
    axis, value, start, end = side(bounds, direction)
    low, high = center - width / 2, center + width / 2
    assert start+.05 <= low and high <= end-.05, (bounds,direction,center,width)
    first = (low,value) if axis == 'H' else (value,low)
    last = (high,value) if axis == 'H' else (value,high)
    return axis, value, low, high, first, last


def bridge_points(bounds, out, direction, center, width, rooms, allow_outdoor):
    axis, value, low, high, first, last = opening_points(bounds, direction, center, width)
    opposite = {'N':'S','S':'N','E':'W','W':'E'}[direction]
    if out in rooms:
        target = rooms[out]
        target_axis, target_value, target_lo, target_hi = side(target[2:6], opposite)
        assert axis == target_axis and abs(value - target_value) < 1e-7
        assert target_lo+.05 <= low and high <= target_hi-.05, (out, target, first, last)
        if allow_outdoor:
            assert target[6] == 'outside'
    else:
        assert out == 'OUT'
        for other in rooms.values():
            target_axis, target_value, target_lo, target_hi = side(other[2:6], opposite)
            assert axis != target_axis or abs(value-target_value) > 1e-7 or min(high,target_hi) <= max(low,target_lo), (other,first,last)
    return axis, value, low, high, first, last


def door_leaves(axis, direction, first, last, width, kind):
    normal = {'N':(0,1),'E':(1,0),'S':(0,-1),'W':(-1,0)}[direction]
    vector = (1,0) if axis == 'H' else (0,1)
    if kind == 'swing':
        return [(first,vector,normal,width)]
    if kind == 'double':
        return [(first,vector,normal,width/2),(last,(-vector[0],-vector[1]),normal,width/2)]
    return []


def leaf_point(hinge, edge, normal, radius, radians):
    return (hinge[0]+radius*(edge[0]*math.cos(radians)+normal[0]*math.sin(radians)),
            hinge[1]+radius*(edge[1]*math.cos(radians)+normal[1]*math.sin(radians)))


def validate():
    result = {}
    for code, floor in FLOORS.items():
        rooms = {room[0]:room for room in floor['rooms']}
        assert len(rooms) == len(floor['rooms'])
        for left,right in combinations(rooms.values(),2):
            assert not overlap(left[2:6],right[2:6]), (code,left[0],right[0])
        area = sum(room[4]*room[5] for room in rooms.values() if room[6] != 'outside')
        assert area == floor['area'], (code,area)
        checked = defaultdict(list)
        connected = defaultdict(set)
        for a,b,direction,middle,width,kind in floor['doors']:
            assert width >= .9
            axis, value, low, high, first, last = bridge_points(rooms[a][2:6], b, direction, middle, width, rooms, False)
            checked[(axis,value)].append((low,high,f'{a} to {b}'))
            if b != 'OUT':
                connected[a].add(b)
                connected[b].add(a)
            for hinge,edge,normal,radius in door_leaves(axis,direction,first,last,width,kind):
                for room,x,y,w,d,label in FURNITURE[code]:
                    if room != b:
                        continue
                    for angle in range(19):
                        for piece in range(1,11):
                            u,v = leaf_point(hinge,edge,normal,radius*piece/10,angle*math.pi/36)
                            assert not (x < u < x+w and y < v < y+d),(code,a,b,label)
        for room,direction,middle,width,near in floor['windows']:
            axis,value,low,high,first,last = bridge_points(rooms[room][2:6],near,direction,middle,width,rooms,True)
            checked[(axis,value)].append((low,high,f'{room} window'))
        for side_id,opens in checked.items():
            for one,two in zip(sorted(opens),sorted(opens)[1:]):
                assert one[1] + .03 <= two[0], (code,side_id,one,two)

        pending = deque([floor['root']])
        visited = set()
        while pending:
            name = pending.popleft()
            if name not in visited:
                visited.add(name)
                pending.extend(connected[name]-visited)
        assert set(rooms) - visited <= {'VOID','LIGHT'}, (code,set(rooms)-visited)
        for room,x,y,width,depth,label in FURNITURE[code]:
            _,_,rx,ry,rw,rd,_ = rooms[room]
            assert rx <= x and ry <= y and x+width <= rx+rw and y+depth <= ry+rd,(code,room,label)
        for hook,x,y in HOOKS[code]:
            assert any(r[2] <= x <= r[2]+r[4] and r[3] <= y <= r[3]+r[5] for r in rooms.values()), (code,hook)
        if code != 'G':
            assert rooms['SVC'][2:6] == CORES['service'] and rooms['LIFT'][2:6] == CORES['lift']
        result[code] = dict(area_m2=area, illustrated_spaces=len(rooms), reachable_spaces=len(visited),
                            openings=len(floor['doors']), windows=len(floor['windows']), fittings=len(FURNITURE[code]))
    for group in (ENTRIES,EXITS):
        assert all(PLOT[0] <= x <= PLOT[2] and PLOT[1] <= y <= PLOT[3] for line in group.values() for x,y in line)
    stealth_length = 2 * sum(math.dist(a,b) for a,b in zip(ENTRIES['storm'], ENTRIES['storm'][1:]))
    estimated_seconds = stealth_length / 1.6 + 6
    assert estimated_seconds < 40
    return dict(floors=result, designated_area_m2=sum(floor['area'] for floor in FLOORS.values()),
                stealth_round_trip_m=round(stealth_length,2),
                stealth_model=dict(walk_mps=1.6, seconds_for_interactions=6, estimated_seconds=round(estimated_seconds,2)),
                verification='Schematic consistency checks only. Unreal collision, stairs, and mission timing remain runtime tests.')


class Plan:
    def __init__(self, bounds, pixels, tag, title, subtitle):
        self.bounds = bounds
        self.pixels = pixels
        self.margin = 105
        self.top = 140
        width = round((bounds[2]-bounds[0])*pixels) + 2*self.margin
        height = round((bounds[3]-bounds[1])*pixels) + 266
        self.image = Image.new('RGB',(width,height),'#faf7ee')
        self.draw = ImageDraw.Draw(self.image)
        self.draw.text((self.margin,20),PROJECT_NAME+'  /  '+tag,font=font(18,True),fill='#2a544b')
        self.draw.text((self.margin,42),title,font=font(39,True),fill='#122b28')
        self.draw.text((self.margin,98),subtitle,font=font(16),fill='#334b47')

    def point(self,x,y):
        west,south,east,north = self.bounds
        return (round(self.margin+(x-west)*self.pixels),round(self.top+(north-y)*self.pixels))

    def rect(self,x,y,width,depth,fill,outline=None,line=1):
        self.draw.rectangle((self.point(x,y+depth),self.point(x+width,y)),fill,outline,width=line)

    def line(self,points,fill,width=1):
        self.draw.line([self.point(*xy) for xy in points],fill,width=width)

    def grid(self):
        x0,y0,x1,y1 = self.bounds
        for x in range(x0,x1+1):
            self.line([(x,y0),(x,y1)], '#9eb0a3' if x%5==0 else '#c8cec0')
            if x%5==0:
                px,py = self.point(x,y0)
                self.draw.text((px,py+7),str(x),font=font(11), fill='#354542',anchor='mt')
        for y in range(y0,y1+1):
            self.line([(x0,y),(x1,y)], '#9eb0a3' if y%5==0 else '#c8cec0')
            if y%5==0:
                px,py = self.point(x0,y)
                self.draw.text((px-8,py),str(y),font=font(11),fill='#354542',anchor='rm')

    def label(self,x,y,text,size=13,color='#192d29',anchor='mm',bold=False):
        self.draw.text(self.point(x,y),text,font=font(size,bold),fill=color,anchor=anchor,stroke_width=1,stroke_fill='#f8f8ef')

    def legend(self):
        base = self.image.height - 61
        for i,(key,value) in enumerate(COLORS.items()):
            offset = self.margin+i*102
            self.draw.rectangle((offset,base,offset+16,base+14),value,'#576763')
            self.draw.text((offset+22,base-1),key.title(),font=font(13),fill='#2b3a37')
        self.draw.text((self.margin,base+27),'North is up. Grid 1 m. Blue lines are glazing. Door arcs show swing.  /  Schematic for Unreal layout review',font=font(13),fill='#334b47')
        px,py = self.point(self.bounds[2],self.bounds[3])
        self.draw.text((px+32,py+26),'N',font=font(20,True),fill='#18362c',anchor='mm')
        self.draw.polygon([(px+32,py+45),(px+23,py+64),(px+32,py+60),(px+41,py+64)],'#18362c')

    def write(self,path):
        self.image.save(path,optimize=True)


def draw_opening(plan,bounds,edge,center,width,kind):
    axis,value,low,high,start,stop = opening_points(bounds,edge,center,width)
    if kind == 'window':
        plan.line([start,stop],'#f9f8ed',6)
        plan.line([start,stop],'#2d8399',3)
        return
    plan.line([start,stop],'#faf7ee',7)
    if kind in ('roll','slide'):
        plan.line([start,stop],'#b26b39',3)
        return
    if kind == 'open':
        return
    for p,t,normal,length in door_leaves(axis,edge,start,stop,width,kind):
        q = (p[0]+length*normal[0],p[1]+length*normal[1])
        arc = [leaf_point(p,t,normal,length,k*math.pi/24) for k in range(13)]
        plan.line([p,q],'#a35633',2)
        plan.line(arc,'#a35633',1)


def room_plan(code, config, output):
    bounds = (0,0,36,28)
    plan = Plan(bounds,34,code,config['title'],
                f"Finished floor {config['z']:+.2f} m · {config['area']} m² scheduled area · 10 cm placement grid for the later Unreal build")
    rooms = {item[0]:item for item in config['rooms']}
    for name, label, x, y, width, depth, zone in rooms.values():
        plan.rect(x,y,width,depth,COLORS[zone])
    plan.grid()
    for name,label,x,y,width,depth,zone in rooms.values():
        plan.rect(x,y,width,depth,None,'#495953',3)

    for _,x,y,w,d,label in FURNITURE[code]:
        plan.rect(x,y,w,d,'#f7f4e8','#75876f')
        if w >= 1.2 and d >= .58:
            plan.label(x+w/2,y+d/2,label,10)
    for key,bounds in [('SVC',CORES['service']),('GRAND',CORES['grand'])]:
        if key in rooms or (key == 'GRAND' and code == 'G'):
            x,y,w,d = bounds
            for column in range(2):
                edge = x+.3+column*w/2
                for step in range(11):
                    h=y+1.2+step*.27
                    plan.line([(edge,h),(edge+w/2-.55,h)],'#4c5c72',2)
            plan.line([(x+w/2,y+.85),(x+w/2,y+4.0)],'#4c5c72',2)
    x,y,w,d = CORES['shaft']
    plan.rect(x,y,w,d,'#b7c6d3','#546675',2)
    plan.label(x+w/2,y+d/2,'Shaft',10)
    draw_opening(plan,CORES['shaft'],'S',x+w/2,1.05,'slide')
    for a,_,direction,center,width,kind in config['doors']:
        draw_opening(plan,rooms[a][2:6],direction,center,width,kind)
    for a,direction,center,width,_ in config['windows']:
        draw_opening(plan,rooms[a][2:6],direction,center,width,'window')
    for name,label,x,y,width,depth,zone in rooms.values():
        max_chars = max(9,int(width*4.45))
        lines = textwrap.wrap(label,max_chars)
        y_top = y+depth-.46
        block_height = .45*len(lines)+.28
        obstacles = [item[1:5] for item in FURNITURE[code] if item[0] == name]
        label_width = min(width-.16,max(2.1,.225*max(len(line) for line in lines)))
        for offset in (0,.45,.9,1.35,1.8,2.25):
            candidate = y_top-offset
            band = (x+(width-label_width)/2,candidate-block_height+.13,label_width,block_height)
            if band[1] >= y+.08 and not any(overlap(band,it) for it in obstacles):
                y_top = candidate
                break
        for row,sub in enumerate(lines):
            plan.label(x+width/2,y_top-.45*row,sub,14 if width>=4 else 12,bold=True)
        plan.label(x+width/2,y_top-.45*len(lines),f'{width:g} × {depth:g} m',11)
    for key,x,y in HOOKS[code]:
        mark = '#a94f38' if key.startswith('O') else '#2a6356'
        px,py = plan.point(x,y)
        plan.draw.ellipse((px-11,py-11,px+11,py+11),mark,'#fff7ed',width=2)
        plan.draw.text((px,py),key,font=font(11,True),fill='white',anchor='mm')
    if code == 'B1':
        plan.line(ENTRIES['storm'][1:],'#007978',4)
    plan.legend()
    plan.write(output/f'Mansion_{code}.png')


def site_plan(output):
    plan = Plan(PLOT,14,'SITE','Estate and mission routes','1 m grid · Exterior plan · Main gate south · Service gate east · Below-grade storm route shown in teal')
    plan.rect(PLOT[0],PLOT[1],PLOT[2]-PLOT[0],PLOT[3]-PLOT[1],'#dbe6c7')
    for label,x,y,w,d,zone in SITE:
        plan.rect(x,y,w,d,COLORS[zone],'#495953',2)
    plan.grid()
    west,south,east,north = PLOT
    for wall in ([(west,south),(west,north),(east,north),(east,-1)],
                 [(east,-7),(east,south),(13,south)],
                 [(7,south),(west,south)]):
        plan.line(wall,'#4b574d',4)
    for label,x,y,w,d,zone in SITE:
        if label in ('Entry drive','Service road','Culvert below','Garden stair discharge','Service gate','Helipad'):
            plan.label(x+w/2,y+d*.76,label,13,bold=True)
        else:
            plan.label(x+w/2,y+d/2,label,13,bold=True)
    for color,prefix,paths in (('#b57a19','Entry',ENTRIES),('#72479c','Exit',EXITS)):
        for name,points in paths.items():
            shade = '#007978' if name=='storm' else color
            plan.line(points,shade,4)
            for xy in (points[0],points[-1]):
                x,y = plan.point(*xy)
                plan.draw.ellipse((x-4,y-4,x+4,y+4),shade)
            x,y = points[len(points)//2]
            if name == 'garden':
                x,y = 18.2,38.0
            plan.label(x,y+1.7,f'{prefix} · {name.replace("_"," ")}',13,shade,bold=True)
    plan.legend()
    plan.write(output/'Mansion_Site.png')


parser = argparse.ArgumentParser()
parser.add_argument('output', type=Path)
parser.add_argument('--check-only', action='store_true')
args = parser.parse_args()
metrics = validate()
if not args.check_only:
    args.output.mkdir(parents=True,exist_ok=True)
    for code,floor in FLOORS.items():
        room_plan(code,floor,args.output)
    site_plan(args.output)
    (args.output/'mansion_design.json').write_text(json.dumps(
        dict(rooms=FLOORS,furniture=FURNITURE,hooks=HOOKS,cores=CORES,entries=ENTRIES,extractions=EXITS,
             site=SITE,plot=PLOT,floor_material_tags=SOUND,verification=metrics),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps(metrics,indent=2))
