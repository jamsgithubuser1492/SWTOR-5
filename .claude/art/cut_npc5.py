#!/usr/bin/env python3
"""Cuts NPC sheets whose frames are NOT on an even grid, into the 12 by 4 atlases the game reads.

Run from the repo root:  python3 .claude/art/cut_npc5.py   (after cut_sheets.py, which resets the manifest)

Frames are located by detecting the real row and column bands, so uneven margins do not misalign the cut.
Baked ground shadows (a darker copy of the navy background) are removed, because the engine draws its own.
Five row sheets (down, up, left, left again, right) have the duplicate row dropped.
"""
import importlib.util
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

spec = importlib.util.spec_from_file_location('cut_sheets', '.claude/art/cut_sheets.py')
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

# name: (file, number of rows in the sheet, rows to keep in order)
SHEETS = {
    'chr_mechanic': ('CHR_014_npc_mechanic.jpg', 5, [0, 1, 2, 4]),
    'chr_smuggler': ('CHR_smuggler_npc.jpg', 5, [0, 1, 2, 4]),
    'chr_broker': ('CHR_broker_npc.jpg', 5, [0, 1, 2, 4]),
    'chr_civ_f': ('CHR_civilian_female_v2.jpg', 4, [0, 1, 2, 3]),
    'chr_civ_m': ('CHR_civilian_male_v2.jpg', 4, [0, 1, 2, 3]),
    'chr_civ_a': ('CHR_civilian_alien_v2.jpg', 4, [0, 1, 2, 3]),
    'chr_civ_f2': ('CHR_civilian_female_v3.jpg', 4, [0, 1, 2, 3]),
    'chr_civ_m2': ('CHR_civilian_male_v3.jpg', 4, [0, 1, 2, 3]),
    'chr_civ_a2': ('CHR_civilian_alien_v3.jpg', 4, [0, 1, 2, 3]),
    'chr_cantina': ('CHR_cantina_owner_v2.jpg', 4, [0, 1, 2, 3]),
}
COLS = 12


def matte_no_shadow(rgb, thr=20, key_shadow=True):
    f = rgb.astype(float)
    border = np.concatenate([f[:6].reshape(-1, 3), f[-6:].reshape(-1, 3), f[:, :6].reshape(-1, 3), f[:, -6:].reshape(-1, 3)])
    bg = np.median(border, 0)
    d = np.sqrt(((f - bg) ** 2).sum(2))
    t = (f @ bg) / (bg @ bg)
    resid = np.sqrt(((f - t[..., None] * bg) ** 2).sum(2))
    shadow = ((t < 0.93) & (resid < 7)) if key_shadow else np.zeros(t.shape, bool)  # the same navy, just darker (grey sheets have no baked shadow)
    m = (d > thr) & ~shadow
    m = ndi.binary_opening(m, iterations=1)
    m = ndi.binary_closing(m, iterations=2)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    sizes = ndi.sum(m, lab, range(1, n + 1))
    keep = np.zeros(n + 1, bool)
    keep[1:] = sizes >= 150
    m = keep[lab]
    lab = np.where(m, lab, 0)
    inner = ndi.binary_erosion(m, iterations=1)
    soft = np.clip((d - 10) / 18.0, 0, 1)
    dil = ndi.binary_dilation(m, iterations=1)
    alpha = np.where(dil, np.maximum(soft, inner.astype(float)), 0)
    return alpha, lab


def bands(mask_1d, want):
    """Split a 1D occupancy profile into `want` runs, merging across the smallest gaps when there are too many."""
    on = mask_1d > 0
    runs, s = [], None
    for i, v in enumerate(on):
        if v and s is None:
            s = i
        if not v and s is not None:
            runs.append([s, i - 1]); s = None
    if s is not None:
        runs.append([s, len(on) - 1])
    while len(runs) < want:  # two neighbours touched (arms out), so split the widest run in the middle
        k = int(np.argmax([b - a for a, b in runs]))
        mid = (runs[k][0] + runs[k][1]) // 2
        runs[k:k + 1] = [[runs[k][0], mid - 1], [mid + 1, runs[k][1]]]
    while len(runs) > want:
        gaps = [runs[i + 1][0] - runs[i][1] for i in range(len(runs) - 1)]
        k = int(np.argmin(gaps))
        runs[k][1] = runs[k + 1][1]
        del runs[k + 1]
    return runs


def cut_banded(name, fn, nrows, keep_rows):
    im = Image.open(cs.SRC + fn).convert('RGB')
    rgb = np.array(im)
    H, W, _ = rgb.shape
    alpha, lab = matte_no_shadow(rgb)
    solid = lab > 0
    rows = bands(ndi.binary_dilation(solid, iterations=3).sum(1), nrows)
    cols = bands(ndi.binary_dilation(solid, iterations=3).sum(0), COLS)
    assert len(rows) == nrows and len(cols) == COLS, (name, len(rows), len(cols))
    rc = [(a + b) / 2 for a, b in rows]
    cc = [(a + b) / 2 for a, b in cols]
    pitch = float(np.median(np.diff(cc)))
    cells = {}
    for i in range(1, lab.max() + 1):
        ys, xs = np.nonzero(lab == i)
        r = int(np.argmin([abs(ys.mean() - v) for v in rc]))
        c = int(np.argmin([abs(xs.mean() - v) for v in cc]))
        cells.setdefault((r, c), []).append(i)
    boxes = {}
    for (r, c), ids in cells.items():
        mask = np.isin(lab, ids)
        ys, xs = np.nonzero(mask)
        boxes[(r, c)] = (xs.min(), ys.min(), xs.max(), ys.max(), mask)
    max_h = max(b[3] - b[1] + 1 for b in boxes.values())
    Hs = max_h + 8
    s = cs.CELL_H / Hs
    CW = int(round(pitch * s / 2)) * 2
    row_bottom = {r: max(b[3] for (rr, cc_), b in boxes.items() if rr == r) for r in range(nrows)}
    atlas = Image.new('RGBA', (CW * COLS, cs.CELL_H * len(keep_rows)), (0, 0, 0, 0))
    for (r, c), (x0, y0, x1, y1, mask) in boxes.items():
        if r not in keep_rows:
            continue
        a = np.where(mask, alpha, 0)
        rgba = np.dstack([rgb, (a * 255).astype(np.uint8)])
        half = pitch / 2
        cx0, cx1 = int(round(cc[c] - half)), int(round(cc[c] + half))
        bottom = row_bottom[r] + 4
        top = bottom - Hs
        win = np.zeros((Hs, cx1 - cx0, 4), np.uint8)
        sy0, sy1 = max(top, 0), min(bottom, H)
        xa, xb = max(cx0, 0), min(cx1, W)
        win[sy0 - top:sy1 - top, xa - cx0:xb - cx0] = rgba[sy0:sy1, xa:xb]
        arr = np.array(Image.fromarray(win, 'RGBA')).astype(float)
        arr[..., :3] *= arr[..., 3:4] / 255.0
        pre = Image.fromarray(arr.astype(np.uint8), 'RGBA').resize((CW, cs.CELL_H), Image.LANCZOS)
        a2 = np.array(pre).astype(float)
        al = a2[..., 3:4]
        a2[..., :3] = np.where(al > 0, a2[..., :3] / np.maximum(al, 1) * 255.0, 0)
        atlas.paste(Image.fromarray(np.clip(a2, 0, 255).astype(np.uint8), 'RGBA'), (c * CW, keep_rows.index(r) * cs.CELL_H))
    atlas.save(cs.OUT + name + '.png', optimize=True)
    return {'file': name + '.png', 'cellW': CW, 'cellH': cs.CELL_H, 'cols': COLS, 'rows': len(keep_rows)}


if __name__ == '__main__':
    mf = json.load(open(cs.OUT + 'manifest.json'))
    for name, (fn, nrows, keep) in SHEETS.items():
        mf['characters'][name] = cut_banded(name, fn, nrows, keep)
    json.dump(mf, open(cs.OUT + 'manifest.json', 'w'), indent=2)
    print(json.dumps({k: (v['cellW'], v['cellH']) for k, v in mf['characters'].items()}))
