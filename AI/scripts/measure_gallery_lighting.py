"""Measure highlight clipping and floor readability in actual Unreal screenshots."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image
stage=sys.argv[1]
folder=Path('D:/Projects/Faultline/AI/references/mansion-guest-gallery')
rows=[]
for name in ('west','east','connection','return'):
    path=folder/f'{stage}_{name}.png'
    a=np.asarray(Image.open(path).convert('RGB'),dtype=np.float32)
    clipped=np.all(a>=250,axis=2)
    h,w=a.shape[:2]
    floor=a[int(h*.70):int(h*.9),int(w*.44):int(w*.56)]
    row=dict(view=name,clipped_white_fraction=round(float(clipped.mean()),5),
             dark_fraction=round(float(np.all(a<8,axis=2).mean()),5),
             floor_mean=round(float(floor.mean()),2),
             floor_clipped_fraction=round(float(np.all(floor>=250,axis=2).mean()),5))
    rows.append(row)
result=dict(stage=stage,shots=rows,passed=all(r['clipped_white_fraction']<.03 and r['dark_fraction']<.15
    and 45<r['floor_mean']<235 and r['floor_clipped_fraction']<.01 for r in rows[:2]))
(folder/f'{stage}_image_checks.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
if not result['passed']:sys.exit(1)
