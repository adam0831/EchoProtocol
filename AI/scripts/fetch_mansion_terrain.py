"""Fetch the original Poly Haven terrain studies and validate download hashes."""
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent / 'mansion-terrain-stage'
VARIANTS = {'coast_land_rocks_04': '2k', 'coast_rocks_02': '2k'}


def request(url):
    with urlopen(Request(url, headers={'User-Agent':'FaultlineAssetPipeline/1.0'}), timeout=30) as response:
        return response.read()


def save(directory, name, spec):
    destination = directory / name
    payload = destination.read_bytes() if destination.is_file() else b''
    if hashlib.md5(payload).hexdigest() != spec['md5']:
        payload = request(spec['url'])
    if len(payload) != spec['size'] or hashlib.md5(payload).hexdigest() != spec['md5']:
        raise RuntimeError(f'Failed the Poly Haven size or hash check for {name}')
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(payload)


records = []
for key, resolution in VARIANTS.items():
    folder = ROOT / key
    filename = f'{key}_{resolution}.gltf'
    entries = json.loads(request(f'https://api.polyhaven.com/files/{key}'))
    bundle = entries['gltf'][resolution]['gltf']
    save(folder, filename, bundle)
    for path, spec in bundle['include'].items():
        save(folder, path, spec)
    records.append(dict(key=key, name=key.replace('_',' ').title(), author='Rob Tuytel, Rico Cilliers',
                        url=f'https://polyhaven.com/a/{key}', license='CC0-1.0', filename=f'{key}/{filename}'))
    print(f'[MansionTerrain] Verified {key} {resolution} ({len(bundle["include"])+1} files)',flush=True)
(ROOT / 'sources.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
