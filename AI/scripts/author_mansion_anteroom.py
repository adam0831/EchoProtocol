"""Export a single fitted ground-floor part in original dimensions."""

import argparse
import json
from pathlib import Path
import sys

import bmesh
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from mansion_anteroom_plan import (ROOMS,cinema_screen,cinema_wall_panels,controlled_vestibule_floor,describe_room,dining_piers,east_canopy_neighbors,east_patio_roof_parts,family_patio_roof_parts,family_terrace_portal,front_hall_partition_cap,gallery_floor_structure,gallery_wall_with_doors,ground_gallery_cap,
                                  library_south_cap,master_dressing_lower_structure,master_lower_structure,roof_walk_decks,service_terrace_bearing,
                                  roof_route_guards,service_roof_decks,service_terrace_decks,skirting,south_roof_decks,
                                  study_facade_cap,suite_a_deck_bearings,suite_a_decks,
                                  suite_b_deck,suite_d_lower_structure,upper_utility_bearing)
from mansion_solid_faces import solid_faces
from mansion_pool_basin import pool_shell, pool_water
import mansion_outdoor_pool
import mansion_poolhouse
from mansion_service_crawlspaces import CRAWLSPACES,TRIMS,wall_with_opening
from mansion_ground_stair import (LOWER_GUARD, ROOF_EXIT_GUARD, ROOF_STAIR_DECK, ROOF_STAIR_DOOR_SURROUND,
                                  ROOF_STAIR_GUARD, UPPER_GUARD, UPPER_STAIRS_REVISED_GUARD)
from mansion_lift_landings import ground_shaft_guard
from mansion_roof_stair import ROOF_STAIR_HOUSE_GUARD,roof_landing_guard
from mansion_service_upstairs_plan import garage_deck,staff_hall_bearings


parser=argparse.ArgumentParser()
parser.add_argument('plan',type=Path)
parser.add_argument('room',choices=tuple(ROOMS))
parser.add_argument('part',choices=('floor','north','east','south','west','ceiling','door','finishwall','screen','basin','water','stair_guard','roof_stair_door','pave','edge','walk','bearing','glazing','upperband','westjoint','joinwall','blind'))
parser.add_argument('output',type=Path)
parser.add_argument('--crawlspace',choices=tuple(CRAWLSPACES))
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
plan=json.loads(args.plan.read_text(encoding='utf-8'))
room=describe_room(plan,args.room)
args.output.mkdir(parents=True,exist_ok=True)

def material(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def export(part,kind):
    if 'pieces' not in part:
        return
    vertices,faces=solid_faces(part['pieces'],part.get('cuts',[]))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    ox,oy,oz=part.get('origin',(*room['room'][:2],room['floor']))
    mesh=bpy.data.meshes.new(part['name'])
    mesh.from_pydata([((x-ox)/100,-(y-oy)/100,(z-oz)/100) for x,y,z in vertices],[],faces)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    assert all(edge.is_manifold for edge in bm.edges),part
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.dissolve_limit(bm,angle_limit=.00001,verts=list(bm.verts),edges=list(bm.edges))
    if patch:=part.get('deck_patch'):
        for point,normal in ((((patch[0]-ox)/100,0,0),(1,0,0)),
                             ((0,-(patch[1]-oy)/100,0),(0,1,0))):
            geom=[*bm.verts,*bm.edges,*bm.faces]
            bmesh.ops.bisect_plane(bm,geom=geom,dist=.00001,plane_co=point,plane_no=normal)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    actor=bpy.data.objects.new(part['name'],mesh)
    bpy.context.collection.objects.link(actor)
    bpy.context.view_layer.objects.active=actor
    actor.select_set(True)
    if kind=='deck':
        for surface in part['slots']:
            mesh.materials.append(material(surface))
        for face in mesh.polygons:
            if face.normal.z>.99:
                face.material_index=len(part['slots'])-1
                if patch:
                    x,y=ox+face.center.x*100,oy-face.center.y*100
                    if x<patch[0] or y<patch[1]:face.material_index=part['slots'].index('Tile')
            elif face.normal.z<-.99:
                face.material_index=part['slots'].index('Plaster')
    else:
        for surface in part.get('slots',(part['finish'],)):
            mesh.materials.append(material(surface))
    if kind=='blind':
        for face in mesh.polygons:
            if .35<face.center.z<.71 and .18<face.center.x<.22:
                face.material_index=1
    if kind=='floor':
        mesh.materials.append(material('Concrete'))
        for face in mesh.polygons:
            if not (face.normal.z>.99 and all(abs(mesh.vertices[index].co.z)<.0001 for index in face.vertices)):
                face.material_index=1
    elif 'upper_finish' in part and kind!='deck':
        mesh.materials.append(material(part['upper_finish']))
        for face in mesh.polygons:
            if face.normal.z>.99:
                face.material_index=1
    elif part.get('exterior') in ('west','east','south','north'):
        if not part.get('slots'):
            mesh.materials.append(material('Concrete'))
        exterior_index=mesh.materials.find('Concrete')
        inside_index=mesh.materials.find(part['finish'])
        def is_exterior(point):
            if part['exterior']=='west':return point.x<-.2495
            if part['exterior']=='east':return point.x>(part['pieces'][0][3]-ox)/100-.0005
            if part['exterior']=='south':return point.y>.3495
            return point.y<-(part['pieces'][0][4]-oy)/100+.0005
        for face in mesh.polygons:
            face.material_index=exterior_index if all(is_exterior(mesh.vertices[index].co) for index in face.vertices) else inside_index
    bevel=actor.modifiers.new('Soft construction edges','BEVEL')
    bevel.width=.006 if kind=='acoustic' else .0012 if kind=='floor' else .002
    bevel.segments=2
    bevel.limit_method='ANGLE'
    flush_planes=part.get('flush_joint_planes',())
    if 'flush_joint_x' in part:
        flush_planes=(*flush_planes,(0,part['flush_joint_x']))
    if kind=='deck' or flush_planes:
        bm=bmesh.new()
        bm.from_mesh(mesh)
        weight=bm.edges.layers.float.new('bevel_weight_edge')
        origin=(ox,oy,oz)
        planes=[(axis,(value-origin[axis])*(-1 if axis==1 else 1)/100)
                for axis,value in flush_planes]
        deck_top=max(v.co.z for v in bm.verts) if kind=='deck' else None
        for edge in bm.edges:
            on_joint=any(all(abs(vertex.co[axis]-plane)<.0001 for vertex in edge.verts)
                         for axis,plane in planes)
            at_deck_top=deck_top is not None and any(abs(v.co.z-deck_top)<.0001 for v in edge.verts)
            edge[weight]=0. if on_joint or at_deck_top else 1.
        bm.to_mesh(mesh)
        bm.free()
        bevel.limit_method='WEIGHT'
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    uv=mesh.uv_layers.new(name='Metres')
    for face in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(face.normal[i]))
        u,v=[i for i in range(3) if i!=axis]
        for index in face.loop_indices:
            point=mesh.vertices[mesh.loops[index].vertex_index].co
            uv.data[index].uv=(point[u],point[v])
    bpy.ops.export_scene.fbx(filepath=str(args.output/f'{part["name"]}.fbx'),use_selection=True,
                             axis_forward='-Y',axis_up='Z',object_types={'MESH'},bake_anim=False,
                             mesh_smooth_type='FACE')


part=(skirting(room) if args.part=='finishwall' else ROOF_STAIR_DOOR_SURROUND if args.part=='roof_stair_door' else
      LOWER_GUARD if args.part=='stair_guard' else room['parts'].get(args.part,{}))
if args.room=='A_BED' and args.part=='blind':
    blind=dict(name='SM_Mansion_SuiteAShade',finish='Metal',slots=('Metal','Fabric'),origin=(0,620,580),
        pieces=[(10,515,662,22,725,672),(10,514,660,19,520,670),(10,720,660,19,726,670),
                (19,521,618,19.4,719,664),(17.8,520,616,21,720,619),
                (19.4,516,661,22.5,724,663),(10,515,670,22.5,725,671.5)])
    export(blind,'blind')
elif args.crawlspace:
    tunnel=CRAWLSPACES[args.crawlspace]
    assert room['key']==tunnel.room and part['name']==tunnel.wall_mesh
    export(wall_with_opening(part,tunnel),'wall')
    export(tunnel.lining(args.crawlspace),'fixture')
    plan['mansion_active_crawlspaces']=list(dict.fromkeys([*plan.get('mansion_active_crawlspaces',[]),args.crawlspace]))
    for key in TRIMS.get(args.crawlspace,()):
        neighbor=describe_room(plan,key)
        rail={**skirting(neighbor),'origin':(*neighbor['room'][:2],neighbor['floor'])}
        export(rail,'fixture')
elif args.room=='FOY' and args.part=='westjoint':
    old=args.plan.parents[2]/'SourceArt/MansionFrontHall/west.json'
    export(front_hall_partition_cap(json.loads(old.read_text()),'west'),'wall')
elif args.room=='Y_GUARD' and args.part=='floor':
    export(part,'deck' if part.get('slots') else 'ground')
elif args.room=='Y_GATE' and args.part=='floor':
    for piece in room['parts'].values():export(piece,'fixture')
elif args.room=='Y_NEARBY' and args.part=='floor':
    for piece in room['parts'].values():
        export(piece,'ground')
elif args.room=='Y_POOL' and args.part=='floor':
    export(mansion_outdoor_pool.pool_shell(),'basin')
    export(mansion_outdoor_pool.water_part(),'water')
elif args.room=='Y_POOLHOUSE' and args.part=='floor':
    for key,part in mansion_poolhouse.parts().items():
        export(part,'wall' if key=='shell' else key)
elif args.room=='F_BACK' and args.part=='finishwall':
    _,bearings=gallery_floor_structure(plan)
    export(bearings[0],'wall')
    export(part,'finishwall')
elif args.room=='LAUNDRY' and args.part=='finishwall':
    export(upper_utility_bearing(plan,args.room),'wall')
    export(part,'finishwall')
elif args.room=='SCULL' and args.part=='joinwall':
    _,bearings=gallery_floor_structure(plan)
    export(bearings[0],'wall')
    export(upper_utility_bearing(plan,'LAUNDRY'),'wall')
elif args.room in ('GUEST','A_BED','D_BED') and args.part=='glazing':
    export(room['parts']['west'],'west')
elif args.room in ('G_BATH','LIVING','KITCHEN','D_BATH','MASTER') and args.part=='glazing':
    export(room['parts']['north'],'north')
elif args.room in ('B_BED','B_BATH','C_BED') and args.part=='glazing':
    export(room['parts']['south'],'south')
elif args.room in ('C_BATH','MUD','LOCKERS','UTILITY','M_DRESS','SAFE_HALL') and args.part=='glazing':
    export(room['parts']['east'],'east')
elif args.room=='R_TERR' and args.part=='bearing':
    for part in family_patio_roof_parts():export(part,'roof_bearing')
elif args.room=='R_EAST' and args.part=='bearing':
    for part in east_patio_roof_parts():export(part,'roof_bearing')
    for part in east_canopy_neighbors(plan):export(part,'ceiling')
elif args.room=='R_EAST' and args.part=='pave':
    export(part,'deck')
elif args.room=='PLANT_R' and args.part=='floor':
    export(part,'deck')
elif args.room in ('PLANT_R','R_LIFT') and args.part=='door':
    route=('R_WALK','R_EAST') if args.room=='PLANT_R' else ('R_WALK',)
    for guard in roof_route_guards(plan,route):export(guard,'wall')
elif args.room=='R_DECK' and args.part=='pave':
    for deck in service_roof_decks(plan):export(deck,'ceiling')
    export(part,'deck')
elif args.room=='R_SOUTH' and args.part=='pave':
    for part in south_roof_decks():export(part,'deck')
elif args.room=='R_TERR' and args.part=='pave':
    export(part,'deck')
elif args.room=='R_WALK' and args.part=='pave':
    for deck in roof_walk_decks():export(deck,'deck')
    export({**ROOF_STAIR_DECK,'origin':(2400,1300,380),'upper_finish':'Pavers'},'ceiling')
elif args.room=='R_WALK' and args.part in ('edge','walk'):
    export(roof_landing_guard(args.part=='walk'),'wall')
    if args.part=='edge':export(part,'wall')
elif args.room=='TER_E' and args.part=='pave':
    for deck in service_terrace_decks(plan):export(deck,'deck')
    export(service_terrace_bearing(plan,'PANTRY'),'wall')
elif args.room=='TER_E' and args.part=='edge':
    export(part,'wall')
    export(service_terrace_bearing(plan,'LOCKERS'),'wall')
elif args.room=='F_BACK' and args.part=='floor':
    decks,bearings=gallery_floor_structure(plan)
    for deck in decks:export(deck,'deck')
    for bearing in bearings:export(bearing,'wall')
elif args.room in ('LAUNDRY','CLEAN') and args.part=='floor':
    export(upper_utility_bearing(plan,args.room),'wall')
elif args.room=='SAFE_HALL' and args.part=='floor':
    deck,bearing=controlled_vestibule_floor(plan)
    export(deck,'deck')
    export(bearing,'north')
elif args.room=='A_BED' and args.part=='floor':
    for deck in suite_a_decks():export(deck,'deck')
    for bearing in suite_a_deck_bearings():export(bearing,'wall')
elif args.room=='B_BED' and args.part=='floor':
    export(suite_b_deck(),'deck')
elif args.room=='D_BED' and args.part=='floor':
    decks,footings=suite_d_lower_structure(plan)
    for deck in decks:export(deck,'deck')
    for footing in footings:export(footing,'wall')
elif args.room=='MASTER' and args.part=='floor':
    deck,bearing=master_lower_structure(plan)
    export(deck,'deck')
    export(bearing,'wall')
elif args.room=='M_DRESS' and args.part=='floor':
    deck,bearing=master_dressing_lower_structure(plan)
    export(deck,'deck')
    export(bearing,'wall')
elif args.room=='C_BED' and args.part=='floor':
    export(garage_deck(plan),'deck')
elif args.room=='C_BED' and args.part=='west':
    bath=describe_room(plan,'B_BATH')
    export({**bath['parts']['north'],'origin':(*bath['room'][:2],bath['floor'])},'wall')
elif args.room=='GARAGE' and args.part=='north':
    service=describe_room(plan,'SERVICE')
    export({**service['parts']['ceiling'],'origin':(*service['room'][:2],0)},'ceiling')
elif args.room=='TER_F' and args.part=='walk':
    source=args.plan.parents[2]/'SourceArt/MansionUpstairs/structure.json'
    original,=[item for item in json.loads(source.read_text()) if item['name']=='SM_Mansion_UpperWalls']
    rooms=[describe_room(plan,key) for key in ('A_BED','B_BED','D_BED','MASTER','F_SPINE')]
    export(family_terrace_portal(original,rooms),'wall')
elif (args.room,args.part) in (('A_BED','north'),('B_BED','north'),('D_BED','south'),('MASTER','south'),('F_SPINE','west')):
    source_art=args.plan.parents[2]/'SourceArt'
    source=source_art/'MansionUpstairs/structure.json'
    original,=[item for item in json.loads(source.read_text()) if item['name']==part['name']]
    keys=('A_BED','B_BED','D_BED','MASTER','F_SPINE')
    rooms=[describe_room(plan,key) for key in keys[:keys.index(args.room)+1]]
    export(gallery_wall_with_doors(original,rooms),'wall')
    if args.room=='A_BED':
        export(ground_gallery_cap(json.loads((source_art/'MansionGuestGallery/west.json').read_text())),'wall')
else:
    export(part,args.part)
if (args.room,args.part)==('G_SVC','ceiling'):
    export(UPPER_GUARD,'wall')
if (args.room,args.part)==('F1_SVC','north'):
    ground=describe_room(plan,'G_SVC')
    export({**ground['parts']['north'],'origin':(*ground['room'][:2],ground['floor'])},'north')
if (args.room,args.part)==('F1_SVC','south'):
    hall=describe_room(plan,'F_SPINE')
    export({**hall['parts']['ceiling'],'origin':(*hall['room'][:2],hall['floor'])},'ceiling')
if (args.room,args.part)==('F1_SVC','ceiling'):
    export(ROOF_STAIR_GUARD,'wall')
if (args.room,args.part)==('F1_SVC','roof_stair_door'):
    export(ROOF_EXIT_GUARD,'wall')
    export(UPPER_STAIRS_REVISED_GUARD,'wall')
if (args.room,args.part)==('R_SVC','south'):
    export(ROOF_STAIR_HOUSE_GUARD,'wall')
if (args.room,args.part)==('G_LIFT','floor'):
    export(ground_shaft_guard(),'wall')
if (args.room,args.part)==('G_LIFT','ceiling'):
    export(ground_shaft_guard(380),'wall')
if (args.room,args.part)==('F1_LIFT','ceiling'):
    export(ground_shaft_guard(740,plan.get('mansion_lift_top_open',False)),'wall')
if (args.room,args.part) in (('A_BED','west'),('A_BATH','south')):
    old=args.plan.parents[2]/f'SourceArt/MansionStudy/study{args.part}.json'
    export(study_facade_cap(json.loads(old.read_text()),args.part),'wall')
if args.room=='B_BED' and args.part=='south':
    export(library_south_cap(plan),'wall')
if args.room=='LIB' and args.part=='glazing':
    export(library_south_cap(plan),'wall')
if (args.room,args.part) in (('A_DRESS','east'),('B_BED','floor')):
    side='west' if args.room=='A_DRESS' else 'east'
    old=args.plan.parents[2]/f'SourceArt/MansionFrontHall/{side}.json'
    export(front_hall_partition_cap(json.loads(old.read_text()),side),'wall')
if args.room=='F_SPINE' and args.part=='floor':
    for bearing in staff_hall_bearings(plan):export(bearing,'wall')
if args.room=='DINING' and args.part in ('floor','north','east'):
    export(dining_piers(args.part),'piers')
if args.room=='CIN' and args.part=='finishwall':
    export(cinema_wall_panels(room),'acoustic')
if args.room=='CIN' and args.part=='screen':
    for piece in cinema_screen(room):export(piece,'screen')
if args.room=='SPA' and args.part=='basin':
    export(pool_shell(room['floor']),'basin')
if args.room=='SPA' and args.part=='water':
    export(pool_water(room['floor']),'water')
