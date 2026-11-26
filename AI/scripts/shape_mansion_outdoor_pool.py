"""Lower only the terrain under the backed pool shell, retaining one Landscape."""

import array
import hashlib
import json
from pathlib import Path
import sys


source, output=map(Path,sys.argv[1:])
output.mkdir(parents=True,exist_ok=True)
spec=json.loads((source/'estate_grade.json').read_text(encoding='utf-8'))
height=array.array('H')
with (source/'estate_grade.r16').open('rb') as file:
    height.fromfile(file,spec['vertices']**2)
assert sys.byteorder=='little' and spec['spacing_cm']==50
assert hashlib.sha256(height.tobytes()).hexdigest()==spec['sha256']
nx,ny=spec['origin_cm']
delta=int(spec['spacing_cm'])
size=spec['vertices']
low,near,right,far=-1600,3300,-200,3800
bottom=-179
level=round(32768+bottom*128/spec['z_scale'])
count=0
for x in range(low,right+1,delta):
    for y in range(near,far+1,delta):
        u,v=(x-nx)/delta,(y-ny)/delta
        assert u.is_integer() and v.is_integer()
        i=int(v)*size+int(u)
        height[i]=level
        count+=1
assert count==319
data=height.tobytes()
(output/'estate_grade.r16').write_bytes(data)
spec['sha256']=hashlib.sha256(data).hexdigest()
spec.setdefault('stages',{})['outdoor_pool']={'excavation_bounds_cm':[low,near,right,far],
      'bottom_cm':bottom,'changed_vertices':count,
      'note':'The wall and basin cover the entire cut and carry the inner edge of the deck.'}
(output/'estate_grade.json').write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8')
