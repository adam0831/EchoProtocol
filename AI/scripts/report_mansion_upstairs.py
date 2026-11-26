import json,re,sys
from pathlib import Path
from collections import Counter
from PIL import Image,ImageOps,ImageDraw,ImageFont
ROOT=Path('D:/Projects/Faultline');OUT=ROOT/'AI/references/mansion-upstairs'
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
def sheet(name,pairs):
 im=Image.new('RGB',(1600,520*len(pairs)),(24,24,24));d=ImageDraw.Draw(im)
 for y,row in enumerate(pairs):
  for x,(file,caption) in enumerate(row):
   source=Image.open(OUT/file).convert('RGB');source=ImageOps.contain(source,(800,472))
   im.paste(source,(x*800+(800-source.width)//2,y*520+(472-source.height)//2));d.text((x*800+14,y*520+482),caption,font=font,fill='white')
 im.save(OUT/name,quality=94)
sheet('compare_01.jpg',[[('01-l019-stair.jpg','Reference: House L019 / Sebastian Kolm'),('furnish_stairs.png','Our stairs: same native rise, full guards and landing')],[('stradella.jpg','Reference: Stradella Ridge / Mike Kelley'),('furnish_gallery.png','Our upstairs gallery: calm plaster, oak and storage')],[('trigg.jpg','Reference: Trigg Residence / Dion Robeson'),('furnish_lounge.png','Our family lounge: four lounge chairs, low table')]])
sheet('before_after.jpg',[[('rooms_lounge.png','Before: enclosed room, lights and furniture not installed'),('furnish_lounge.png','After: fitted light sources and complete furniture')],[('rooms_gallery.png','Before: unlit upstairs gallery'),('furnish_gallery.png','After: usable gallery and clear passage')]])
(OUT/'difference_table.md').write_text('''# Upstairs reference comparison

| Rank | Reference feature | Before | Change / remaining difference |
|---:|---|---|---|
| 1 | A real connection between floors | Upstairs was a plan only | A native 380 cm stair, turn landing and north-facing exit now connect to the existing entrance. |
| 2 | Continuous safe floor edges | Existing bridge opening did not fit the stair | Widened its opening to 340 cm, added fitted 105 cm guards and oak coping. Both flights remain native scale. |
| 3 | Solid finished rooms | No upper walls or lounge floor | Built family gallery and 5 x 10 m family lounge, solid slabs/walls and 300 cm clear ceilings, with columns below the lounge. |
| 4 | Fitted window details | First structural cut was too wide | Native 212 cm frames overlap 200 cm openings by 6 cm per side. The failed jamb test was retained, then all five tests restarted. |
| 5 | Usable light | Initial closed-room capture was dark | Sixteen source ceiling fixtures with real 4000 K shadow-casting lights; existing fixed exposure retained. |
| 6 | Purposeful household furniture | Empty rooms | Four modern armchairs, low table, complete storage and plant assemblies at native scale. Route passes along the west side of the conversation group. |
| 7 | More refined bespoke glazing and trim | Current source frames have a weathered finish | Similar to the accepted downstairs style, but not an exact match for the minimal reference glazing. Further art refinement remains on the full-game list. |
| 8 | Complete surrounding house | Other bedroom/service rooms are still unbuilt | Their walls stay closed until their floors and routes are safe. The upstairs extension does not claim the whole mansion is finished. |

Photos are credited in sources.json, outside Content. These sheets use actual Unreal screenshots; no game screenshot was altered. No claim of completed whole-game photorealism or measured 60 fps. Final tests cover this extension, not all future rooms or mission systems.
''',encoding='utf-8')
if '--sheets-only' in sys.argv:raise SystemExit(0)
rows=[]
for stage in ('sprint','access','rooms','furnish','review'):
 p=ROOT/f'AI/test_runs/upper_{stage}.json';r=json.loads(p.read_text(encoding='utf-8'))
 assert r['passed'] and len(r['runs'])==5,(stage,r.get('error'))
 rows.append(f"| {stage} | 5 / 5 | "+(str(r['runs'][-1].get('probes','movement')))+" |")
report=['# Upstairs checkpoint','','The Windows game includes a reachable upstairs gallery, family lounge and hold-Shift sprint.','','| Step | Clean tests | Probes per run |','|---|---:|---:|',*rows,'','Backups: AI/backups/mansion-upstairs-20261120. Complete source/placement reasons: AI/build_log.md and AI/build_vs_asset.md.','', '[Reference comparison](compare_01.jpg) · [Before/after](before_after.jpg) · [Ranked differences](difference_table.md)']
(OUT/'checkpoint.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
