"""Paint named parts of the estate's continuous Landscape without changing grade."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


NAMES = ('Lawn','Meadow','Soil','Gravel','Rock','Asphalt')
TINTS = {
    'Lawn': [.58,1.13,.80],
    'Meadow': [.66,1.02,.78],
    'Soil': [.33,.29,.25],
    'Gravel': [.93,.96,1.0],
    'Rock': [.79,.85,.89],
}


def smooth(low,high,v):
    t = np.clip((v-low)/(high-low),0,1)
    return t*t*(3-2*t)


def rounded_box(x,y,edges,radius):
    w,s,e,n = edges
    a = abs(x-(w+e)*.5)-(e-w)*.5+radius
    b = abs(y-(s+n)*.5)-(n-s)*.5+radius
    return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-radius


def path_range(x,y,points):
    radius = np.full_like(x,np.inf,dtype=float)
    for (ax,ay),(bx,by) in zip(points,points[1:]):
        a,b = bx-ax,by-ay
        projection = np.clip(((x-ax)*a+(y-ay)*b)/(a*a+b*b),0,1)
        radius = np.minimum(radius,np.hypot(x-ax-projection*a,y-ay-projection*b))
    return radius


def add(paint,layer,amount):
    # Leave the road's asphalt share exact, even where a soft border meets it.
    paint[:5] *= 1-amount
    paint[NAMES.index(layer)] += (1-paint[5])*amount


def lawn(paint,x,y,_height,_spec):
    drift = 22*np.sin(x/233.+y/153.)+16*np.sin(y/119.-x/401.)
    zone = np.zeros_like(x,dtype=float)
    areas = [
        (-2240,380,-140,2820),(-600,3680,3070,5600),
        (-2090,2780,-170,3280),(-1200,-250,20,380),
        (2190,-880,2410,-160),(3400,2780,4020,3670),
    ]
    for limits in areas:
        distance = rounded_box(x,y,limits,160)+drift
        zone = np.maximum(zone,1-smooth(-72,185,distance))
    # Blend low variation through the mowing, while leaving existing beds and paths.
    variation = .92+.065*np.sin(x/740.+.6*np.sin(y/410.))*np.cos(y/450.)
    reservation = 1-smooth(.2,.75,np.maximum(paint[2],paint[3]))
    add(paint,'Lawn',np.clip(variation*zone*reservation,0,1))
    return dict(points=[('west lawn','Lawn',-1850,1800,215),('house lawn','Lawn',-1050,1800,215),
                        ('north lawn','Lawn',1000,4600,215),('north lawn east','Lawn',2400,4700,215),
                        ('road','Asphalt',1000,-1900,225)],tints=['Lawn'])


def garden(paint,x,y,_height,spec):
    wiggle = 9*np.sin(x/117.+y/71.)+7*np.sin(y/193.-x/53.)
    beds = [
        (-430,810,235,340),(-1720,920,250,390),(-730,2430,285,220),
        (1000,3650,410,113),(2610,3680,170,138),
        (-950,4010,395,135),(353,-1570,190,360),
    ]
    planting = np.zeros_like(x,dtype=float)
    for cx,cy,a,b in beds:
        distance = np.hypot((x-cx)/a,(y-cy)/b)
        planting = np.maximum(planting,.98*(1-smooth(.64,1.32,distance+wiggle/170)))
    paths = [
        ([(-1850,3140),(-1140,3130),(-300,3130),(410,3110),(1050,3220),(1850,3250)],80,160),
        ([(1870,3250),(2350,3420),(3000,3700),(3450,3900),(3900,4200),(4200,4400)],67,148),
        ([(m*100,n*100) for m,n,*_ in spec['maintenance_path_m']],54,121),
    ]
    gravel = np.zeros_like(x,dtype=float)
    for points,solid,edge in paths:
        distance = path_range(x,y,points)+wiggle
        gravel = np.maximum(gravel,.99*(1-smooth(solid,edge,distance)))
    # Remove the provisional blanket of gravel around the pool and terrace.
    # Its precise circulation strips below take over, with soft planted edges.
    open_garden = 1-smooth(-40,210,rounded_box(x,y,(-2180,2850,3030,4030),95))
    former_gravel = .97*paint[3]*open_garden*(1-gravel)
    paint[3] -= former_gravel
    paint[0] += former_gravel
    add(paint,'Soil',planting*(1-gravel))
    add(paint,'Gravel',gravel)
    return dict(points=[('west bed','Soil',-1700,900,217),('house bed','Soil',-450,800,217),
                        ('north bed','Soil',1000,3650,217),('pool path','Gravel',-1100,3150,225),
                        ('terrace path','Gravel',1050,3200,225),('helipad walk','Gravel',3450,3900,225),
                        ('service walk','Gravel',4600,1050,225),('road','Asphalt',1000,-1900,225)],
                tints=['Soil','Gravel'])


def hills(paint,x,y,height,spec):
    w,s,e,n = spec['checkpoint_edits']['hills']['protected_estate_cm']
    u = np.maximum(0,np.maximum(w-x,x-e))
    v = np.maximum(0,np.maximum(s-y,y-n))
    distance = np.hypot(u,v)
    zone = smooth(435,2850,distance)
    gy,gx = np.gradient(height,spec['spacing_cm'])
    slope = np.hypot(gy,gx)
    grain = (.50+.24*np.sin((y+x*.71)/2220.)+
             .14*np.sin((x-y*1.07)/1030.)+.10*np.sin((x+y)/457.))
    soil = .06+.38*smooth(.30,.78,grain)*(.67+.33*smooth(.043,.12,slope))
    rock = .59*smooth(.103,.226,slope)*smooth(.27,.65,
             .48+.21*np.sin((x-y*.8)/1460.)+.18*np.sin((y+x*.6)/831.))
    add(paint,'Meadow',zone)
    add(paint,'Soil',soil*zone)
    add(paint,'Rock',rock*zone)
    return dict(points=[('outer meadow','Meadow',14500,14500,128),
                        ('west meadow','Meadow',-13100,12300,128),
                        ('road','Asphalt',1000,-1900,225)],
                tints=['Meadow','Rock'],rock_tiles_required=450,soil_tiles_required=2500)


def write_stage(stage,root):
    terrain = root/'SourceArt/MansionLandscape'
    original_grade = (terrain/'estate_grade.r16').read_bytes()
    spec = json.loads((terrain/'estate_grade.json').read_text(encoding='utf-8'))
    side = spec['vertices']
    step = spec['spacing_cm']
    left,bottom = spec['origin_cm']
    x,y = np.meshgrid(left+step*np.arange(side),bottom+step*np.arange(side))
    assert tuple(spec['layer_names'])==NAMES
    layers = np.array([np.fromfile(terrain/(name+'.r8'),dtype=np.uint8).reshape(side,side) for name in NAMES])
    assert np.all(layers.sum(axis=0)==255)
    paint = layers.astype(float)/255
    height = (np.frombuffer(original_grade,dtype='<u2').reshape(side,side).astype(float)-32768)*spec['z_scale']/128
    design = {'lawn':lawn,'garden':garden,'hills':hills}[stage](paint,x,y,height,spec)
    raw = np.rint(paint*255).astype(np.int16)
    correction = 255-raw.sum(axis=0)
    largest = raw[:5].argmax(axis=0)[None,...]
    np.put_along_axis(raw,largest,np.take_along_axis(raw,largest,axis=0)+correction[None,...],axis=0)
    assert raw.min()>=0 and raw.max()<=255 and np.all(raw.sum(axis=0)==255)
    assert np.array_equal(raw[5],layers[5])
    if stage=='hills':
        w,s,e,n = spec['checkpoint_edits']['hills']['protected_estate_cm']
        inner = (x>=w)&(x<=e)&(y>=s)&(y<=n)
        assert np.array_equal(raw[:,inner],layers[:,inner])
        beyond = ~inner
        assert np.count_nonzero((raw[4]>35)&beyond)>design['rock_tiles_required']
        assert np.count_nonzero((raw[2]>75)&beyond)>design['soil_tiles_required']
    points = []
    for label,layer,ax,ay,minimum in design['points']:
        ix,iy = round((ax-left)/step),round((ay-bottom)/step)
        value = int(raw[NAMES.index(layer),iy,ix])
        assert value>=minimum,(label,layer,ax,ay,value,minimum)
        points.append(dict(label=label,layer=layer,x_cm=ax,y_cm=ay,minimum=minimum,source=value))
    manifest = terrain/'estate_paint.json'
    data = json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else {'tints':{},'stages':{}}
    design['points'] = points
    design['changed_vertices'] = int(np.count_nonzero(np.any(raw!=layers,axis=0)))
    assert design['changed_vertices']>0
    data['grade_sha256'] = hashlib.sha256(original_grade).hexdigest()
    data['tints'].update({name:TINTS[name] for name in design['tints']})
    if stage=='hills':
        data['far_detail'] = True
    data['stages'][stage] = design
    data['layers'] = {name:hashlib.sha256(raw[i].astype(np.uint8).tobytes()).hexdigest()
                      for i,name in enumerate(NAMES)}
    for i,name in enumerate(NAMES):
        mask = raw[i].astype(np.uint8)
        mask.tofile(terrain/(name+'.r8'))
        Image.fromarray(mask).save(terrain/(name+'.png'))
    manifest.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print(stage,design['changed_vertices'],'painted vertices')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage',choices=('lawn','garden','hills'))
    parser.add_argument('project',type=Path)
    args = parser.parse_args()
    write_stage(args.stage,args.project)
