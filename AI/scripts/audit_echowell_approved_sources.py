"""Audit the saved Operations map and the actual first-person runtime view."""
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import unreal

ROOT = Path(unreal.Paths.project_dir())
AI = ROOT / 'AI'
PLANS = json.loads((ROOT/'docs/floorplans/echowell_plan.json').read_text(encoding='utf-8'))['plans']
BUILD = json.loads((AI/'echowell_build.json').read_text(encoding='utf-8'))
EDITOR = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LEVELS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LIB = unreal.EditorAssetLibrary
EDIT = unreal.MaterialEditingLibrary
V = unreal.Vector
PROVIDERS = {'PolyHaven':'https://polyhaven.com/', 'AmbientCG':'https://ambientcg.com/',
             'Megascans':'https://www.fab.com/', 'CitySample':'https://www.fab.com/',
             'Sketchfab':'https://sketchfab.com/'}
STYLE_TERMS = re.compile(r'\b(medieval|antique|old|rustic|fantasy|sci[-_ ]?fi|ruined|broken|victorian|gothic|ornate|vintage)\b',re.I)
DEFAULT_TERMS = re.compile('worldgrid|defaultmaterial|defaulttext|defaultdiffuse|m_bo_|mi_bo_',re.I)
MATERIALS = {}
META = {}
LIVE_AUDIT = False
SCHEDULE = AI/'echowell_source_selection.json'
SELECTION = json.loads(SCHEDULE.read_text(encoding='utf-8')) if SCHEDULE.is_file() else {}
PLACEMENTS = defaultdict(list)
for entry in BUILD['placements']:
    PLACEMENTS[entry['label']].append(entry)


def name(asset):
    return asset.get_path_name() if asset else ''


def metadata(asset):
    key = name(asset)
    if key not in META:
        if LIVE_AUDIT:
            return ('','','','')
        META[key] = tuple(LIB.get_metadata_tag(asset, tag) for tag in ('AI_Source','AI_License','AI_Tags','AI_Desc')) if asset else ('','','','')
    return META[key]


def provider(asset):
    path = name(asset)
    source, license_id, _, _ = metadata(asset)
    for folder, url in PROVIDERS.items():
        if path.startswith(f'/Game/Assets/{folder}/') or (path.startswith('/Game/Environment/PolyHaven/') and folder=='PolyHaven'):
            if folder == 'Sketchfab' and not (source.startswith(url) and license_id.upper().replace(' ','-') in ('CC0','CC0-1.0','CC-BY','CC-BY-4.0','CC-BY-3.0')):
                return ''
            if folder in ('Megascans','CitySample') and not source.startswith(url):
                return ''
            return folder
    if source.startswith('https://polyhaven.com/a/') and '/Architecture/' not in path:
        return 'PolyHaven'
    if source.startswith('https://ambientcg.com/') and '/Architecture/' not in path:
        return 'AmbientCG'
    return ''


def surface(material):
    path = name(material)
    if path in MATERIALS:
        return MATERIALS[path]
    mat_flags, textures, base = [], {}, material
    if isinstance(material, unreal.MaterialInstanceConstant):
        for param in EDIT.get_texture_parameter_names(material):
            texture=EDIT.get_material_instance_texture_parameter_value(material,param)
            if texture:
                textures[name(texture)]=(texture,str(param))
    while isinstance(base, unreal.MaterialInstance):
        base = base.get_editor_property('parent')
    if isinstance(base,unreal.Material) and not textures:
        for texture in EDIT.get_used_textures(base):
            if texture:
                textures[name(texture)]=(texture,'material graph')
    neutral = {'OcclusionTexture':'T_White_Linear','IridescenceThicknessTexture':'T_White_srgb',
               'AnisotropyTexture':'T_Anisotropy_Direction_Linear'}
    refs=[dict(path=p,folder=p.rsplit('/',1)[0],provider=provider(t),parameter=k,
               neutral_import_default=p.startswith('/InterchangeAssets/gltf/Textures/') and neutral.get(k)==t.get_name())
          for p,(t,k) in textures.items()]
    unresolved=[ref for ref in refs if not ref['provider'] and not ref['neutral_import_default']]
    if not material or DEFAULT_TERMS.search(path):
        mat_flags.append('Default or blockout-grid material')
    elif not any(ref['provider'] for ref in refs):
        mat_flags.append('Flat, procedural, or unauditable material without a resolved provider texture')
    if unresolved:
        mat_flags.append('Generated or unverified texture in material')
    if path and not provider(material) and (not refs or unresolved):
        mat_flags.append('Material source is unverified')
    row=dict(path=path,folder=path.rsplit('/',1)[0],provider=provider(material),parent=name(base),textures=refs,flags=mat_flags)
    MATERIALS[path]=row
    return row


def room_for(actor, position):
    folder=str(actor.get_folder_path())
    bits=folder.split('/')
    floor=next((p for p in bits if p in PLANS),None)
    floor=floor or ('Site' if not (0<=position.x<=4800 and 0<=position.y<=3200) else
                    min(('B1','Ground','L2','L3','Roof'),key=lambda f:abs(PLANS[f]['z']+135-position.z)))
    rooms=PLANS[floor]['rooms']
    for room in rooms:
        if room['title'] in bits[2:]:
            return floor,room['key'],room['title']
    def distance(room):
        x0,y0,x1,y1=room['rect']
        outside=math.hypot(max(x0-position.x,position.x-x1,0),max(y0-position.y,position.y-y1,0))
        return (outside, (x1-x0)*(y1-y0))
    room=min(rooms,key=distance)
    return floor,room['key'],room['title']


def split_vector(vector):
    return [round(vector.x,2),round(vector.y,2),round(vector.z,2)]


def get_hit(actor_trace):
    return next((value for value in actor_trace.to_tuple() if isinstance(value,unreal.Actor)),None) if actor_trace else None


def check_placement(world, actor, comp, row):
    label=row['actor']
    floor=row['floor']
    z=PLANS[floor]['z']
    flags=row['placement_flags']
    x,y,height=row['position_cm']
    scales=split_vector(comp.get_world_transform().scale3d)
    row['scale']=scales
    if any(not .95<=s<=1.05 for s in scales):
        flags.append('Component scale differs from native dimensions by more than 5%')
    if row['physical_class']=='TextRenderComponent' and label in ('Door ID','Exit sign'):
        text=str(comp.get_editor_property('text'))
        if 'EXIT' in text.upper():
            if not 210<=height-z<=230: flags.append('Exit sign is outside 210–230 cm above floor')
        elif not 140<=height-z<=160:
            flags.append('Room sign is outside 140–160 cm above floor')
        face=actor.get_actor_forward_vector()
        mount=V(x,y,height)
        hit=unreal.SystemLibrary.line_trace_single_by_profile(world,mount+face*.5,mount-face*1.05,
            'Pawn',True,[actor],unreal.DrawDebugTrace.NONE,True)
        if not hit:
            flags.append('Sign has no wall backing within 1 cm')
    recorded=PLACEMENTS.get(label,[])
    if not recorded:
        return
    entry=min(recorded,key=lambda item:(V(*item['position_cm'])-V(x,y,height)).length())
    support=V(*entry['position_cm'])
    if (support-V(x,y,height)).length()>225:
        return
    row['placed_asset']=entry['key']
    yaw=actor.get_actor_rotation().yaw
    variation=12.0 if 'chair' in entry['key'] else 0.3
    if abs(yaw-round(yaw/90)*90)>variation:
        flags.append('Furniture or fixture rotation falls outside the group allowance')
    if entry['key']=='modern_arm_chair_01':
        front=actor.get_actor_right_vector()
        dx,dy=2750-support.x,875-support.y
        if (front.x*dx+front.y*dy)/math.hypot(dx,dy)<.7:
            flags.append('Visitor seat faces away from its lounge table')
    excluded=SELECTION.get('style_exclusions',{}).get(entry['key'])
    if excluded:
        row['style_flags'].append(excluded)
    special=SELECTION.get('categories',{}).get(entry['key'])
    if special:
        if '*' not in special['rooms'] and row['room_key'] not in special['rooms']:
            flags.append(f"{special['name']} is placed outside its designated room")
        if row['mesh'].rsplit('.',1)[-1] not in special['mesh_names']:
            row['style_flags'].append(f"Installed model falls outside the {special['name']} set")
    if 'wall_normal' in entry:
        normal=V(*entry['wall_normal'])
        expected=entry.get('wall_height_cm',116)
        if abs(support.z-z-expected)>1.0:
            flags.append(f'Wall fixture is outside its {expected:g} cm mounting height')
        tangent=V(0,1,0) if normal.x else V(1,0,0)
        width,height=entry.get('wall_extent_cm',(4,6))
        for dx,dz in ((0,0),(width,height),(-width,-height),(width,-height),(-width,height)):
            p=support+tangent*dx+V(0,0,dz)
            hit=unreal.SystemLibrary.line_trace_single_by_profile(world,p+normal,p-normal,
                'Pawn',True,[actor],unreal.DrawDebugTrace.NONE,True)
            if not hit:
                flags.append('Fixture backing is more than 1 cm from the wall')
                break
        return
    direction=1 if entry['key']=='fluorescent' else -1
    probes=[unreal.SystemLibrary.line_trace_single_by_profile(world,support+V(dx,dy,-2*direction),support+V(dx,dy,2*direction),
             'Pawn',False,[actor],unreal.DrawDebugTrace.NONE,True) for dx,dy in ((0,0),(5,0),(-5,0),(0,5),(0,-5))]
    if not any(probes):
        flags.append('Fixture origin has no expected floor or ceiling support within 2 cm')
    else:
        locations=[hit.to_tuple()[5] for hit in probes if hit]
        if all(isinstance(point,unreal.Vector) and abs(point.z-support.z)>1.01 for point in locations):
            flags.append('Expected supporting surface is more than 1 cm away')


def scan(world, pool, phase):
    rows=[]
    for actor in pool:
        if actor.get_editor_property('hidden'):
            continue
        label=actor.get_actor_label()
        components = (list(actor.get_components_by_class(unreal.PrimitiveComponent)) +
                      list(actor.get_components_by_class(unreal.DecalComponent)))
        for comp in dict.fromkeys(components):
            if not comp.get_editor_property('visible') or comp.get_editor_property('hidden_in_game'):
                continue
            # Review renderables, including signs and lighting backgrounds. Exclude collision and editor drawing.
            mesh, tris = None, None
            kind=comp.get_class().get_name()
            if isinstance(comp,unreal.StaticMeshComponent):
                mesh=comp.get_editor_property('static_mesh')
                if not mesh: continue
                tris=mesh.get_num_triangles(0)
            elif isinstance(comp,unreal.SkinnedMeshComponent):
                mesh=comp.get_skinned_asset()
                if not mesh: continue
                if phase == 'game' and comp.get_editor_property('owner_no_see'):
                    if actor == unreal.GameplayStatics.get_player_character(world,0):
                        continue
            elif not (isinstance(comp,(unreal.TextRenderComponent,unreal.DecalComponent)) or
                      kind in ('LandscapeComponent','SkyAtmosphereComponent','VolumetricCloudComponent','SplineMeshComponent',
                               'NiagaraComponent','ParticleSystemComponent','GeometryCollectionComponent','ProceduralMeshComponent')):
                continue
            position=comp.get_world_location()
            floor,key,room=room_for(actor,position)
            path=name(mesh)
            source_flags,style_flags=[],[]
            if isinstance(comp,unreal.DecalComponent):
                slots=[surface(comp.get_decal_material())]
            elif isinstance(comp,unreal.TextRenderComponent):
                slots=[surface(comp.get_editor_property('text_material'))]
            else:
                slots=[surface(comp.get_material(i)) for i in range(max(1,comp.get_num_materials()))] if isinstance(comp,unreal.MeshComponent) else []
            if mesh:
                if not provider(mesh):
                    source_flags.append('Locally authored mesh' if '/Architecture/' in path else 'Mesh provider unverified')
                if '/BasicShapes/' in path or re.search(r'(^|[/.])SM_BO_',path,re.I):
                    source_flags.append('BasicShapes or blockout mesh')
                if tris is not None and (tris <= 12 or 'SM_Echowell_Assembly_' in path):
                    source_flags.append('Box-like geometry')
                words=' '.join((path,label,*metadata(mesh)[2:])).replace('_',' ')
                if STYLE_TERMS.search(words):
                    style_flags.append('Style term '+STYLE_TERMS.search(words)[0].lower())
            elif kind=='TextRenderComponent':
                source_flags.append('Project-generated sign text and font')
            elif not slots:
                source_flags.append('Procedural or unsourced visible component')
            row=dict(floor=floor,room=room,room_key=key,actor=label,actor_class=actor.get_class().get_name(),
                component=comp.get_name(),physical_class=kind,position_cm=split_vector(position),
                mesh=path,mesh_folder=path.rsplit('/',1)[0],mesh_provider=provider(mesh),triangles_lod0=tris,
                source_flags=source_flags,style_flags=style_flags,placement_flags=[],slots=slots)
            check_placement(world,actor,comp,row)
            rows.append(row)
        if isinstance(actor,unreal.SkyAtmosphere):
            rows.append(dict(floor='Site',room='Sky and district',room_key='site-sky',actor=label,component='SkyAtmosphere',
                physical_class='SkyAtmosphere',position_cm=split_vector(actor.get_actor_location()),mesh='',mesh_folder='',mesh_provider='',
                source_flags=['Visible sky is an engine atmosphere and has no approved HDRI'],style_flags=[],placement_flags=[],slots=[]))
    return rows


def door_checks(world):
    result=[]
    for floor,plan in PLANS.items():
        if floor in ('Site','Roof'): continue
        z=plan['z']
        for door in plan['doors']:
            x,y=door['x'],door['y']
            across=V(0,61,0) if door['axis']=='H' else V(61,0,0)
            def sweep(offset):
                middle=V(x,y,z+offset)
                return unreal.SystemLibrary.capsule_trace_single_by_profile(world,middle-across,middle+across,42,89,
                     'Pawn',False,[],unreal.DrawDebugTrace.NONE,True)
            hit=sweep(95)
            found=get_hit(hit)
            clearance_note=''
            if found and ('raised access floor' in found.get_actor_label().lower() or ' ramp' in found.get_actor_label().lower()):
                raised=sweep(113)
                if not raised:
                    clearance_note=f'Clear 18 cm up across {found.get_actor_label()}. Confirm by walking across the threshold.'
                    hit,found=None,None
            result.append(dict(floor=floor,rooms=[door['a'],door['b']],kind=door['kind'],position_cm=[x,y,z],
                               block=found.get_actor_label() if found else (str(hit) if hit else None),
                               clearance_note=clearance_note))
    return result


def render(output, name_prefix):
    grouped=defaultdict(list)
    for row in output['items']:
        grouped[(row['floor'],row['room'])].append(row)
    lines=['# Echowell Operations approved-source audit','',
           f"Map: `{output['map']}`. Audited {len(output['items'])} visible runtime renderable components and {output['totals']['slots']} effective material slots.",
           '', '| Area | Flags |','| --- | ---: |']
    for key in ('source_flags','style_flags','placement_flags','blocked_doorways'):
        lines.append(f"| {key.replace('_',' ')} | {output['totals'][key]} |")
    lines.extend(['','The live measurement uses the spawned first-person player. An approved texture can resolve a material-slot flag while the geometry keeps its own provenance flag.',
                  '',f'[Machine-readable details]({name_prefix}.json)'])
    for floor,plan in PLANS.items():
        for room in plan['rooms']:
            grouped.setdefault((floor,room['title']),[])
    for (floor,room),items in sorted(grouped.items(),key=lambda group:(list(PLANS).index(group[0][0]),group[0][1])):
        lines+=['',f'## {floor} · {room}','']
        if not items:
            lines.append('No renderable component origin in this space. Shared walls and slabs are listed in the adjoining space.')
        for entry in sorted(items,key=lambda item:(item['actor'],item['component'])):
            flags=entry['source_flags']+entry['style_flags']+entry['placement_flags']
            location=', '.join(str(x) for x in entry['position_cm'])
            src=entry['mesh_provider'] or 'unverified'
            lines.append(f"- **{entry['actor']}** · {entry['component']} @ ({location}) · `{entry['mesh'] or entry['physical_class']}` · {src}")
            if flags: lines.append('  - Flags — '+' / '.join(flags))
            for i,slot in enumerate(entry['slots']):
                findings=' · '+ ' / '.join(slot['flags']) if slot['flags'] else ''
                lines.append(f"  - Slot {i} · `{slot['path'] or 'Engine default'}` · {slot['provider'] or slot['folder'] or 'unassigned'}{findings}")
    lines+=['','## Standing-capsule doorway checks','']
    for door in output['doors']:
        lines.append(f"- {door['floor']} · {' → '.join(door['rooms'])} · {door['kind']} @ {door['position_cm']} · {door['block'] or door['clearance_note'] or 'clear'}")
    (AI/(name_prefix+'.md')).write_text('\n'.join(lines)+'\n',encoding='utf-8')


def run():
    global LIVE_AUDIT
    world=EDITOR.get_editor_world()
    assert world.get_name()=='L_EchoProtocol_Operations'
    mode='before' if '-EchoAuditBaseline' in unreal.SystemLibrary.get_command_line() else 'final'
    prior = AI / 'source_audit.json'
    scan(world, ACTORS.get_all_level_actors(), 'editor')
    if prior.is_file():
        paths = set()
        for item in json.loads(prior.read_text(encoding='utf-8'))['items']:
            paths.add(item['mesh'])
            for slot in item['slots']:
                paths.add(slot['path'])
                paths.update(texture['path'] for texture in slot['textures'])
        for path in sorted(paths - META.keys()):
            if path.startswith('/Game/') and LIB.does_asset_exist(path):
                metadata(LIB.load_asset(path))
    MATERIALS.clear()
    LIVE_AUDIT = True
    LEVELS.editor_request_begin_play()
    elapsed=0.0

    def tick(dt):
        nonlocal elapsed
        live=EDITOR.get_game_world()
        if not live: return
        elapsed+=dt
        if elapsed<4.5: return
        unreal.unregister_slate_post_tick_callback(handle)
        try:
            player=unreal.GameplayStatics.get_player_character(live,0)
            assert player and player.get_class().get_name()=='EchoTraversalCharacter'
            game=scan(live,unreal.GameplayStatics.get_all_actors_of_class(live,unreal.Actor),'game')
            items=game
            doors=door_checks(live)
            totals={key:sum(len(item[key]) for item in items) for key in ('source_flags','style_flags','placement_flags')}
            totals.update(slots=sum(len(item['slots']) for item in items),blocked_doorways=sum(bool(d['block']) for d in doors))
            totals['source_flags']+=sum(len(s['flags']) for item in items for s in item['slots'])
            output=dict(map=world.get_name(),items=items,doors=doors,totals=totals,live_player=player.get_class().get_name())
            prefix='source_audit_before' if mode=='before' else 'source_audit'
            (AI/(prefix+'.json')).write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
            render(output,prefix)
            unreal.log(f'[ApprovedSources] {mode}: {len(items)} visible components, {totals}')
        finally:
            LEVELS.editor_request_end_play()
            unreal.SystemLibrary.quit_editor()

    handle=unreal.register_slate_post_tick_callback(tick)


run()
