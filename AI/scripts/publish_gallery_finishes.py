"""Publish measured live-gallery finishes and lighting, retaining rejected trials."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps,ImageDraw
root=Path('D:/Projects/Faultline')
folder=root/'AI/references/mansion-guest-gallery'
steps=[]
for stage in ('ceilingfinish','wallfinish','lighting'):
    runs=[json.loads((root/f'AI/test_runs/mansion_gallery_{stage}_{i:02d}.json').read_text()) for i in range(1,6)]
    assert all(r['passed'] and not r['gaps'] and r['pbr_controls_verified'] for r in runs),stage
    steps.append((stage,runs[-1]))
images=[]
for i in range(1,6):
    path=folder/f'lighting_runs/run_{i:02d}/lighting_image_checks.json'
    result=json.loads(path.read_text())
    assert result['passed'],path
    images.append(result)

def sheet(path,entries):
    picture=Image.new('RGB',(1280,435*((len(entries)+1)//2)),'#181818')
    draw=ImageDraw.Draw(picture)
    for i,(file,label) in enumerate(entries):
        x,y=i%2*640,i//2*435
        with Image.open(file) as src:picture.paste(ImageOps.pad(src.convert('RGB'),(640,400)),(x,y))
        draw.text((x+12,y+411),label,fill='white')
    picture.save(path,quality=92)
entries=[]
for view in ('west','east','connection','return'):
    entries += [(folder/f'frames_{view}.png',f'Before paint and lighting - {view}'),
                (folder/f'lighting_{view}.png',f'After paint and lighting - {view}')]
sheet(folder/'finishes_before_after.jpg',entries)
sheet(folder/'compare_03.jpg',[(folder/'stradella.jpg','Reference - calm plaster and warm stone'),
                             (folder/'lighting_west.png','Ours - finished paint and balanced light'),
                             (folder/'hollywood.jpg','Reference - readable indoor and outdoor tones'),
                             (folder/'lighting_connection.png','Ours - the gallery / front hall connection')])

def clip(path):
    data=np.asarray(Image.open(path).convert('RGB'))
    return float(np.all(data>=250,axis=2).mean())
metrics=['# Gallery lighting view checks','',
    'Five fresh rendered sets accompany the five lighting walkthroughs. The checklist view-check row uses these same five sessions. No extra runs are claimed.','',
    '| Run | Result | West white clipping | East white clipping | West floor mean | East floor mean |',
    '| ---: | --- | ---: | ---: | ---: | ---: |']
for i,data in enumerate(images,1):
    a,b=data['shots'][:2]
    metrics.append(f'| {i:02d} | PASS | {a["clipped_white_fraction"]:.2%} | {b["clipped_white_fraction"]:.2%} | {a["floor_mean"]} | {b["floor_mean"]} |')
(root/'AI/test_runs/mansion_gallery_lighting_views.md').write_text('\n'.join(metrics)+'\n',encoding='utf-8')
report=['# Guest gallery paint and lighting checkpoint','',
        'The gallery has separate matte wall and ceiling instances using the existing Poly Haven White Plaster 02 scan. The large dark mottling and coarse normal relief are reduced. Eight native-size provider fittings supply shadow-casting light. Fixed exposure and reduced close-range haze retain detail through the openings.','',
        '[Before and after](finishes_before_after.jpg) · [Reference comparison](compare_03.jpg) · [Research and source choice](finish_study.md) · [Five rendered checks](../../test_runs/mansion_gallery_lighting_views.md)','',
        '| Step | Fresh runs passed | Probes in each final run | Waypoints reached | Gaps |',
        '| --- | ---: | ---: | ---: | ---: |']
for stage,r in steps:report.append(f'| {stage} | 5/5 | {r["probes"]} | {len(r["reached"])} | 0 |')
report += ['','All runs use the real 180 cm walking character, pass through the eight frames in both directions, and check the existing floor, wall and ceiling joints. Material tests read the saved source textures, colour spaces, instance controls and master defaults. Light runs check eight fixtures, ceiling contact, light output, shadows and manual exposure. Five independently rendered sets are archived under lighting_runs/.','',
           '| View | White clipping before | White clipping after |', '| --- | ---: | ---: |']
for name in ('west','east','connection','return'):
    report.append(f'| {name} | {clip(folder/f"frames_{name}.png"):.2%} | {clip(folder/f"lighting_{name}.png"):.2%} |')
report += ['','White clipping means all three 8-bit channels are at least 250. This measures the saved rendered images, not scene-referred luminance or every possible player view. The two gallery floor samples must remain between 45 and 235 in mean brightness, with under 1% clipped floor pixels. Both main views pass.','',
           '## What changed','',
           '- Ceiling colour contrast 0.10 and normal strength 0.08. Wall colour contrast 0.16 and normal strength 0.13. Fine scan variation remains visible up close. Matte roughness means are 0.86 and 0.80.',
           '- Existing M_Surface_Master now has exposed finish controls. Their defaults are 1.0, preserving existing instances. Only the gallery and its shared front hall partition use the new tuned paint instances.',
           '- Eight 91.22 cm Poly Haven linear fixtures, scale 1.0, touch the ceiling. Each has a downward 4000 lumen, 4000 K rect light with shadows. No luminous placeholder meshes were added.',
           '- Fixed exposure uses ISO 800, 1/60 s, f/4, EV100 about 6.91. Bloom is 0.10. Daylight is 4000 lux with a softer source. Haze density is 0.001 and starts at 40 m.',
           '- The first lighting preview recovered exterior detail but made the gallery too dark. It failed the image checks before any clean lighting run was counted. Preserved that trial, then increased fixture output and adjusted exposure before restarting. See AI/test_runs/mansion_gallery_lighting_attempts.md.','',
           '## Remaining differences from the photos','',
           '| Rank | Current difference | Next work |','| ---: | --- | --- |',
           '| 1 | Gallery is empty, while the reference homes have purposeful furniture or display groups. | Add the planned main furniture group without obstructing circulation. |',
           '| 2 | Side openings still lead to unfinished adjoining rooms, and door leaves are pending. | Continue the adjoining rooms and their working doors. |',
           '| 3 | Frame surfaces are more weathered than the quiet reference joinery, and finishing details remain sparse. | Refine those surfaces and fitted details in the next room-detail pass. |',
           '| 4 | The surrounding estate and other rooms are still under construction. | Continue their existing checklist tasks. |','',
           'No current account or missing-asset blocker. This finishes the requested gallery paint and lighting pass. It does not complete the full mansion or establish a frame-rate guarantee.']
(folder/'finishes_checkpoint.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
study=folder/'finish_study.md'
text=study.read_text(encoding='utf-8')
if '## Final tuning after the rendered trial' not in text:
    study.write_text(text+'\n\n## Final tuning after the rendered trial\n\nThe initial 1100 lm / 3500 K / ISO400 combination recovered the exterior but left the floor too dark. It was rejected. The accepted setup uses 4000 lm per fixture, 4000 K, fixed ISO800 / 1/60 s / f4 (EV100 6.9069). Five fresh rendered sets pass the clipping and floor-readability checks, paired with five actual Character walks. The earlier trial and its metrics are retained.\n',encoding='utf-8')
path=folder/'checkpoint.md'
if not (folder/'before_finishes_checkpoint.md').exists():(folder/'before_finishes_checkpoint.md').write_text(path.read_text(encoding='utf-8'),encoding='utf-8')
path.write_text('\n'.join(report)+'\n\n[Earlier enclosure checkpoint](before_finishes_checkpoint.md)\n',encoding='utf-8')
log='''

## Guest gallery paint and lighting

| Actor or asset | Problem | Change and purpose |
| --- | --- | --- |
| M_Surface_Master | No albedo/normal/roughness contrast controls; old instance macro settings were absent from the actual graph. | Added exposed colour, normal and roughness finish controls with identity defaults. Backed up the original asset. Source textures remain connected. |
| GuestGalleryCeiling plaster slot | Raw scan looked strongly mottled and coarse. | Assigned MI_GalleryCeiling, using the source Poly Haven diffuse, DirectX normal and linear roughness with reduced variation and matte response. |
| GuestGalleryWalls and FrontHallNorth | Mottled render did not read as quiet contemporary paint. | Assigned MI_GalleryWalls to the gallery and shared partition, keeping the same source grain at reduced contrast. |
| Gallery ceiling fixtures and rect lights | No room fittings explained the light. | Eight source-model linear fittings at native scale, tops contacting Z355. Each has a 4000 lm / 4000 K shadow-casting rect source at the diffuser face. Fixture positions serve the circulation line at 3 m centres. |
| Estate photographic exposure | Auto exposure clipped the outdoor view. | Added one fixed unbound exposure volume, ISO800, shutter60, f4, bloom0.1. This intentionally balances indoor and outdoor views across the current estate. |
| Estate daylight and distance haze | Extremely dim daylight and dense near fog washed the gallery out under exposure gain. | Daylight4000lux, source angle5deg. Fog density0.001, start4000cm. Near gallery depth is clear while distant haze remains. |

Ceiling and wall steps each passed five fresh Unreal Character runs. Lighting passed five new Character runs, each with a fresh six-view D3D12 render and pixel checks. The view-check checklist row uses those same five render sessions. No extra sessions are invented. The first dark lighting preview was rejected before the clean sequence and is retained with metrics. Matched before/after and references are in AI/references/mansion-guest-gallery. The source model and scan are already approved CC0 Poly Haven assets. The Modern Ceiling Lamp API returned403, so the installed slim fixture was used without waiting for an account. No floor-plan, door clearance, C++ gameplay, camera motion or UI change. The Windows target compiled for every step; backups are under AI/backups/mansion-guest-gallery/{ceilingfinish,wallfinish,lighting}.
'''
path=root/'AI/build_log.md';body=path.read_text(encoding='utf-8')
if '## Guest gallery paint and lighting' not in body:path.write_text(body+log,encoding='utf-8')
path=root/'CREDITS.md';body=path.read_text(encoding='utf-8')
if '## Guest gallery paint and linear lighting' not in body:
    path.write_text(body+'''

## Guest gallery paint and linear lighting

- MI_GalleryCeiling and MI_GalleryWalls reuse Poly Haven White Plaster 02, CC0-1.0, with the existing colour, DirectX normal and roughness textures. Shader contrast and roughness controls are project work. https://polyhaven.com/a/white_plaster_02 . Powered by Poly Haven.
- Eight native-scale fixtures reuse the existing mounted_fluorescent_lights_a mesh and source materials from Poly Haven Mounted Fluorescent Lights, CC0-1.0. https://polyhaven.com/a/mounted_fluorescent_lights . No new textures or purchased model. Powered by Poly Haven.
- Light-source and exposure settings are original project data. Reference photographs remain outside Content with their existing credits.
''',encoding='utf-8')
path=root/'AI/build_vs_asset.md';body=path.read_text(encoding='utf-8')
if '### Guest gallery paint and light' not in body:
    path.write_text(body+'''

### Guest gallery paint and light

| Piece | Choice | Source and fit |
| --- | --- | --- |
| Wall and ceiling paint | ASSET finish with original shader controls | Reused Poly Haven White Plaster 02 diffuse, DirectX normal and roughness maps. Gallery instances of M_Surface_Master reduce mottle and relief without replacing the scan by a flat material. |
| Eight slim ceiling fixtures | ASSET | Existing Poly Haven Mounted Fluorescent Lights A, 91.22 x 4.02 x 3.54 cm, CC0. Native scale. The Modern Ceiling Lamp API request returned403; the installed slim source fits the circulation line and requires no login. |
| Rect sources and photographic exposure | Project settings | Actual Unreal light components in source fixtures, with shadows. No invented fixture models or luminous placeholder geometry. |
''',encoding='utf-8')
print('\n'.join(report[:15]))
