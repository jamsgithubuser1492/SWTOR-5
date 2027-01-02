#!/usr/bin/env python3
"""Cuts skyline backdrops, front view barricades and notice boards.

Run from the repo root after cut_street.py:  python3 .claude/art/cut_batch7.py

Skyline: the dusk and night bands are resized to the 1216 px wide vista prop and cropped to its 138 px window (the sill below is still
drawn in code, along with the tactical overlay). Barricades and boards are trimmed PNGs drawn bottom centred in their footprints.
The isometric barricade sheet (ENV_barricades_iso.jpg) is kept in assets/source but unused, the front view fits the top down game better.
"""
import importlib.util
import json
import numpy as np
from PIL import Image

spec = importlib.util.spec_from_file_location('cut_street', '.claude/art/cut_street.py')
cst = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cst)

SRC, OUT = 'assets/source/', 'assets/sprites/'


def skyline():
    im = Image.open(SRC + 'ENV_skyline_dawn_dusk.jpg').convert('RGB')
    for name, y0 in (('dusk', 42), ('night', 396)):
        band = im.crop((0, y0, 1344, y0 + 320)).resize((1216, 200), Image.LANCZOS).crop((0, 62, 1216, 200))
        band.save(OUT + 'env_skyline_%s.png' % name, optimize=True)


def sprites(mf):
    info = {}
    bar = np.array(Image.open(SRC + 'ENV_barricades_v2.jpg').convert('RGB'))
    boards = np.array(Image.open(SRC + 'ENV_notice_boards.jpg').convert('RGB'))
    jobs = [
        ('barricade_kdy', bar, (40, 90, 600, 380), 100, 30),
        ('barricade_kdy_dmg', bar, (660, 90, 1230, 400), 100, 30),
        ('barricade_rep', bar, (40, 470, 600, 760), 100, 30),
        ('barricade_rep2', bar, (660, 470, 1230, 760), 100, 30),
        ('board_info', boards, (40, 265, 420, 570), 84, 30),
        ('board_cork', boards, (435, 265, 815, 570), 84, 30),
        ('board_wanted', boards, (830, 265, 1215, 570), 84, 30),
    ]
    for name, rgb, (x0, y0, x1, y1), w, thr in jobs:
        im = cst.matte(rgb[y0:y1, x0:x1], thr)
        out = cst.resize(im, (w, max(1, int(round(im.height * w / im.width)))))
        out.save(OUT + 'env_%s.png' % name, optimize=True)
        info[name] = {'file': 'env_%s.png' % name, 'w': out.width, 'h': out.height}
    mf.setdefault('env', {})['batch7'] = info
    return info


if __name__ == '__main__':
    mf = json.load(open(OUT + 'manifest.json'))
    skyline()
    print(json.dumps(sprites(mf)))
    json.dump(mf, open(OUT + 'manifest.json', 'w'), indent=2)
