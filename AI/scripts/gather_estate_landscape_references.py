"""Keep credited photographs of completed gardens in the study folder."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from PIL import Image


TARGET = Path('estate-landscape-reference-stage')
CASES = (
    ("Chilmark Residence", "STIMSON",
     "https://www.stimsonstudio.com/chilmark",
     ("https://images.squarespace-cdn.com/content/v1/675318540e180f1801c6421e/573215f8-2bca-4b88-8823-e01646277366/Chilmark%2B4.jpg",),
     "A defined court and gardens lead into the house, with maintained lawn giving way to meadow."),
    ("Madrone Ridge", "Marion Brenner, via ASLA Northern California",
     "https://asla-ncc.org/award/madrone-ridge-residence/",
     ("https://asla-ncc.org/wp-content/uploads/2026/04/Madrone-Ridge_Page_06.jpg",),
     "The geometric pool terrace meets a broad lawn and layered plantings along a real hillside."),
    ("Verde Vista", "Ten Eyck Landscape Architects",
     "https://www.teneyckla.com/projects/residential/verde-vista",
     ("https://static.spacecrafted.com/a14c31ee272d48ebbd417ec0d1c582e8/i/bb572b5f7b3d4fe28d24d6bad0481266/1/GCuCv726vxAVM9sgTpS4n8/1.jpg",),
     "Gravel and concrete trace the driveway through stepped planting to a clearly defined arrival."),
    ("Menemsha Meadows", "Neil Landino, via Dan Gordon Landscape Architects",
     "https://dangordon.com/landscapes/menemsha-meadows",
     ("https://dangordon.com/wp-content/cache/images/02_Menemsha%20Meadows_marked.jpg",),
     "The peastone arrival meets a maintained court while the surrounding slopes run into native meadow."),
    ("Bridle Path Residence", "Ten Eyck Landscape Architects",
     "https://teneyckla.com/projects/residential/bridle-path-residence",
     (Path("D:/Projects/Faultline/AI/references/mansion-ditch/reference_01.jpg"),),
     "Drainage is set into planted earth below the walk. Walls and steps support real changes in height."),
)


class PreviewImage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attributes):
        attr = dict(attributes)
        if tag=='meta' and attr.get('property')=='og:image' and attr.get('content'):
            self.urls.append(attr['content'])


def read(url, referer):
    if isinstance(url,Path):
        return url.read_bytes()
    request = Request(url, headers={"User-Agent":"Mozilla/5.0","Referer":referer})
    with urlopen(request,timeout=15) as source:
        return source.read(20_000_000)


def photo(row):
    index,(name,credit,page,candidates,description) = row
    parser=PreviewImage()
    errors=[]
    for url in (*candidates,None):
        opts = (url,)
        if url is None:
            try:
                parser.feed(read(page,page).decode('utf-8',errors='replace'))
                opts = tuple(urljoin(page,value) for value in parser.urls)
            except OSError as problem:
                errors.append(str(problem))
                continue
        for candidate in opts:
            try:
                with Image.open(BytesIO(read(candidate,page))) as source:
                    assert source.width>=550 and source.height>=350, source.size
                    file = TARGET/f'reference_{index:02d}.jpg'
                    source.thumbnail((1800,1200),Image.Resampling.LANCZOS)
                    source.convert('RGB').save(file,quality=91)
                    digest=hashlib.sha256(file.read_bytes()).hexdigest()
                    return dict(title=name,credit=credit,page=page,photo=str(candidate),
                                file=file.name,sha256=digest,description=description)
            except (OSError,AssertionError) as problem:
                errors.append(str(problem))
    raise RuntimeError(f'{name}: {errors}')


TARGET.mkdir(exist_ok=True)
with ThreadPoolExecutor(max_workers=5) as pool:
    outcomes = list(pool.map(photo,enumerate(CASES,1)))
(TARGET/'sources.json').write_text(json.dumps(outcomes,indent=2)+'\n',encoding='utf-8')
notes = [
    '# Estate grounds reference study',
    '',
    'Real photographs from built project galleries, kept outside Unreal Content for comparison.',
    '',
    '| Project | Observation to apply |',
    '| --- | --- |',
]
for row in outcomes:
    notes.append(f"| [{row['title']}]({row['page']}) · [{row['credit']}]({row['file']}) | {row['description']} |")
notes += [
    '',
    'Keep the arrival court and terrace level with the house. Give paved areas a clear edge and use larger, softer drifts of planting beyond them. Make mown lawn the main garden surface. Use soil and gravel where they serve a bed, path or drain. Beyond the boundary, the slopes carry meadow and dark soil. Rock is concentrated around the outfall and the steeper ridges.',
    '',
    '| Rank | Difference | Current Unreal view | Target |',
    '| --- | --- | --- | --- |',
    '| 1 | Continuous site | Sky shows through the separate scan edges. | One ground surface runs under the estate and through the distant hills. |',
    '| 2 | Grading | The old approach lies below the door. | A level arrival court connects to the threshold and to a graded approach from the street. |',
    '| 3 | Grounds finish | Bare rock dominates the view. | Broad grass panels, two-tone planting beds and distinct gravel or paved circulation. |',
    '| 4 | Drainage | The natural bank covers the planned drain. | A clear low channel has diminishing rock at the outlet and planted slopes beside it. |',
    '| 5 | Details | Hard edges are bare scanned cliffs. | Flush paved edges, measured curbs and planted ground at the wall footings. |',
]
(TARGET/'notes.md').write_text('\n'.join(notes)+'\n',encoding='utf-8')
for item in outcomes:
    print(item['file'],item['title'])
