#!/usr/bin/env python3
"""Cuts the two air taxi flyby sprites from the 2 by 2 view sheet (top left faces lower left, top right faces lower right).

Run from the repo root after cut_env.py:  python3 .claude/art/cut_taxi.py
Writes assets/sprites/env_taxi_l.png and env_taxi_r.png (128 px wide) and the manifest key env.taxi_flyby.
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = 'assets/source/ENV_taxi_pad_views.jpg'
OUT = 'assets/sprites/'
W = 128


def cut(rgb, box):
    x0, y0, x1, y1 = box
    crop = rgb[y0:y1, x0:x1].astype(float)
    border = np.concatenate([crop[:4].reshape(-1, 3), crop[-4:].reshape(-1, 3), crop[:, :4].reshape(-1, 3), crop[:, -4:].reshape(-1, 3)])
    bg = np.median(border, 0)
    d = np.sqrt(((crop - bg) ** 2).sum(2))
    m = d > 26
    m = ndi.binary_closing(m, iterations=3)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    sizes = ndi.sum(m, lab, range(1, n + 1))
    keep = np.zeros(n + 1, bool)
    keep[1:] = sizes >= 0.02 * sizes.max()  # the taxi, its pilot and the holo sign
    m = keep[lab]
    soft = np.clip((d - 16) / 24.0, 0, 1)
    alpha = np.where(ndi.binary_dilation(m, iterations=2), np.maximum(soft, ndi.binary_erosion(m, iterations=1).astype(float)), 0)
    a3 = np.maximum(alpha, 1e-3)[..., None]
    fg = np.clip((crop - (1 - a3) * bg) / a3, 0, 255)
    fg = np.where(alpha[..., None] >= 0.98, crop, fg)
    im = Image.fromarray(np.dstack([fg.astype(np.uint8), (alpha * 255).astype(np.uint8)]), 'RGBA')
    ys, xs = np.nonzero(np.array(im)[..., 3] > 8)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    arr = np.array(im).astype(float)
    arr[..., :3] *= arr[..., 3:4] / 255.0
    pre = Image.fromarray(arr.astype(np.uint8), 'RGBA').resize((W, int(round(im.height * W / im.width))), Image.LANCZOS)
    a = np.array(pre).astype(float)
    al = a[..., 3:4]
    a[..., :3] = np.where(al > 0, a[..., :3] / np.maximum(al, 1) * 255.0, 0)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def main():
    rgb = np.array(Image.open(SRC).convert('RGB'))
    h, w, _ = rgb.shape
    left = cut(rgb, (0, 0, w // 2, h // 2))
    right = cut(rgb, (w // 2, 0, w, h // 2))
    left.save(OUT + 'env_taxi_l.png', optimize=True)
    right.save(OUT + 'env_taxi_r.png', optimize=True)
    mf = json.load(open(OUT + 'manifest.json'))
    mf.setdefault('env', {})['taxi_flyby'] = {'left': 'env_taxi_l.png', 'right': 'env_taxi_r.png', 'w': W, 'h': left.height}
    json.dump(mf, open(OUT + 'manifest.json', 'w'), indent=2)
    print(left.size, right.size)


if __name__ == '__main__':
    main()
