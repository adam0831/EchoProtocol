"""Make a matched Unreal sheet and a five-photo grounds comparison."""

import json
from pathlib import Path

from PIL import Image,ImageDraw,ImageFont,ImageOps


STUDY = Path('D:/Projects/Faultline/AI/references/mansion-landscape')
FONTS = Path('C:/Windows/Fonts')
TITLE = ImageFont.truetype(str(FONTS/'segoeuib.ttf'),39)
LABEL = ImageFont.truetype(str(FONTS/'segoeuib.ttf'),23)
SMALL = ImageFont.truetype(str(FONTS/'segoeui.ttf'),18)
TEXT = '#24352b'
MUTED = '#43594b'
PAPER = '#eef1eb'


def panel(canvas,draw,file,x,y,label,width,height):
    draw.text((x,y),label,font=LABEL,fill=TEXT)
    draw.rectangle((x,y+34,x+width,y+34+height),fill='#c1c8be')
    with Image.open(STUDY/file) as source:
        image = ImageOps.contain(source.convert('RGB'),(width,height),Image.Resampling.LANCZOS)
    canvas.paste(image,(x+(width-image.width)//2,y+34+(height-image.height)//2))


def heading(canvas,label,sub):
    draw=ImageDraw.Draw(canvas)
    draw.text((24,12),label,font=TITLE,fill=TEXT)
    draw.text((25,65),sub,font=SMALL,fill=MUTED)
    return draw


views = json.loads((STUDY/'camera_comparison.json').read_text(encoding='utf-8'))
places = dict(outlet_approach='East outlet approach',outlet_bank='Outlet bank',
              drive_overview='Driveway overview',drive_street='Street arrival')
image=Image.new('RGB',(1480,1685),PAPER)
draw=heading(image,'Estate ground before and after',
             'Saved Unreal views. The camera keeps the old direction. Raised views retain the old ground position.')
for index,view in enumerate(views):
    key=view['view']
    top=104+index*389
    draw.text((24,top),places[key],font=LABEL,fill=TEXT)
    panel(image,draw,f'before_{key}.png',24,top+31,'Before',704,308)
    raised='restored_eye_cm' in view
    chosen=f'after_{"eye" if raised else "exact"}_{key}.png'
    label='New ground · raised to 170 cm' if raised else 'New ground · same camera'
    panel(image,draw,chosen,752,top+31,label,704,308)
image.save(STUDY/'compare_01.png')

sources=json.loads((STUDY/'sources.json').read_text(encoding='utf-8'))
gallery=Image.new('RGB',(1500,1000),PAPER)
draw=heading(gallery,'Estate landscape style comparison',
             'The game view shows the ground rebuild. The five published photographs guide the landscaping and hard edges.')
tiles=[('Estate review build','after_estate_overview.png','Unreal Engine capture')]
tiles += [(row['title'],row['file'],row['credit']) for row in sources]
for index,(label,file,credit) in enumerate(tiles):
    x=26+(index%3)*491
    y=120+(index//3)*430
    panel(gallery,draw,file,x,y,label,466,345)
    draw.text((x,y+390),credit,font=SMALL,fill=MUTED)
gallery.save(STUDY/'style_compare_01.jpg',quality=94)

camera_notes = [
    '# Matched camera review',
    '',
    'All four original camera coordinates and directions were rendered in the rebuilt level. The grid rose around two of them. The comparison sheet uses a second shot at 170 cm where the old camera is less than 140 cm above the new terrain. Each of those shots keeps the same horizontal position and aim.',
    '',
    '| View | Before | Exact position after | Current eye-height option |',
    '| --- | --- | --- | --- |',
]
for view in views:
    key = view['view']
    higher = f'[Raised view](after_eye_{key}.png)' if 'restored_eye_cm' in view else 'The exact view is used.'
    camera_notes.append(f'| {places[key]} | [Before](before_{key}.png) | [Exact after](after_exact_{key}.png) | {higher} |')
camera_notes += ['', '[Matched screenshots](compare_01.png) · [Five-photo comparison](style_compare_01.jpg)']
(STUDY/'camera_review.md').write_text('\n'.join(camera_notes)+'\n',encoding='utf-8')
