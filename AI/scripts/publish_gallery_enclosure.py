"""Record measured, tested ceiling contact and the actual provider frame clearances."""
import json
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw

root=Path('D:/Projects/Faultline')
folder=root/'AI/references/mansion-guest-gallery'
rows=[]
for stage in ('ceiling','joins','frames'):
    runs=[json.loads((root/f'AI/test_runs/mansion_gallery_{stage}_{i:02d}.json').read_text()) for i in range(1,6)]
    assert all(r['passed'] and not r['gaps'] for r in runs),stage
    assert all(r['ceiling_joint_locations']==212 for r in runs),stage
    if stage=='frames':
        assert all(len(r['frame_clearances_cm'])==8 and min(r['frame_clearances_cm'].values())>86 for r in runs)
    rows.append((stage,runs[-1]))

def sheet(path,entries):
    image=Image.new('RGB',(1280,435*((len(entries)+1)//2)),'#181818')
    draw=ImageDraw.Draw(image)
    for i,(file,label) in enumerate(entries):
        x,y=i%2*640,i//2*435
        with Image.open(file) as source:
            image.paste(ImageOps.pad(source.convert('RGB'),(640,400)),(x,y))
        draw.text((x+12,y+411),label,fill='white')
    image.save(path,quality=92)

entries=[]
for view in ('connection','west','east','return'):
    entries += [(folder/f'walkthrough_{view}.png',f'Before ceiling and frames - {view}'),
                (folder/f'frames_{view}.png',f'After ceiling and frames - {view}')]
sheet(folder/'enclosure_before_after.jpg',entries)
sheet(folder/'compare_02.jpg',[(folder/'stradella.jpg','Reference - fitted ceiling and door casing'),
                             (folder/'frames_west.png','Ours - ceiling and frame checkpoint'),
                             (folder/'hollywood.jpg','Reference - quiet plaster and dark trim'),
                             (folder/'frames_small_frame.png','Ours - native-size Poly Haven frame')])
sheet(folder/'ceiling_joints.jpg',[(folder/'joins_ceiling_corner.png','Ceiling and wall corner'),
                                 (folder/'joins_bridge_join.png','Ceiling bearing beside the entry bridge'),
                                 (folder/'frames_small_frame.png','Small frame, native 90 cm clear opening'),
                                 (folder/'frames_service_frame.png','Service passage frame')])

report=['# Guest gallery ceiling and door frames','',
        'The 25 cm ceiling slab is fitted with a soffit at Z355 and an upper surface at Z380. It overlaps the four supporting walls and joins the existing entry bridge. Eight CC0 Poly Haven door frames are installed at actor scale 1.0.','',
        '[Matched before and after](enclosure_before_after.jpg) · [Joint and frame views](ceiling_joints.jpg) · [Reference comparison](compare_02.jpg)','',
        '| Step | Fresh runs passed | Probes per final run | Waypoints | Unexpected gaps |',
        '| --- | ---: | ---: | ---: | ---: |']
for stage,data in rows:
    report.append(f'| {stage} | 5/5 | {data["probes"]} | {len(data["reached"])} | 0 |')
report += ['','Every run checks 212 ceiling-edge locations, the slab grid, all wall bases and corners, and the connection to the hall. Frame runs also check all eight inside clearances and jamb/head contact and walk through every frame in both directions. Wall tests ignore the ceiling and frames so added collision cannot hide a wall gap. Ceiling tests ignore the walls when proving the slab extends into its bearings.','',
           '| Opening | Minimum measured clear width (cm) |','| --- | ---: |']
for name,width in rows[-1][1]['frame_clearances_cm'].items():
    report.append(f'| {name} | {width} |')
report += ['','## Differences still visible','',
    '| Rank | Real references | Current game | Next work |','| ---: | --- | --- | --- |',
    '| 1 | Restrained plaster without a heavy mottled pattern. | The inherited plaster is too heavily mottled on the walls and soffit. | Finish the ceiling and wall material instances with the same approved scans. |',
    '| 2 | Balanced indoor daylight and discreet fixtures. | The geometry is enclosed, but existing exterior fog and light make the empty gallery hazy and bright at openings. | Fit the planned interior lights and tune the room lighting in their checklist steps. |',
    '| 3 | Frames lead into finished rooms with doors as needed. | The frames are fitted. Adjoining rooms and door leaves are pending. | Continue those rooms and their door interaction steps. |',
    '| 4 | A few purposeful furniture groups and details. | This pass contains the requested structure and frames. | Continue furnishing and finishing steps after enclosure and light. |','',
    'No account or missing-asset blocker. The complete mansion and final visual finish remain unfinished. The first ceiling save was rejected by the old game preview file lock. That preview was closed and the save retried successfully. Frame attempt 1 found the provider frame\'s 2 cm sill at X930 Y995. Removed that separate sill from the gallery copies. Attempt 2 found a test-script error using editor-only metadata during play; source and license are now verified before play, with runtime package matching. Attempt 3 found 30 directional collision misses at the service frame; enabled two-sided collision on the gallery copies and added seam checks in both directions. Restarted all five runs after each correction. Failure evidence is preserved in AI/test_runs/mansion_gallery_frames_attempts.md and the three attempt_NN_fail.json receipts. Only fresh clean runs were counted.']
(folder/'enclosure_checkpoint.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
old=folder/'checkpoint.md'
if not (folder/'before_enclosure_checkpoint.md').exists():
    (folder/'before_enclosure_checkpoint.md').write_text(old.read_text(encoding='utf-8'),encoding='utf-8')
old.write_text('\n'.join(report)+'\n\n[Earlier floor-and-wall checkpoint](before_enclosure_checkpoint.md)\n',encoding='utf-8')

notes='''

## Ceiling and frame study

Before this pass, revisited five real residential arrival/circulation photographs in sources.json. Benedict Canyon shows a continuous sheltered soffit; Trigg shows a plaster ceiling meeting the upper wall; OSKLO shows dark framed glazing and quiet wall junctions; Stradella shows casing covering the door-wall joint and a continuous ceiling; L019 shows the upper floor edge and fitted joinery. The photos stay outside Content.

Fresh primary project/detail checks were Rauch Architecture modern trim details, House L019, Norm Waterfront House, Norm Vigi House and Urban Front contemporary-house case studies. Common construction details are supported slabs, continuous plaster at wall heads, a casing that covers the installation joint, and a level opening without a projecting trip edge.

- https://raucharchitecture.com/2024/05/08/modern-door-trim-details-for-nyc-renovations/
- https://www.stephanmarialang.com/works/l019/
- https://normcph.com/project/waterfront-house/
- https://normcph.com/project/vigi-house/
- https://www.urbanfront.com/case-studies/doors-contemporary-houses

The ceiling follows the upstairs family-gallery footprint in the approved plan. A 25 cm slab leaves a 355 cm soffit beneath the 380 cm storey level. Its wall contact is physical volume overlap. The clear planned hall entry void remains intact.

The installed Poly Haven small frame is 112 x 23 x 226 cm with a measured 90 cm clear opening. It fits the existing 100 x 220 cm rough openings at scale 1.0. Its separate 2 cm exterior sill was found by the first frame test and removed from the gallery copies for a flush indoor passage. Jamb feet and the original shared source asset are retained. The complete wide frame is 208 x 44 x 281 cm and has a different transom and rough opening, so fitting it would change the gallery door heights and width plan substantially. Instead, retain the small frame's native jambs and corners. For wider openings, combine its actual header sections with cuts at the required lengths, merge shared vertices, and retain the source UVs. This changes header length by assembly, with no scaling of the source profile, textures or actor.

Searched current free-source listings and the installed manifest. The Poly Haven facade source already provides the usable frame sections. ambientCG surface scans cannot supply a structural slab or fitted jamb. The screened Fab door bundle was not established as NT$0, so it was not acquired. City Sample facade modules do not supply the fitted interior gallery slab or the required set of jamb widths. Sketchfab searches did not produce a better verified compatible CC0/CC-BY frame. No unapproved download, purchase or new plugin was used. The 24 m fitted structural slab is original work under the approved Option C exception. All its finishes reuse credited Poly Haven scans.
'''
path=folder/'notes.md'
body=path.read_text(encoding='utf-8')
if '## Ceiling and frame study' not in body:
    path.write_text(body+notes,encoding='utf-8')

log='''

## Guest gallery ceiling and frames checkpoint

| Actor or asset | Problem | Change and reason |
| --- | --- | --- |
| SM_Mansion_GuestGalleryCeiling | Gallery had no upper slab or ceiling. | Added a native-scale 25 cm solid slab bearing into the four walls, with a plaster soffit and concrete upper surface. It supports the planned upstairs gallery and closes the accidental overhead opening. |
| Ceiling / wall joints | Needed proof of continuous head contact. | Five dedicated fresh runs check 212 edge locations every 25 cm, plus overhead grid and bridge-top samples. Walls and slab are separately ignored as appropriate to prevent collision from concealing gaps. |
| Gallery frame actors WC_G, COAT, GUEST | Bare 100 cm rough openings. | Used copies of the installed CC0 Poly Haven small frame at native size, removing its separate 2 cm exterior sill for a flush indoor floor. The 90 cm clear opening fits the 84 cm capsule. Jamb feet touch the existing floor. |
| Gallery frame actors LIB, SERVICE, LIVING, DINING, FOY | Wider bare openings had no fitting complete provider frame. | Combined original provider jambs and cut header sections at native profile and UV scale. Preserved the existing openings, with measured minimum widths in enclosure_checkpoint.md. Every actor remains scale 1.0. |
| Saved level file | Old standalone preview held the map open. | Closed only the matching previous game preview and retried the save. No failed save or old receipt counted as a passing run. |
| Gallery frames, especially FOY at X930 Y995 | The first frame run detected a 2 cm raised sill from the exterior source. | Removed only the sill island in gallery-specific copies, preserving native jamb feet, source UVs and shared original asset. Restarted five fresh runs from zero, retaining failure evidence. |
| Service frame collision | Thin provider faces missed 30 seam traces from one direction. | Enabled two-sided triangle collision on the six gallery-specific frame assets and added reverse-direction probes. The same visible mesh supplies collision; no extra blocking boxes. |
| Frame test source/license check | Editor metadata APIs cannot be called during PIE. | Validate the saved packages before play, then match actual runtime meshes to the validated paths. Kept the failed attempt and restarted all five runs. |

The Windows target compiled for each step. Ceiling, dedicated contact audit and frame walkthrough each have five fresh Unreal PIE sessions. The real 180 cm Character traverses the connection. Frame sessions pass through all eight frames both ways and inspect the physical jamb and head seams. No new room area, door leaf, UI or gameplay system was introduced. Material finish, interior lighting, exterior fog appearance and adjoining rooms remain on the live checklist. Backups are under AI/backups/mansion-guest-gallery/ceiling and /frames.
'''
path=root/'AI/build_log.md'
body=path.read_text(encoding='utf-8')
if '## Guest gallery ceiling and frames checkpoint' not in body:
    path.write_text(body+log,encoding='utf-8')
path=root/'AI/build_vs_asset.md'
body=path.read_text(encoding='utf-8')
if '### Guest gallery ceiling and frames' not in body:
    path.write_text(body+'''

### Guest gallery ceiling and frames

| Type | Choice | Source and reason |
| --- | --- | --- |
| 25 cm supporting gallery slab and soffit | BUILT | SM_Mansion_GuestGalleryCeiling. Existing kit/manifest and free-source screening contain no matching solid 24 m gallery slab. Approved Option C original structure. Poly Haven White Plaster 02 and Concrete Wall 008 finishes. |
| Three 100 cm rough-opening frames | ASSET, adapted | SM_PH_GalleryFrame_100 from the existing Poly Haven small frame, CC0. Native geometry, UVs and material, with only the separate exterior sill removed. |
| 120, 140, 175, 180, 185 cm rough-opening frames | ASSET, adapted by assembly | SM_PH_GalleryFrame_*. Original CC0 provider jambs and cut header sections. Native cross-section, retained source UVs, no rescaling. Actor scale 1.0. Head sections are combined to avoid changing the approved route openings. |
''',encoding='utf-8')
path=root/'CREDITS.md'
body=path.read_text(encoding='utf-8')
if '## Guest gallery ceiling and adapted frames' not in body:
    path.write_text(body+'''

## Guest gallery ceiling and adapted frames

- SM_Mansion_GuestGalleryCeiling is project-original fitted structure made under the approved Option C. Surface scans reuse Poly Haven White Plaster 02 and Concrete Wall 008, CC0. Powered by Poly Haven.
- Eight frame actors reuse Poly Haven Modular Urban Apartments Facade by James Ray Cock, CC0-1.0. https://polyhaven.com/a/modular_urban_apartments_facade . They use SM_PH_GalleryFrame_100, _120, _140, _175, _180 and _185, assembled from original unscaled jambs and cropped header sections with original UVs retained. The separate exterior sill was removed from these indoor copies. The original source asset remains unchanged. Derivative FBX files and preparation script remain in SourceArt/MansionGuestGallery and AI/scripts. Powered by Poly Haven.
- The five residential study photos remain outside Content and retain credits in AI/references/mansion-guest-gallery/sources.json.
''',encoding='utf-8')
print('\n'.join(report[:15]))
