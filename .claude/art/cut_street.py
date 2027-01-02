#!/usr/bin/env python3
"""Cuts the street life props and the crime thug sheet.

Run from the repo root after cut_npc5.py:  python3 .claude/art/cut_street.py

Props (ENV_street_life_props.jpg): bench, planter, two lamp posts, landspeeder, food cart, trash bin, each trimmed to its own
PNG (env_street_<name>.png) at the pixel size it is drawn in the game. The baked lamp light cones are dropped (the engine adds a glow).
Thugs (CHR_crime_thug.jpg): six poses per variant (human, Weequay). They are laid out as a normal 12 by 4 atlas so SpriteActor
needs no change: rows down, up, left, right, with mirrored poses filling the directions the sheet does not draw.
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = 'assets/source/'
OUT = 'assets/sprites/'

# name, box in the 1344x756 sheet, output height px, threshold
PROPS = [
    ('bench', (90, 70, 460, 390), None, 64, 34),
    ('planter', (560, 40, 780, 390), 64, None, 34),
    ('lamp_b', (1130, 40, 1250, 390), 72, None, 115),
    ('speeder', (70, 385, 620, 700), None, 104, 34),
    ('cart', (680, 370, 1000, 710), None, 68, 34),
    ('bin', (1060, 440, 1270, 710), 56, None, 34),
]


def matte(crop, thr, bg=None, keep_frac=0.02, shadow=False):
    crop = crop.astype(float)
    if bg is None:
        border = np.concatenate([crop[:3].reshape(-1, 3), crop[-3:].reshape(-1, 3), crop[:, :3].reshape(-1, 3), crop[:, -3:].reshape(-1, 3)])
        bg = np.median(border, 0)
    d = np.sqrt(((crop - bg) ** 2).sum(2))
    m = d > thr
    if shadow:  # painted ground shadow: a mid grey, low saturation patch around the feet (lowest 18 percent of the figure)
        ys0 = np.nonzero(m.any(1))[0]
        lo = ys0.min() + 0.80 * (ys0.max() - ys0.min())
        lum = crop.mean(2)
        sat = crop.max(2) - crop.min(2)
        rr = np.arange(m.shape[0])[:, None] > lo
        m = m & ~(rr & (sat < 22) & (lum > 95) & (lum < 172))
    m = ndi.binary_opening(m, iterations=1)
    m = ndi.binary_closing(m, iterations=3)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    if n == 0:
        raise SystemExit('empty matte')
    sizes = ndi.sum(m, lab, range(1, n + 1))
    keep = np.zeros(n + 1, bool)
    keep[1:] = sizes >= keep_frac * sizes.max()
    m = keep[lab]
    soft = np.clip((d - thr * 0.6) / (thr * 0.9), 0, 1)
    alpha = np.where(ndi.binary_dilation(m, iterations=2), np.maximum(soft, ndi.binary_erosion(m, iterations=1).astype(float)), 0)
    a3 = np.maximum(alpha, 1e-3)[..., None]
    fg = np.clip((crop - (1 - a3) * bg) / a3, 0, 255)
    fg = np.where(alpha[..., None] >= 0.98, crop, fg)
    im = Image.fromarray(np.dstack([fg.astype(np.uint8), (alpha * 255).astype(np.uint8)]), 'RGBA')
    a = np.array(im)[..., 3]
    ys, xs = np.nonzero(a > 8)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def resize(im, size):
    arr = np.array(im).astype(float)
    arr[..., :3] *= arr[..., 3:4] / 255.0
    pre = Image.fromarray(arr.astype(np.uint8), 'RGBA').resize(size, Image.LANCZOS)
    a = np.array(pre).astype(float)
    al = a[..., 3:4]
    a[..., :3] = np.where(al > 0, a[..., :3] / np.maximum(al, 1) * 255.0, 0)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def cut_props(mf):
    rgb = np.array(Image.open(SRC + 'ENV_street_life_props.jpg').convert('RGB'))
    info = {}
    for name, (x0, y0, x1, y1), h, w, thr in PROPS:
        im = matte(rgb[y0:y1, x0:x1], thr)
        if h:
            size = (max(1, int(round(im.width * h / im.height))), h)
        else:
            size = (w, max(1, int(round(im.height * w / im.width))))
        out = resize(im, size)
        out.save(OUT + 'env_street_%s.png' % name, optimize=True)
        info[name] = {'file': 'env_street_%s.png' % name, 'w': out.width, 'h': out.height}
    mf.setdefault('env', {})['street'] = info
    return info


def cut_thugs(mf):
    rgb = np.array(Image.open(SRC + 'CHR_crime_thug.jpg').convert('RGB'))
    bg = np.array([178.0, 178.0, 178.0])
    rows = [(70, 362), (430, 716)]
    xs = [(40, 245), (252, 457), (465, 670), (678, 882), (888, 1092), (1100, 1310)]
    names = ['chr_thug_h', 'chr_thug_a']
    for r, (ya, yb) in enumerate(rows):
        poses = []
        for xa, xb in xs:
            poses.append(matte(rgb[ya:yb, xa:xb], 62, bg=bg, shadow=True))
        H = max(p.height for p in poses)
        scale = 88.0 / H  # tall enough to read as a big man next to a 96 px tall civilian cell
        poses = [resize(p, (max(1, int(round(p.width * scale))), max(1, int(round(p.height * scale))))) for p in poses]
        cw = max(p.width for p in poses) + 6
        ch = 96
        f = poses
        fm = lambda i: f[i].transpose(Image.FLIP_LEFT_RIGHT)
        # frames: 0 SW stand, 1 SE stand, 2 SE walk, 3 NE back stand, 4 NW back walk, 5 NW back walk (left)
        seqs = {
            0: (f[1], [f[0], f[1], f[1], f[0], f[2], f[1]], [f[1], f[2], f[1], f[2], f[1], f[2]]),
            1: (f[3], [f[3], f[3]], [f[3], f[5], f[3], f[5], f[3], f[5]]),
            2: (f[0], [f[0], f[0]], [f[0], fm(2), f[0], fm(2), f[0], fm(2)]),
            3: (f[1], [f[1], f[1]], [f[1], f[2], f[1], f[2], f[1], f[2]]),
        }
        atlas = Image.new('RGBA', (cw * 12, ch * 4), (0, 0, 0, 0))
        for row, (idle, talk, walk) in seqs.items():
            cells = [idle] * 4 + (talk + talk)[:2] + walk
            for c, p in enumerate(cells):
                atlas.alpha_composite(p, (c * cw + (cw - p.width) // 2, row * ch + ch - 4 - p.height))
        atlas.save(OUT + names[r] + '.png', optimize=True)
        mf['characters'][names[r]] = {'file': names[r] + '.png', 'cellW': cw, 'cellH': ch, 'cols': 12, 'rows': 4}
    return {n: mf['characters'][n]['cellW'] for n in names}


if __name__ == '__main__':
    mf = json.load(open(OUT + 'manifest.json'))
    print(json.dumps(cut_props(mf)))
    print(cut_thugs(mf))
    json.dump(mf, open(OUT + 'manifest.json', 'w'), indent=2)
