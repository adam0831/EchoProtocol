"""Refine three areas of the existing estate Landscape in centimetres."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


def ease(low, high, value):
    blend = np.clip((value-low)/(high-low), 0, 1)
    return blend**2 * (3-2*blend)


def soft_box(x, y, box, feather):
    left, bottom, right, top = box
    outside = np.maximum.reduce([left-x, x-right, bottom-y, y-top])
    return 1-ease(0, feather, outside)


def follow(x, y, path):
    distance = np.full_like(x, np.inf, dtype=float)
    elevation = np.zeros_like(distance)
    for (ax,ay,az),(bx,by,bz) in zip(path,path[1:]):
        dx,dy = bx-ax, by-ay
        t = np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy),0,1)
        d = np.hypot(x-(ax+t*dx), y-(ay+t*dy))
        closer = d < distance
        distance = np.minimum(distance, d)
        elevation[closer] = (az+(bz-az)*t)[closer]
    return distance,elevation


def helipad(x, y, height, design, _ditch):
    _, left, bottom, width, depth, _ = next(row for row in design['site'] if row[0]=='Helipad')
    box = [100*left,100*bottom,100*(left+width),100*(bottom+depth)]
    # Extend the level support beyond the future slab and feather the cut/fill into the lawn.
    support = [box[0]-100,box[1]-100,box[2]+100,box[3]+100]
    shoulder = soft_box(x,y,support,425)
    height = height+(-28-height)*shoulder
    access = [(3000,3700,-15),(3450,3900,-20),(3900,4200,-26),(4200,4400,-28),(5100,4700,-28)]
    distance,level = follow(x,y,access)
    height += (level-height)*(1-ease(90,260,distance))*(1-shoulder)
    checks = {'box_cm':box,'datum_cm':-28,'access':access,'level_shoulder_cm':100}
    return height, checks


def storm(x, y, height, _design, ditch):
    upstream = [[*point['xy'],point['bed_z']] for point in ditch['bed']]
    receiver = [(4785,2360,-391.5),(4700,2390,-395.8),(4660,2450,-401),
                (4650,2530,-407),(4680,2620,-420),(4740,2700,-432)]
    distance,grade = follow(x,y,upstream)
    preserve_portal = ease(1630,1770,y)
    preserve_pipe = 1-ease(2260,2340,y)
    upstream_weight = (1-ease(60,225,distance))*preserve_portal*preserve_pipe
    height = height+(grade-height)*upstream_weight
    distance,grade = follow(x,y,receiver)
    # Carry the shallow tail away from the old receiving bank without changing the pipe bedding.
    tail_weight = (1-ease(55,235,distance))*(1-ease(4785,4855,x))*ease(2250,2325,y)
    height += (grade-height)*tail_weight
    checks = {'bed_width_cm':120,'upstream':upstream,'receiving_cut':receiver,
              'preserved_footpath':True,'preserved_bore_cm':35}
    return height, checks


def hills(x, y, height, _design, _ditch):
    # Keep the mansion, gate approach, helipad and all drainage on the finished datum.
    protected = [-3000,-4650,7250,6500]
    west,south,east,north = protected
    dx = np.maximum(0,np.maximum(west-x,x-east))
    dy = np.maximum(0,np.maximum(south-y,y-north))
    distance = np.hypot(dx,dy)

    # Overlapping low, broad ridges read as foothills rather than a circular berm.
    def ridge(cx,cy,wx,wy,amplitude,angle):
        u = (x-cx)*np.cos(angle)+(y-cy)*np.sin(angle)
        v = -(x-cx)*np.sin(angle)+(y-cy)*np.cos(angle)
        return amplitude*np.exp(-.5*((u/wx)**2+(v/wy)**2))

    ridges = (ridge(-13700,10400,4400,9300,440,.63) +
              ridge(-17800,-7400,5100,8700,360,-.47) +
              ridge(3100,16700,6200,4600,450,-.62) +
              ridge(18100,11000,5100,9400,410,.57) +
              ridge(12700,-13700,7400,3900,420,-.43))
    ground_detail = 52*np.sin((x-y*.57)/1870.) + 31*np.sin((y+x*.42)/1470.)
    foothills = -40 + 1725*ease(900,16600,distance)
    foothills += (ridges+ground_detail)*ease(550,5200,distance)
    height = height+(foothills-height)*ease(450,2500,distance)
    checks = {'protected_estate_cm':protected,'effect_begins_cm':450,
              'ground_size_cm':50400,'outer_hill_peak_cm':float(height.max())}
    return height, checks


def rim(x,y,height,visibility):
    # Bury the tunnel roof behind the headwall. The one-cell visibility strip
    # spans the steep grade transition directly over the concrete apron.
    cover = (soft_box(x,y,[4740,1350,5100,1720],115)
             *(1-ease(5100,5150,x))*(1-ease(1700,1750,y)))
    height = height+(np.maximum(height,-96)-height)*cover
    old_cut = (x>=4800)&(x<=5250)&(y>=1350)&(y<=1750)
    visibility[old_cut] = 0
    new_cut = (x>=5100)&(x<=5150)&(y>=1450)&(y<=1650)
    visibility[new_cut] = 255
    return height, {'earth_cover_min_cm':-96,'visibility_strip_cm':[5100,1450,5150,1650]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('helipad','storm','hills','rim'))
    parser.add_argument('source', type=Path)
    parser.add_argument('project', type=Path)
    args = parser.parse_args()
    folder = args.source
    spec_path = folder/'estate_grade.json'
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    design = json.loads((args.project/'docs/floorplans/mansion_design.json').read_text(encoding='utf-8'))
    ditch = json.loads((args.project/'AI/mansion_ditch_outlet.json').read_text(encoding='utf-8'))
    size = spec['vertices']
    spacing = spec['spacing_cm']
    a,b = spec['origin_cm']
    x,y = np.meshgrid(a+spacing*np.arange(size),b+spacing*np.arange(size))
    units = spec['z_scale']/128
    original = np.fromfile(folder/'estate_grade.r16',dtype='<u2').reshape(size,size)
    heights = (original.astype(float)-32768)*units
    if args.stage=='rim':
        mask = folder/'estate_visibility.r8'
        visibility = np.fromfile(mask,dtype=np.uint8).reshape(size,size)
        revised,checks = rim(x,y,heights,visibility)
        visibility.tofile(mask)
        spec['checkpoint_edits']['drain']['portal_cut_cm'] = checks['visibility_strip_cm']
    else:
        revised, checks = {'helipad':helipad,'storm':storm,'hills':hills}[args.stage](x,y,heights,design,ditch)
    result = np.rint(32768+revised/units).astype('<u2')
    changed = int(np.count_nonzero(result!=original))
    assert changed > 0, f'{args.stage} must be generated from that step’s input grade'
    assert result.min()>0 and result.max()<65535
    if args.stage=='hills':
        w,s,e,n = checks['protected_estate_cm']
        protected = (x>=w)&(x<=e)&(y>=s)&(y<=n)
        assert np.array_equal(result[protected],original[protected])
        gy,gx = np.gradient(revised,spacing)
        outer = ~protected
        checks['outer_max_percent'] = round(float(np.hypot(gx,gy)[outer].max())*100,2)
        assert checks['outer_max_percent'] < 32
    spec.setdefault('checkpoint_edits',{})[args.stage] = dict(checks,changed_vertices=changed)
    spec['min_z_m'] = round(float((float(result.min())-32768)*units/100),4)
    spec['max_z_m'] = round(float((float(result.max())-32768)*units/100),4)
    spec['sha256'] = hashlib.sha256(result.tobytes()).hexdigest()
    result.tofile(folder/'estate_grade.r16')
    Image.fromarray(result).save(folder/'estate_grade.png')
    spec_path.write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
    print(args.stage,changed,'changed heights')


if __name__=='__main__':
    main()
