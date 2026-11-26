"""Make local height and visibility edits to the saved estate grade."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


def blend(ground, target, amount):
    return ground + (target - ground) * amount


def smooth(a, b, value):
    t = np.clip((value - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def box_weight(x, y, bounds, feather):
    x0, y0, x1, y1 = bounds
    distance = np.maximum.reduce([x0 - x, x - x1, y0 - y, y - y1])
    return 1 - smooth(0, feather, distance)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('drain', 'stair', 'garden'))
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    folder = args.source
    spec = json.loads((folder / 'estate_grade.json').read_text(encoding='utf-8'))
    size = spec['vertices']
    step = spec['spacing_cm']
    origin_x, origin_y = spec['origin_cm']
    x, y = np.meshgrid(origin_x + np.arange(size) * step, origin_y + np.arange(size) * step)
    units = spec['z_scale'] / 128
    raw = np.fromfile(folder / 'estate_grade.r16', dtype='<u2').reshape(size, size)
    ground = (raw.astype(float) - 32768) * units
    mask_path = folder / 'estate_visibility.r8'
    visibility = (np.fromfile(mask_path, dtype=np.uint8).reshape(size, size)
                  if mask_path.exists() else np.zeros((size, size), dtype=np.uint8))
    edits = spec.setdefault('checkpoint_edits', {})

    if args.stage == 'drain':
        # Keep soil above the buried roof, then remove the terrain triangles directly
        # over the daylight cut. At the far end concrete and ditch bed overlap.
        support = box_weight(x, y, (3700, 1400, 4850, 1700), 125)
        ground = blend(ground, np.maximum(ground, -44), support)
        landing = box_weight(x, y, (5150, 1400, 5300, 1750), 44)
        ground = blend(ground, np.minimum(ground, -367), landing)
        near_mouth = box_weight(x, y, (5300, 1500, 5300, 1600), 45)
        ground = blend(ground, -365, near_mouth)
        cut = (x >= 4850) & (x <= 5200) & (y >= 1400) & (y <= 1700)
        visibility[cut] = 255
        edits['drain'] = {'portal_cut_cm': [4850, 1400, 5200, 1700],
                          'apron_finish_cm': -365, 'outdoor_join_cm': [5300, 1560]}
    elif args.stage == 'stair':
        cut = (x >= 2400) & (x <= 2800) & (y >= 1350) & (y <= 1850)
        visibility[cut] = 255
        edits['stair'] = {'stairs_opening_cm': [2400, 1350, 2800, 1850],
                          'basement_cm': -360, 'ground_landing_cm': 0}
    else:
        # Keep a walkable, level construction pad until the pool shell is fitted.
        # The surrounding ground falls gently away from the pool footprint.
        terrace = [400, 2800, 2900, 3500]
        pool = [-1600, 3300, -200, 3800]
        terrace_level = -2 - np.clip(y - 2800, 0, 700) * .015
        ground = blend(ground, terrace_level, box_weight(x, y, terrace, 180))
        distance = np.maximum.reduce([pool[0] - x, x - pool[2], pool[1] - y, y - pool[3]])
        pool_rim = -12 - np.clip(distance, 0, 160) * .015
        ground = blend(ground, pool_rim, box_weight(x, y, (-1800, 3100, 100, 4000), 160))
        edits['garden'] = {'terrace_cm': terrace, 'pool_cm': pool, 'terrace_slope_percent': 1.5,
                           'pool_structure_pending': True}

    encoded = np.rint(32768 + ground / units).astype('<u2')
    assert encoded.min() > 0 and encoded.max() < 65535
    if args.stage == 'garden':
        fitted = (encoded.astype(float) - 32768) * units / 100
        garden_rows = {
            'Garden terrace': (terrace, -.02, .107),
            'Outdoor pool': (pool, -.12, .007),
        }
        for check in spec['pad_checks']:
            if check['name'] in garden_rows:
                (left, bottom, right, top), datum, tolerance = garden_rows[check['name']]
                zone = fitted[(x >= left) & (x <= right) & (y >= bottom) & (y <= top)]
                spread = float(np.ptp(zone))
                assert spread <= tolerance, (check['name'], spread)
                check.update(target_z_m=datum, min_z_m=float(zone.min()),
                             max_z_m=float(zone.max()), allowed_spread_m=tolerance)
    spec['sha256'] = hashlib.sha256(encoded.tobytes()).hexdigest()
    encoded.tofile(folder / 'estate_grade.r16')
    Image.fromarray(encoded).save(folder / 'estate_grade.png')
    visibility.tofile(mask_path)
    (folder / 'estate_grade.json').write_text(json.dumps(spec, indent=2) + '\n', encoding='utf-8')
    print(args.stage, edits[args.stage], 'changed heights:', int(np.count_nonzero(raw != encoded)))


if __name__ == '__main__':
    main()
