import math
import json
from pathlib import Path
import unreal

root = Path(unreal.Paths.project_dir()).resolve()
layout = json.loads((root/'Layouts'/'block_shopstreet.json').read_text(encoding='utf-8'))
level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert level.load_level(layout['map'])
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
placed = {a.get_actor_label():a for a in actors.get_all_level_actors()}
solids = []
for obj in layout['objects']:
    a = placed[obj['label']]
    center, extent = a.get_actor_bounds(True)
    center = [center.x, center.y, center.z]
    extent = [extent.x, extent.y, extent.z]
    assert max(abs(a-b) for a,b in zip(center,obj['location'])) < 0.2, obj['label']
    assert max(abs(2*a-b) for a,b in zip(extent,obj['size_cm'])) < 0.2, obj['label']
    solids.append((obj['label'],[x-e for x,e in zip(center,extent)],[x+e for x,e in zip(center,extent)]))
for i,(label,lo,hi) in enumerate(solids):
    for other,l,h in solids[i+1:]:
        assert not all(min(b,d)-max(a,c) > 0.2 for a,b,c,d in zip(lo,hi,l,h)), (label,other)
unreal.log('[ShopStreetQA] All module bounds match JSON; no intersecting solid interiors')

def clear(start,end,half_height=90,radius=34):
    hit = unreal.SystemLibrary.capsule_trace_single_by_profile(world,unreal.Vector(*start),
        unreal.Vector(*end), radius,half_height,'Pawn',False,[],unreal.DrawDebugTrace.NONE,False)
    if hit:
        raise AssertionError(f'Blocked capsule {start} -> {end}: {hit}')

for side in (1,-1):
    facade=3400 if side==1 else 2600
    for left in (250,3100,5800):
        clear((left+510,facade-side*70,92),(left+510,facade+side*240,92))
        clear((left+510,facade+side*240,92),(left+960,facade+side*240,92))
        # Check each step with the template capsule and preserve clearance over the next risers.
        for i in range(20):
            y=facade+side*(398+36*i)
            z=(i+1)*15+104
            clear((left+960,y,z),(left+960,y+side,z))
        clear((left+960,facade+side*1082,405),(left+960,facade+side*1300,405))
        unreal.log(f'[ShopStreetQA] Door, stair clearance and landing pass: {side} / {left}')
for x in (2650,5350):
    clear((x,100,92),(x,5900,92))
unreal.log('[ShopStreetQA] Both cross alleys pass a standing capsule')

covers = [o for o in layout['objects'] if o['label'].startswith('Street cover')]
assert all(500<=b['location'][0]-a['location'][0]<=800 for a,b in zip(covers,covers[1:]))
for x,y in [(100,2601),(100,2999),(100,3399),(1400,2650),(3400,3350)]:
    for target_y in range(2610,3391,40):
        hit=unreal.SystemLibrary.line_trace_single_for_objects(world,unreal.Vector(x,y,170),
            unreal.Vector(x+4000,target_y,170),[unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1],
            False,[],unreal.DrawDebugTrace.NONE,False)
        assert hit,(x,y,target_y)
unreal.log('[ShopStreetQA] Cover spacing 680 cm; sampled 100 street sightlines blocked within 40 m')

