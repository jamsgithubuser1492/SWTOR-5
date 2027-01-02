#!/usr/bin/env python3
"""Cuts the raw generated sheets in assets/source/ into game ready transparent atlases in assets/sprites/.

Run from the repo root:  python3 .claude/art/cut_sheets.py

Character sheets: 12 columns by 4 rows (rows: down, up, left, right). The background is removed with a
color distance matte, every frame is cut from its own cell, feet are kept on a shared baseline, and all
frames are resampled to one cell size (CELL_H tall) so the game can index them with simple math.
Floor sheet: 8 tiles side by side, darkened to sit in the noir palette and exported as 64x64 tiles.
Writes assets/sprites/manifest.json with the cell sizes the game reads.
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = 'assets/source/'
OUT = 'assets/sprites/'
COLS, ROWS = 12, 4
CELL_H = 96  # 2x of the 32x48 design size, drawn at half size in game for a crisp look
SHEETS = {
    'chr_player':       'CHR_001_player_sheet.jpg',
    'chr_droid_dark':   'CHR_016_npc_droid.jpg',
    'chr_droid_orange': 'CHR_017_npc_droid.jpg',
    'chr_guard':        'CHR_018_npc_republic_guard.jpg',
    'chr_droid_yellow': 'CHR_airtaxi_droid_yellow.jpg',
    'chr_civ_f':        'CHR_civilian_female_v2.jpg',
    'chr_civ_m':        'CHR_civilian_male_v2.jpg',
    'chr_civ_a':        'CHR_civilian_alien_v2.jpg',
}


def matte(rgb):
    """Return float alpha (0..1) and label image for the sprite components."""
    h, w, _ = rgb.shape
    f = rgb.astype(float)
    border = np.concatenate([f[:6].reshape(-1, 3), f[-6:].reshape(-1, 3), f[:, :6].reshape(-1, 3), f[:, -6:].reshape(-1, 3)])
    bg = np.median(border, 0)
    d = np.sqrt(((f - bg) ** 2).sum(2))
    m = d > 20
    m = ndi.binary_closing(m, iterations=2)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    sizes = ndi.sum(m, lab, range(1, n + 1))
    keep = np.zeros(n + 1, bool)
    for i, s in enumerate(sizes):
        keep[i + 1] = s >= 120
    m = keep[lab]
    lab = np.where(m, lab, 0)
    inner = ndi.binary_erosion(m, iterations=1)
    soft = np.clip((d - 10) / 18.0, 0, 1)
    alpha = np.maximum(soft * ndi.binary_dilation(m, iterations=1), inner.astype(float))
    alpha = np.where(ndi.binary_dilation(m, iterations=1), alpha, 0)
    return alpha, lab


def cut_character(name, fn):
    im = Image.open(SRC + fn).convert('RGB')
    rgb = np.array(im)
    H, W, _ = rgb.shape
    alpha, lab = matte(rgb)
    pw, ph = W / COLS, H / ROWS
    # assign each component to a cell by its centroid
    cells = {}
    for i in range(1, lab.max() + 1):
        ys, xs = np.nonzero(lab == i)
        if len(xs) == 0:
            continue
        c, r = int(xs.mean() // pw), int(ys.mean() // ph)
        cells.setdefault((r, c), []).append(i)
    boxes = {}
    for (r, c), ids in cells.items():
        mask = np.isin(lab, ids)
        ys, xs = np.nonzero(mask)
        boxes[(r, c)] = (xs.min(), ys.min(), xs.max(), ys.max(), mask)
    max_h = max(b[3] - b[1] + 1 for b in boxes.values())
    Hs = max_h + 8
    row_bottom = {r: max(b[3] for (rr, cc), b in boxes.items() if rr == r) for r in range(ROWS)}
    s = CELL_H / Hs
    CW = int(round(pw * s / 2)) * 2
    atlas = Image.new('RGBA', (CW * COLS, CELL_H * ROWS), (0, 0, 0, 0))
    for (r, c), (x0, y0, x1, y1, mask) in boxes.items():
        a = np.where(mask, alpha, 0)
        rgba = np.dstack([rgb, (a * 255).astype(np.uint8)])
        # window: one cell wide around the cell center, Hs tall with feet at the row baseline
        cx0 = int(round(c * pw))
        cx1 = int(round((c + 1) * pw))
        bottom = row_bottom[r] + 4
        top = bottom - Hs
        win = np.zeros((Hs, cx1 - cx0, 4), np.uint8)
        sy0, sy1 = max(top, 0), min(bottom, H)
        win[sy0 - top:sy1 - top] = rgba[sy0:sy1, cx0:cx1]
        pil = Image.fromarray(win, 'RGBA')
        # premultiply to avoid dark fringes when resampling
        arr = np.array(pil).astype(float)
        arr[..., :3] *= arr[..., 3:4] / 255.0
        pre = Image.fromarray(arr.astype(np.uint8), 'RGBA').resize((CW, CELL_H), Image.LANCZOS)
        a2 = np.array(pre).astype(float)
        al = a2[..., 3:4]
        a2[..., :3] = np.where(al > 0, a2[..., :3] / np.maximum(al, 1) * 255.0, 0)
        a2 = np.clip(a2, 0, 255).astype(np.uint8)
        atlas.paste(Image.fromarray(a2, 'RGBA'), (c * CW, r * CELL_H))
    atlas.save(OUT + name + '.png', optimize=True)
    print(name, 'cell', CW, 'x', CELL_H, 'atlas', atlas.size)
    return {'file': name + '.png', 'cellW': CW, 'cellH': CELL_H, 'cols': COLS, 'rows': ROWS}


def cut_floor():
    im = Image.open(SRC + 'ENV_001_floor_coruscant.jpg').convert('RGB')
    W, H = im.size
    n = 8
    tw = W // n
    tiles = []
    for i in range(n):
        t = im.crop((i * tw, 0, (i + 1) * tw, H)).resize((64, 64), Image.LANCZOS)
        a = np.array(t).astype(float)
        lum = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]).mean()
        k = min(1.0, 62.0 / max(lum, 1))
        a = np.clip(a * k, 0, 255)
        # pull toward the game's cool blue so every tile sits in one palette
        a[..., 2] = np.clip(a[..., 2] * 1.06 + 4, 0, 255)
        tiles.append(Image.fromarray(a.astype(np.uint8)))
    strip = Image.new('RGB', (64 * n, 64))
    for i, t in enumerate(tiles):
        strip.paste(t, (i * 64, 0))
    strip.save(OUT + 'env_floor_coruscant.png', optimize=True)
    print('floor strip', strip.size)
    return {'file': 'env_floor_coruscant.png', 'tile': 64, 'count': n}


if __name__ == '__main__':
    manifest = {'characters': {}, 'floors': {}}
    for name, fn in SHEETS.items():
        manifest['characters'][name] = cut_character(name, fn)
    manifest['floors']['coruscant'] = cut_floor()
    json.dump(manifest, open(OUT + 'manifest.json', 'w'), indent=2)
    print('manifest written')
