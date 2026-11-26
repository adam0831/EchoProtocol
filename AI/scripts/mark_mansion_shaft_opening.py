"""Open the Landscape only inside the supported lift shaft and floor margins."""

import json
from pathlib import Path
import sys


root,out=map(Path,sys.argv[1:])
grade=json.loads((root/'estate_grade.json').read_text(encoding='utf-8'))
visible=bytearray((root/'estate_visibility.r8').read_bytes())
row=grade['vertices']
assert len(visible)==row*row and grade['spacing_cm']==50
ox,oy=grade['origin_cm']
for x in (2800,2850,2900,2950,3000):
    for y in range(1450,1851,50):
        u,v=(x-ox)/50,(y-oy)/50
        assert u.is_integer() and v.is_integer()
        visible[int(v)*row+int(u)]=255
out.mkdir(parents=True,exist_ok=True)
(out/'estate_visibility.r8').write_bytes(visible)
