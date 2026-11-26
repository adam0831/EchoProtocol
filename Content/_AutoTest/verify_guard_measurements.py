import hashlib
import json
from pathlib import Path

ai = Path('D:/Projects/Faultline/AI')
plan = json.loads((ai/'mansion_guard_fit.json').read_text(encoding='utf-8'))
selected = plan['selected']
assert selected['uid']=='c519fbb6e3234beeaba317c5ba3bcd26'
assert selected['license'].rstrip('/').endswith('/by/4.0')
study = ai/'references/mansion-guard'
assert hashlib.sha256((study/(selected['uid']+'.glb')).read_bytes()).hexdigest()==selected['sha256']
lane = plan['lane_cm']
hut = plan['booth_envelope_cm']
landing = plan['door_landing_cm']
walk = plan['pedestrian_path_cm']
width,length,height = selected['native_cm']
assert 179 <= width <= hut[2]-hut[0] and 277 <= length <= hut[3]-hut[1] and 294 <= height <= 296
assert lane[2]-lane[0]==600 and hut[0]-lane[2]==10
assert walk[2]-walk[0]==120 and walk[2]<lane[0]
assert landing[0]>=hut[0] and landing[2]<=hut[2] and landing[1]==hut[3] and landing[3]-landing[1]>=120
assert (study/'fit_01.png').stat().st_size>10000
