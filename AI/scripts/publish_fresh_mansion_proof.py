"""Record the fresh-map change and publish the first site photo comparison."""
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


PROJECT = Path('D:/Projects/Faultline')
AI = PROJECT/'AI'
STUDY = AI/'references/mansion-drainage'


def read(path):
    return path.read_text(encoding='utf-8-sig')


def put(path, text):
    path.write_text(text.rstrip()+'\n',encoding='utf-8')


def record(path, heading, text):
    before = read(path).split('\n'+heading+'\n',1)[0].rstrip() if path.exists() else ''
    put(path,before+'\n\n'+heading+'\n\n'+text)


def make_comparison():
    sources = [row for row in json.loads(read(STUDY/'sources.json')) if 'file' in row]
    assert len(sources) >= 5
    matches = [next(row for row in sources if row['title'] == name)
               for name in ('Rocky Point House','Rain Garden','Madrone Ridge Residence')]
    modes = [(STUDY/'game_01.png','Echo Protocol · current player view')]
    modes += [(STUDY/row['file'],row['title']) for row in matches]
    paper = Image.new('RGB',(1680,1100),'#f0eee6')
    ink = ImageDraw.Draw(paper)
    fonts = Path('C:/Windows/Fonts')
    title = ImageFont.truetype(str(fonts/'segoeuib.ttf'),44)
    label = ImageFont.truetype(str(fonts/'segoeuib.ttf'),24)
    body = ImageFont.truetype(str(fonts/'segoeui.ttf'),18)
    ink.text((30,16),'East drainage approach',font=title,fill='#17352e')
    ink.text((32,76),'Round 01  /  Terrain and planting study',font=body,fill='#37554d')
    for i,(file,caption) in enumerate(modes):
        x=30+820*(i%2)
        y=116+470*(i//2)
        ink.rounded_rectangle((x,y,x+800,y+448),radius=6,fill='#fdfbf4',outline='#b7c3b9')
        ink.text((x+18,y+12),caption,font=label,fill='#1a372f')
        with Image.open(file) as original:
            picture=ImageOps.contain(original.convert('RGB'),(770,378))
        paper.paste(picture,(x+15+(770-picture.width)//2,y+52+(378-picture.height)//2))
    ink.text((32,1050),'Project and photographer credits are listed in the study notes. The estate walls and culvert are pending.',font=body,fill='#37554d')
    paper.save(STUDY/'compare_01.png',optimize=True)
    put(STUDY/'differences.md','''# East drainage approach differences

[Round 01 comparison](compare_01.png) · [Landscape references](notes.md)

| Rank | What differs | Real places | Current game | Fix |
| ---: | --- | --- | --- | --- |
| 1 | Setting | A rocky bank blends into a planted property, with land continuing toward a house or hills. | The native rock scan ends at an open horizon. | Fit compatible estate ground outside the bank and add a continuous approach to the house. |
| 2 | Water path | Water has a clearly graded course with a channel, stones and vegetation. | The intended culvert has a marker and terrain near the player start. | Find a verified channel and culvert model at the planned width. Fit them after measuring the real opening. |
| 3 | Plant cover | Low cover and trees soften the rock edges and distinguish the walking path. | Six rooted plant groups are spread along the measured bank. The route remains open. | Add approved ground cover after the ditch and finished edges are placed. |''')
    assert all((STUDY/row['file']).is_file() for row in sources)
    with Image.open(STUDY/'compare_01.png') as result:
        assert result.size == (1680,1100)
        result.verify()


def write_records():
    placement = json.loads(read(AI/'mansion_fresh_level.json'))
    retirement = json.loads(read(AI/'mansion_retired_facility.json'))
    assert all(item['action']=='DELETED' for item in retirement['entries'])
    backup = json.loads(read(AI/'mansion_phase3_backup.json'))
    for kind in ('start','default','retired','deleted'):
        contents = read(AI/'test_runs'/f'mansion_fresh_{kind}.md')
        assert contents.count('| PASS |') == 5
    record(AI/'build_log.md','## Fresh mansion map and facility retirement',
           f"""The phase backup verified {backup['VerifiedFiles']:,} files. Created /Game/Maps/L_EchoProtocol_Mansion as an empty world and set the real walking player and Kill Z to −1,000 cm. The drain marker remains a planned hook. The player starts at {placement['start_cm']} cm after native-scale collision probes.

Imported Coast Rocks 02 and Coast Land Rocks 04 at 2K with matching Poly Haven file hashes. Used Coast Rocks 02 at scale 1.0. Placed two native trees and four native shrubs. The installed apartment wall panels measure 0 cm in depth. The structural kit is still missing.

Set both the game and editor start maps to the new level. Moved both former facility maps to quarantine through Unreal. Unreal's deletion command left the two files in place. A fresh editor verified that neither quarantine package had references. Removed the two exact verified files after matching their SHA-256 hashes and checking the five quarantine test results. Earlier archived copies remain available. Separate five-run logs cover the initial level, its default startup, pre-deletion and post-deletion. They verified 7 sourced meshes, walking, crouching, a 45 cm jump, landing and respawn.

The eye-height view shows the rock bank and open horizon. The full estate, culvert and house shell still need compatible structure. [Comparison](references/mansion-drainage/compare_01.png) · [Retirement receipt](mansion_retired_facility.json) · [Post-deletion checks](test_runs/mansion_fresh_deleted.md)""")
    record(PROJECT/'CREDITS.md','## Fresh mansion terrain',
           '''Powered by Poly Haven. Original scans are licensed CC0 1.0. [Poly Haven license](https://polyhaven.com/license)

| Source | Artist | License | Use |
| --- | --- | --- | --- |
| [Coast Rocks 02](https://polyhaven.com/a/coast_rocks_02) | Rob Tuytel, Rico Cilliers | CC0 1.0 | East drainage rock bank. |
| [Coast Land Rocks 04](https://polyhaven.com/a/coast_land_rocks_04) | Rob Tuytel, Rico Cilliers | CC0 1.0 | Measured terrain candidate. |
| [Tree Small 02](https://polyhaven.com/a/tree_small_02) | Rico Cilliers | CC0 1.0 | Drainage shade trees. |
| [Shrub 04](https://polyhaven.com/a/shrub_04) | Rico Cilliers | CC0 1.0 | Drainage planting. |''')


make_comparison()
write_records()
print('Saved the photo comparison, differences, credits and technical change record.')
