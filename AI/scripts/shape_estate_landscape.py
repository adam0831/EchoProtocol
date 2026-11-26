"""Turn the estate plan and ditch grades into one editable Unreal height field."""

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


PROJECT = Path('D:/Projects/Faultline')
OUT = Path('estate-landscape-grade-stage')
SIZE = 1009
STEP_M = .50
ORIGIN_M = (-230.,-238.)
Z_SCALE = 20.
LAYER_NAMES = ('Lawn','Meadow','Soil','Gravel','Rock','Asphalt')


def read(path):
    return json.loads((PROJECT/path).read_text(encoding='utf-8'))


def smooth(low,high,value):
    alpha = np.clip((value-low)/(high-low),0.,1.)
    return alpha*alpha*(3.-2.*alpha)


def rect(box):
    x,y,width,depth = box
    return np.maximum.reduce((x-X,X-(x+width),y-Y,Y-(y+depth)))


def ellipse(x,y,rx,ry):
    return np.sqrt(((X-x)/rx)**2+((Y-y)/ry)**2)


def soft_rect(box,feather):
    return 1.-smooth(0.,feather,rect(box))


def along(points):
    distance_sq = np.full_like(X,np.inf)
    elevation = np.zeros_like(X)
    for (ax,ay,az),(bx,by,bz) in zip(points,points[1:]):
        dx,dy = bx-ax,by-ay
        length_sq = dx*dx+dy*dy
        assert length_sq>0.
        amount = np.clip(((X-ax)*dx+(Y-ay)*dy)/length_sq,0.,1.)
        current = (X-ax-amount*dx)**2+(Y-ay-amount*dy)**2
        nearest = current<distance_sq
        elevation[nearest] = (az+(bz-az)*amount)[nearest]
        distance_sq[nearest] = current[nearest]
    return np.sqrt(distance_sq),elevation


def blend(surface,target,weight):
    return surface+(target-surface)*weight


def sample(grid,x,y):
    a,b = (x-ORIGIN_M[0])/STEP_M,(y-ORIGIN_M[1])/STEP_M
    u,v = int(a),int(b)
    return float((grid[v,u]*(1-a+u)+grid[v,u+1]*(a-u))*(1-b+v)
                 +(grid[v+1,u]*(1-a+u)+grid[v+1,u+1]*(a-u))*(b-v))


plan = read('docs/floorplans/mansion_design.json')
site = {name:[x,y,width,depth] for name,x,y,width,depth,_ in plan['site']}
ditch_plan = read('AI/mansion_ditch_outlet.json')
axis_x = ORIGIN_M[0]+STEP_M*np.arange(SIZE)
axis_y = ORIGIN_M[1]+STEP_M*np.arange(SIZE)
X,Y = np.meshgrid(axis_x,axis_y)

# Scale changes gradually from regularly maintained ground to a distant hill belt.
edge = rect(plan['plot'][:2]+[plan['plot'][2]-plan['plot'][0],plan['plot'][3]-plan['plot'][1]])
radial = np.hypot(X-22.,Y-14.)
angle = np.arctan2(Y-14.,X-22.)
ripple = .55*np.sin(X/14.+.4*np.sin(Y/24.))+.35*np.cos(Y/16.-X/37.)
high_country = smooth(60.,182.,radial)*(12.4+3.9*np.sin(angle*3.1+1.)+1.4*np.cos(angle*7.))
far_ridges = smooth(125.,230.,radial)*(4.3+2.9*np.cos(X/28.+Y/45.)+1.5*np.sin(Y/19.))
elevation = blend(-.22+.17*ripple, -.7+ripple+high_country+far_ridges, smooth(3.,38.,edge))
elevation -= smooth(46.,72.,X)*(1-smooth(72.,115.,X))*(1-smooth(20.,49.,np.abs(Y-16.)))*1.15

pads = {
    'Mansion': -.02,
    'Main gate / guard': -.02,
    'Entry drive': -.02,
    'Visitor forecourt': -.02,
    'Garage apron': -.02,
    'Service road': -.07,
    'Service gate': -.07,
    'Service yard': -.08,
    'Garden terrace': -.04,
    'Outdoor pool': -.12,
    'Pool house': -.11,
    'Helipad': -.28,
}
for name,z in pads.items():
    elevation = blend(elevation,z,soft_rect(site[name],4.2 if name.startswith('Service') else 2.5))
elevation = blend(elevation,-.02,soft_rect([5,-37,10,5],2.5))

maintenance = [(36,11.5,-.02),(39,11.5,-.08),(42,11.5,-.20),(46,10.5,-.43),
               (51,9.6,-.93),(56.4,14.75,-1.64),(61,14,-1.85)]
walk_range,walk_height = along(maintenance)
elevation = blend(elevation,walk_height,1-smooth(.75,3.25,walk_range))
swale_points = [(p['xy'][0]/100.,p['xy'][1]/100.,p['bed_z']/100.) for p in ditch_plan['bed']]
crossing = ditch_plan['pipe_crossing']
swale_points.append((crossing['end'][0]/100.,crossing['end'][1]/100.,crossing['bed_end']/100.))
swale_points.extend((x/100.,y/100.,z/100.) for x,y,z,_ in ditch_plan['receiving_ground'])
swale_range,swale_height = along(swale_points)
ditch_banks = (1-smooth(.60,4.6,swale_range))*smooth(.90,2.0,walk_range)
elevation = blend(elevation,swale_height,ditch_banks)
# Keep the building and paved pads at their own datum where neighbouring feather zones overlap.
for name,z in pads.items():
    if name!='Service yard':
        elevation = np.where(rect(site[name])<0.,z,elevation)

sized = np.rint(32768. + elevation*100.*128./Z_SCALE)
assert sized.min()>0 and sized.max()<65535
encoded = sized.astype('<u2')
recovered = (encoded.astype(np.float64)-32768.)*Z_SCALE/128./100.

# Give the cultivated estate organic bed edges and reserve clear, softly blended circulation.
broken_edge = .28*np.sin(1.1*X+.45*Y)+.20*np.cos(1.4*Y-.3*X)
estate = 1-smooth(-2.,9.,edge+broken_edge*.8)
garden_bed = np.zeros_like(X)
for x,y,rx,ry in [(-4,2,3.1,4.5),(-10,12,4.3,2.7),(22,-7,2.6,3.1),
                   (4,33,3.6,1.7),(28,32,2.0,2.9),(-7,36,2.8,2.2),(12,-26,1.3,4.1),
                   (6,-17,1.0,3.4),(38,19,2.9,4.2),(40,33,2.2,4.6)]:
    garden_bed = np.maximum(garden_bed,1-smooth(.60,1.22,ellipse(x,y,rx,ry)+broken_edge*.30))
gravel_walk = np.maximum(1-smooth(.58,1.35,walk_range+broken_edge*.25),
                         soft_rect(site['Garden terrace'],.9)*.83)
gravel_walk = np.maximum(gravel_walk,soft_rect([-16.8,32.3,15.6,6.4],1.2)*.86)
hard = np.zeros_like(X)
for name in ('Main gate / guard','Entry drive','Visitor forecourt','Garage apron','Service road','Service gate','Helipad'):
    hard = np.maximum(hard,1-smooth(-.34,.74,rect(site[name])+broken_edge*.14))
hard = np.maximum(hard,1-smooth(-.34,1.5,rect([7,-41,6,10])+broken_edge*.14))
dzdy,dzdx = np.gradient(recovered,STEP_M)
incline = np.hypot(dzdx,dzdy)
exposed_rock = .63*smooth(.15,.31,incline)*smooth(8.,55.,edge)
exposed_rock = np.maximum(exposed_rock,.80*(1-smooth(.62,3.6,swale_range+broken_edge*.18))
                          * smooth(.23,.59,incline))
soil = np.maximum(.89*garden_bed,
                  (1-estate)*(.15+.19*smooth(-.1,.75,np.sin(X/12.)+np.cos(Y/19.))))
soil = np.maximum(soil,.69*(1-smooth(.85,4.65,swale_range+broken_edge*.24))*smooth(.12,.4,incline))
gravel = np.maximum(.92*gravel_walk,.78*(1-smooth(.24,.78,swale_range)))
soil_under_house = .55*(1-smooth(-.3,.45,rect(site['Mansion'])))
soil = np.maximum(soil,soil_under_house)

paint = np.zeros((6,SIZE,SIZE),dtype=float)
paint[0] = estate
paint[1] = 1-estate
for index,weight in ((2,soil),(4,exposed_rock),(3,gravel),(5,.96*hard)):
    paint *= 1-weight
    paint[index] += weight
weights = np.floor(paint*255+.5).astype(np.int32)
remaining = 255-weights.sum(axis=0)
winner = paint.argmax(axis=0)
np.put_along_axis(weights,winner[None,...],
                  np.take_along_axis(weights,winner[None,...],axis=0)+remaining[None,...],axis=0)
assert weights.min()>=0 and weights.max()<=255 and np.all(weights.sum(axis=0)==255)

checks=[]
for name,z in pads.items():
    x,y,w,h = site[name]
    inset = 2 if name=='Service yard' else .5
    zone = recovered[(X>x+inset)&(X<x+w-inset)&(Y>y+inset)&(Y<y+h-inset)]
    allowed = .007 if name not in ('Service yard','Main gate / guard','Garage apron','Service road') else .45
    checks.append(dict(name=name,target_z_m=z,min_z_m=round(float(zone.min()),4),
                       max_z_m=round(float(zone.max()),4),allowed_spread_m=allowed))
    assert zone.max()-zone.min()<=allowed,name
grades=[]
for (a,b,c),(d,e,f) in zip(maintenance,maintenance[1:]):
    total = np.hypot(d-a,e-b)
    n = int(total*2)+1
    values = [sample(recovered,a+(d-a)*i/n,b+(e-b)*i/n) for i in range(n+1)]
    grades.extend(abs(last-first)/(total/n) for first,last in zip(values,values[1:]))
assert max(grades)<.18

OUT.mkdir(exist_ok=True)
encoded.tofile(OUT/'estate_grade.r16')
for name,channel in zip(LAYER_NAMES,weights):
    raw = channel.astype(np.uint8)
    raw.tofile(OUT/f'{name}.r8')
    Image.fromarray(raw).save(OUT/f'{name}.png')
spec=dict(
    vertices=SIZE,origin_cm=[value*100 for value in ORIGIN_M],spacing_cm=STEP_M*100,z_scale=Z_SCALE,
    sha256=hashlib.sha256((OUT/'estate_grade.r16').read_bytes()).hexdigest(),
    layer_names=list(LAYER_NAMES),pad_checks=checks,maintenance_path_m=maintenance,
    ditch_path_m=swale_points,min_z_m=round(float(recovered.min()),4),
    max_z_m=round(float(recovered.max()),4),max_walk_grade=round(float(max(grades)),5),
    playable_bounds_cm=[-4800,-5900,9000,8300],
    outdoor_audit_paths_m={
        'front':[ [10,-41], *plan['entries']['front'] ],
        'service':plan['entries']['service'],
        'maintenance':[row[:2] for row in maintenance],
        'drain_bank':[[48,13.2],[49,16],[49,21.5],[47,26.8]],
        'helipad':plan['extractions']['helipad'],
        'garden':plan['extractions']['garden'][1:],
        'east_stair':plan['extractions']['east_stair'][1:],
        'garage':plan['extractions']['garage'],
        'pool_garden':[[-19,31],[-2,31],[7,33],[18,33]],
    },
)
(OUT/'estate_grade.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
Image.fromarray(encoded).save(OUT/'estate_grade.png')
print(f'{SIZE} x {SIZE} heights, {len(pads)} pads, walk grade {max(grades):.1%}, '
      f'terrain elevation {spec["min_z_m"]:.2f} to {spec["max_z_m"]:.2f} m.')
