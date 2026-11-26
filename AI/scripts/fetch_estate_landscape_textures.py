"""Download the provider's unmodified PBR maps for the editable terrain layers."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen


TARGET = Path('estate-landscape-texture-stage')
SELECTION = {
    'Lawn': 'grass_ground',
    'Meadow': 'sparse_grass',
    'Soil': 'dirt_floor',
    'Gravel': 'gravel_floor_03',
    'Rock': 'rock_01',
    'Asphalt': 'asphalt_02',
}


def fetch(url):
    request = Request(url,headers={'User-Agent':'FaultlineAssetPipeline/1.0'})
    with urlopen(request,timeout=30) as response:
        return response.read()


def download(pair):
    layer,key = pair
    data = json.loads(fetch(f'https://api.polyhaven.com/info/{key}'))
    files = json.loads(fetch(f'https://api.polyhaven.com/files/{key}'))
    tile = [round(float(mm)/1000,3) for mm in data['dimensions'][:2]]
    assert min(tile)>0
    maps={}
    for label,provider in (('Color','Diffuse'),('Normal','nor_dx'),('Roughness','Rough')):
        spec = files[provider]['2k']['jpg']
        name = f'{key}/T_{layer}_{label}.jpg'
        path = TARGET/name
        path.parent.mkdir(parents=True,exist_ok=True)
        blob = path.read_bytes() if path.is_file() else b''
        if hashlib.md5(blob).hexdigest()!=spec['md5']:
            blob = fetch(spec['url'])
        assert len(blob)==spec['size'] and hashlib.md5(blob).hexdigest()==spec['md5']
        path.write_bytes(blob)
        maps[label]=dict(file=name,md5=spec['md5'],url=spec['url'],size=spec['size'])
    print(f'{layer}: {tile[0]} m repeat, three verified original 2K maps',flush=True)
    return layer,dict(asset=key,title=data['name'],source=f'https://polyhaven.com/a/{key}',
                      license='CC0-1.0',authors=list(data['authors']),tile_m=tile,maps=maps)


TARGET.mkdir(exist_ok=True)
with ThreadPoolExecutor(max_workers=6) as pool:
    sources=dict(pool.map(download,SELECTION.items()))
(TARGET/'textures.json').write_text(json.dumps(sources,indent=2)+'\n',encoding='utf-8')
