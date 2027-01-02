#!/usr/bin/env python3
"""Cuts the floor decal sheet into one transparent atlas (assets/sprites/env_decals.png).

Run from the repo root AFTER cut_env.py:  python3 .claude/art/cut_decals.py

The sheet has a flat light grey background. The lane lines, hazard band, grate, arrow, ring arc and cable were drawn in
2:1 isometric projection, so they are rectified back to plan view to sit flat on the top down floor. The organic pieces
(scorch, puddle, oil, crack) are already plan view. The hatch cover is an ellipse and is stretched back to a circle.
Each decal is trimmed, fitted to MAXD pixels on its longest side, and shelf packed. Rects go in the manifest under "decals".
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = 'assets/source/ENV_floor_decals.jpg'
OUT = 'assets/sprites/'
MAXD = 96

# name, (x0, y0, x1, y1) search box in the 1344x756 sheet, mode
ITEMS = [
    ('lane_line',   (20, 30, 330, 210), 'iso'),
    ('lane_corner', (340, 60, 670, 190), 'iso'),
    ('hazard_band', (690, 30, 990, 220), 'iso'),
    ('drain_grate', (1030, 30, 1334, 220), 'iso'),
    ('scorch',      (20, 270, 330, 480), 'flat'),
    ('puddle',      (350, 290, 650, 460), 'flat'),
    ('oil_stain',   (690, 290, 990, 460), 'flat'),
    ('crack',       (1030, 290, 1334, 480), 'flat'),
    ('arrow',       (40, 540, 330, 720), 'iso'),
    ('landing_arc', (350, 520, 660, 730), 'iso'),
    ('hatch',       (700, 530, 990, 730), 'round'),
    ('cable',       (1020, 530, 1334, 730), 'iso'),
]


def matte(rgb, box):
    x0, y0, x1, y1 = box
    crop = rgb[y0:y1, x0:x1].astype(float)
    bg = np.array([208.0, 212.0, 215.0])
    d = np.sqrt(((crop - bg) ** 2).sum(2))
    m = d > 16
    m = ndi.binary_closing(m, iterations=2)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    if n == 0:
        raise SystemExit('empty matte for box %s' % (box,))
    sizes = ndi.sum(m, lab, range(1, n + 1))
    # keep the big pieces (the scorch and oil have small flecks that belong to the decal)
    keep = np.zeros(n + 1, bool)
    keep[1:] = sizes >= max(40, 0.01 * sizes.max())
    m = keep[lab]
    soft = np.clip((d - 14) / 30.0, 0, 1)
    dil = ndi.binary_dilation(m, iterations=2)
    alpha = np.where(dil, np.maximum(soft, ndi.binary_erosion(m, iterations=1).astype(float)), 0)
    # remove the grey background colour from soft edge pixels so no pale halo is left around the decal
    a3 = np.maximum(alpha, 1e-3)[..., None]
    fg = np.clip((crop - (1 - a3) * bg) / a3, 0, 255)
    fg = np.where(alpha[..., None] >= 0.98, crop, fg)
    rgba = np.dstack([fg.astype(np.uint8), (alpha * 255).astype(np.uint8)])
    return Image.fromarray(rgba, 'RGBA')


def trim(im):
    a = np.array(im)[..., 3]
    ys, xs = np.nonzero(a > 8)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def rectify_iso(im):
    """Screen (x, y) = 2(u + v), v - u. Resample the plan view (u, v) so that lines along the 2:1 diagonals become axis aligned."""
    w, h = im.size
    corners = [(0, 0), (w, 0), (0, h), (w, h)]
    uv = [((x / 2 - y) / 2, (x / 2 + y) / 2) for x, y in corners]
    us, vs = [c[0] for c in uv], [c[1] for c in uv]
    u0, v0 = min(us), min(vs)
    s = 2.236  # source pixels along one plan unit
    W, H = int(round((max(us) - u0) * s)), int(round((max(vs) - v0) * s))
    # output pixel (X, Y) -> plan (u, v) = (u0 + X / s, v0 + Y / s) -> source (2(u + v), v - u)
    # PIL affine wants the source coords as a, b, c, d, e, f: x = aX + bY + c, y = dX + eY + f
    a, b = 2.0 / s, 2.0 / s
    c = 2 * (u0 + v0)
    d, e = -1.0 / s, 1.0 / s
    f = v0 - u0
    pre = np.array(im).astype(float)
    pre[..., :3] *= pre[..., 3:4] / 255.0
    chans = [Image.fromarray(np.clip(pre[..., i], 0, 255).astype(np.uint8)).transform((W, H), Image.AFFINE, (a, b, c, d, e, f), Image.BICUBIC) for i in range(4)]
    arr = np.dstack([np.array(ch).astype(float) for ch in chans])
    al = arr[..., 3:4]
    arr[..., :3] = np.where(al > 0, arr[..., :3] / np.maximum(al, 1) * 255.0, 0)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')


def main():
    rgb = np.array(Image.open(SRC).convert('RGB'))
    pieces = {}
    for name, box, mode in ITEMS:
        im = matte(rgb, box)
        if name in ('scorch', 'crack'):  # keep only the dark burn and crack lines, drop the pale dust around them
            arr = np.array(im).astype(float)
            lum = arr[..., :3].mean(2)
            arr[..., 3] *= np.clip((160 - lum) / 45.0, 0, 1)
            im = Image.fromarray(arr.astype(np.uint8), 'RGBA')
        im = trim(im)
        if mode == 'iso':
            im = trim(rectify_iso(im))
        elif mode == 'round':
            w, h = im.size
            im = im.resize((w, int(round(w * 1.0))), Image.LANCZOS)  # ellipse to circle
        scale = MAXD / max(im.size)
        if scale < 1:
            im = im.resize((max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))), Image.LANCZOS)
        pieces[name] = im
    # shelf packing, width 384 with 2 px padding
    AW = 384
    x = y = rowh = 0
    rects = {}
    for name, im in pieces.items():
        if x + im.width + 2 > AW:
            x, y, rowh = 0, y + rowh + 2, 0
        rects[name] = {'x': x, 'y': y, 'w': im.width, 'h': im.height}
        x += im.width + 2
        rowh = max(rowh, im.height)
    AH = y + rowh + 2
    atlas = Image.new('RGBA', (AW, AH), (0, 0, 0, 0))
    for name, im in pieces.items():
        r = rects[name]
        atlas.paste(im, (r['x'], r['y']))
    atlas.save(OUT + 'env_decals.png', optimize=True)
    mf = json.load(open(OUT + 'manifest.json'))
    mf.setdefault('env', {})['decals'] = {'file': 'env_decals.png', 'w': AW, 'h': AH, 'rects': rects}
    json.dump(mf, open(OUT + 'manifest.json', 'w'), indent=2)
    print(AW, AH, json.dumps({k: (v['w'], v['h']) for k, v in rects.items()}))


if __name__ == '__main__':
    main()
