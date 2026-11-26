"""Check the saved photo study against the approved room plan."""

import hashlib
import json
import sys
from pathlib import Path

from PIL import Image


root = Path(sys.argv[1])
run = int(sys.argv[2])
references = root / 'AI/references/mansion-study'
sources = json.loads((references / 'sources.json').read_text(encoding='utf-8'))
notes = (references / 'notes.md').read_text(encoding='utf-8')
assert len(sources) == 5 and len({source['page'] for source in sources}) >= 2

hashes = set()
for source in sources:
    photo = references / source['file']
    assert photo.resolve().parent == references.resolve()
    assert source['credit'] and source['page'].startswith('https://')
    assert source['media'].startswith('https://')
    with Image.open(photo) as image:
        image.load()
        assert image.format == 'JPEG' and min(image.size) >= 500
    hashes.add(hashlib.sha256(photo.read_bytes()).hexdigest())
assert len(hashes) == 5

plan = json.loads((root / 'docs/floorplans/mansion_design.json').read_text(encoding='utf-8-sig'))['rooms']['G']
room, = [room for room in plan['rooms'] if room[0] == 'STUDY']
assert room[2:6] == [0, 0, 6, 7] and plan['z'] == 0
assert ['FOY', 'STUDY', 'W', 4, 1, 'swing'] in plan['doors']
assert ['STUDY', 'S', 2.7, 2.4, 'OUT'] in plan['windows']
assert ['STUDY', 'W', 3.9, 2.6, 'OUT'] in plan['windows']
assert all(value in notes for value in ('6 × 7 m', '84 cm', 'Y400', 'X270', 'Y390', '165 cm'))
assert (references / 'reference_sheet.jpg').stat().st_size > 10000

print(f'| {run:02d} | PASS | Five unique credited photographs decode; the written dimensions match the room, door and two windows. |')
