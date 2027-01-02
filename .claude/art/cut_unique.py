#!/usr/bin/env python3
"""Cuts the unique character sheets that have only 4 frames per direction on a grey background, plus the extra 12 column sheets.

Run from the repo root after cut_npc5.py:  python3 .claude/art/cut_unique.py

Four frame sheets (Varek Korr, Commander Vael, Baroness Moira Kuat) are rebuilt as standard 12 by 4 atlases (rows down, up, left, right):
columns 0 to 3 idle (frame 0), 4 and 5 talk, 6 to 9 the walk cycle. Varek's sheet rows are down, left, right, up and are reordered.
The 12 column sheets (KDY marine, human cantina owner) go through the banded cutter in cut_npc5.py.
"""
import importlib.util
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

c5 = load('cut_npc5', '.claude/art/cut_npc5.py')
cs = c5.cs

# name, file, source row order to atlas rows (down, up, left, right), matte threshold
FOUR = {
    'chr_varek': ('CHR_varek_korr.jpg', [0, 3, 1, 2], 16),
    'chr_vael': ('CHR_commander_vael.jpg', [0, 1, 2, 3], 11),
    'chr_moira': ('CHR_baroness_moira.jpg', [0, 1, 2, 3], 11),
    'chr_malis': ('CHR_malis.jpg', [0, 1, 2, 3], 13),
    'chr_kaelen': ('CHR_kaelen_ghost.jpg', [0, 3, 1, 2], 13),
    'chr_horace': ('CHR_horace_vane.jpg', [0, 3, 1, 2], 13),
    'chr_reya': ('CHR_reya_slicer.jpg', [0, 3, 1, 2], 13),
    'chr_malak': ('CHR_malak_pit_boss.jpg', [0, 3, 1, 2], 13),
    'chr_slickmarlo': ('CHR_slick_marlo.jpg', [0, 3, 1, 2], 13),
    'chr_officervane': ('CHR_officer_vane.jpg', [0, 3, 1, 2], 13),
    'chr_jon': ('CHR_jon.jpg', [0, 3, 1, 2], 13),
}
TWELVE = {
    'chr_marine': ('CHR_kdy_marine.jpg', 4, [0, 1, 2, 3]),
    'chr_cantina_h': ('CHR_cantina_owner_human.jpg', 4, [0, 1, 2, 3]),
}


def cut_four(name, fn, order, thr):
    rgb = np.array(Image.open(cs.SRC + fn).convert('RGB'))
    H, W, _ = rgb.shape
    alpha, lab = c5.matte_no_shadow(rgb, thr, key_shadow=False)
    solid = lab > 0
    dil = ndi.binary_dilation(solid, iterations=3)
    rows = c5.bands(dil.sum(1), 4)
    cols = c5.bands(dil.sum(0), 4)
    assert len(rows) == 4 and len(cols) == 4, (name, len(rows), len(cols))
    rc = [(a + b) / 2 for a, b in rows]
    cc = [(a + b) / 2 for a, b in cols]
    boxes = {}
    for i in range(1, lab.max() + 1):
        ys, xs = np.nonzero(lab == i)
        r = int(np.argmin([abs(ys.mean() - v) for v in rc]))
        c = int(np.argmin([abs(xs.mean() - v) for v in cc]))
        boxes.setdefault((r, c), []).append(i)
    info = {}
    for k, ids in boxes.items():
        ys, xs = np.nonzero(np.isin(lab, ids))
        info[k] = (xs.min(), ys.min(), xs.max(), ys.max(), ids)
    max_h = max(b[3] - b[1] + 1 for b in info.values())
    max_w = max(b[2] - b[0] + 1 for b in info.values())
    Hs = max_h + 8
    s = cs.CELL_H / Hs
    CW = int(round((max_w + 16) * s / 2)) * 2
    Ws = int(round(CW / s))
    frames = {}
    for (r, c), (x0, y0, x1, y1, ids) in info.items():
        mask = np.isin(lab, ids)
        a = np.where(mask, alpha, 0)
        rgba = np.dstack([rgb, (a * 255).astype(np.uint8)])
        cx = (x0 + x1) // 2
        bottom = y1 + 5
        top, left = bottom - Hs, cx - Ws // 2
        win = np.zeros((Hs, Ws, 4), np.uint8)
        sy0, sy1 = max(top, 0), min(bottom, H)
        sx0, sx1 = max(left, 0), min(left + Ws, W)
        win[sy0 - top:sy1 - top, sx0 - left:sx1 - left] = rgba[sy0:sy1, sx0:sx1]
        arr = win.astype(float)
        arr[..., :3] *= arr[..., 3:4] / 255.0
        pre = Image.fromarray(arr.astype(np.uint8), 'RGBA').resize((CW, cs.CELL_H), Image.LANCZOS)
        a2 = np.array(pre).astype(float)
        al = a2[..., 3:4]
        a2[..., :3] = np.where(al > 0, a2[..., :3] / np.maximum(al, 1) * 255.0, 0)
        frames[(r, c)] = Image.fromarray(np.clip(a2, 0, 255).astype(np.uint8), 'RGBA')
    atlas = Image.new('RGBA', (CW * 12, cs.CELL_H * 4), (0, 0, 0, 0))
    for out_row, src_row in enumerate(order):
        f = [frames[(src_row, c)] for c in range(4)]
        cells = [f[0]] * 4 + [f[0], f[2]] + f + [f[0], f[1]]
        for c, im in enumerate(cells):
            atlas.alpha_composite(im, (c * CW, out_row * cs.CELL_H))
    atlas.save(cs.OUT + name + '.png', optimize=True)
    return {'file': name + '.png', 'cellW': CW, 'cellH': cs.CELL_H, 'cols': 12, 'rows': 4}


if __name__ == '__main__':
    mf = json.load(open(cs.OUT + 'manifest.json'))
    for name, (fn, nrows, keep) in TWELVE.items():
        mf['characters'][name] = c5.cut_banded(name, fn, nrows, keep)
    for name, (fn, order, thr) in FOUR.items():
        mf['characters'][name] = cut_four(name, fn, order, thr)
    json.dump(mf, open(cs.OUT + 'manifest.json', 'w'), indent=2)
    print(json.dumps({k: mf['characters'][k]['cellW'] for k in list(FOUR) + list(TWELVE)}))
