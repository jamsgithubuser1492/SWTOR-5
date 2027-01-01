#!/usr/bin/env python3
"""Cuts environment sheets (wall faces, door states, console frames, crate stack) into assets/sprites/.
Run from the repo root:  python3 .claude/art/cut_env.py
Sources live in assets/source/. Outputs are written at 2x the in game size and drawn at half size.
"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC, OUT = 'assets/source/', 'assets/sprites/'


def soft_matte(img, lo=14, hi=44):
    rgb = np.array(img.convert('RGB')).astype(float)
    border = np.concatenate([rgb[:6].reshape(-1, 3), rgb[-6:].reshape(-1, 3), rgb[:, :6].reshape(-1, 3), rgb[:, -6:].reshape(-1, 3)])
    bg = np.median(border, 0)
    d = np.sqrt(((rgb - bg) ** 2).sum(2))
    a = np.clip((d - lo) / (hi - lo), 0, 1)
    solid = ndi.binary_fill_holes(ndi.binary_closing(d > hi, iterations=2))
    a = np.where(solid, 1.0, a)
    out = np.dstack([rgb, a * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def premul_resize(im, size):
    a = np.array(im).astype(float)
    al = a[:, :, 3:4] / 255
    a[:, :, :3] *= al
    t = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').resize(size, Image.LANCZOS)
    b = np.array(t).astype(float)
    al2 = np.maximum(b[:, :, 3:4] / 255, 1e-6)
    b[:, :, :3] = np.clip(b[:, :, :3] / al2, 0, 255)
    return Image.fromarray(b.astype(np.uint8), 'RGBA')


def bbox(im, pad=0):
    a = np.array(im)[:, :, 3]
    ys, xs = np.where(a > 40)
    return (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + 1 + pad, im.width), min(ys.max() + 1 + pad, im.height))


manifest = {}

# ---- Wall: front faces and the top cap plate ----
wall = Image.open(SRC + 'ENV_003_wall_coruscant.jpg').convert('RGB')
# each face is a slice centered on a light (centers measured from the sheet); crop y 488..544 (lit panel and base)
FACES = [('plain_a', 122), ('plain_b', 164), ('plain_c', 308), ('locker', 360)]
strip = Image.new('RGB', (64 * len(FACES), 64))
for i, (_, cx) in enumerate(FACES):
    tile = wall.crop((cx - 24, 488, cx + 24, 544)).resize((64, 64), Image.LANCZOS)
    strip.paste(tile, (64 * i, 0))
strip.save(OUT + 'env_wall_faces.png')
# cap plate: sample the flat plate of the wide rim band (vertical band at x 200..232, y 440..470)
cap_patch = np.array(wall.crop((206, 405, 226, 430))).astype(float)
col = np.median(cap_patch.reshape(-1, 3), 0)
cap = np.tile(col.astype(np.uint8), (64, 64, 1))
Image.fromarray(cap, 'RGB').save(OUT + 'env_wall_cap.png')
manifest['wall'] = {'faces': len(FACES), 'tile': 64, 'capColor': '#%02x%02x%02x' % tuple(int(c) for c in col)}

# ---- Door: closed, opening, open ----
door = Image.open(SRC + 'ENV_004_door_coruscant.jpg')
W = door.width // 3
CW, CH = 64, 72
dsheet = Image.new('RGBA', (CW * 3, CH))
boxes = []
for i in range(3):
    fr = soft_matte(door.crop((i * W, 0, (i + 1) * W, door.height)))
    boxes.append(bbox(fr, 2))
u = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
# shared crop window so the three states line up exactly
for i in range(3):
    fr = soft_matte(door.crop((i * W, 0, (i + 1) * W, door.height))).crop(u)
    fr = premul_resize(fr, (CW, CH))
    dsheet.paste(fr, (CW * i, 0))
dsheet.save(OUT + 'env_door.png')
manifest['door'] = {'cw': CW, 'ch': CH, 'frames': 3}

# ---- Console: 4 frames ----
con = Image.open(SRC + 'ENV_044_prop_console.jpg')
W = con.width // 4
frames = [soft_matte(con.crop((i * W, 0, (i + 1) * W, con.height))) for i in range(4)]
boxes = [bbox(f, 2) for f in frames]
u = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
side = 128
csheet = Image.new('RGBA', (side * 4, side))
uw, uh = u[2] - u[0], u[3] - u[1]
sc = min(side / uw, side / uh)
for i, f in enumerate(frames):
    fr = f.crop(u)
    nw, nh = round(uw * sc), round(uh * sc)
    fr = premul_resize(fr, (nw, nh))
    csheet.paste(fr, (side * i + (side - nw) // 2, side - nh), fr)
csheet.save(OUT + 'env_console.png')
manifest['console'] = {'side': side, 'frames': 4}

# ---- Crate stack ----
cw, ch = 192, 128
for out_name, src_name in [('env_crate_stack.png', 'ENV_045_prop_crate_stack_v1.jpg'), ('env_crate_stack2.png', 'ENV_045_prop_crate_stack_v2.jpg')]:
    cr = soft_matte(Image.open(SRC + src_name))
    cr = cr.crop(bbox(cr, 2))
    sc = min(cw / cr.width, ch / cr.height)
    nw, nh = round(cr.width * sc), round(cr.height * sc)
    cr = premul_resize(cr, (nw, nh))
    canvas = Image.new('RGBA', (cw, ch))
    canvas.paste(cr, ((cw - nw) // 2, ch - nh), cr)
    canvas.save(OUT + out_name)
manifest['crate'] = {'w': cw, 'h': ch, 'variants': 2}

# ---- Air taxi (parked on the terminal landing mark) ----
tx = soft_matte(Image.open(SRC + 'ENV_046_prop_airtaxi1.jpg'))
tx = tx.crop(bbox(tx, 2))
th = 88
tw = round(tx.width * th / tx.height)
tx = premul_resize(tx, (tw, th))
tx.save(OUT + 'env_airtaxi.png')
manifest['airtaxi'] = {'w': tw, 'h': th}

# ---- Muted floor: same tiles with bevels, glow and colour pulled toward each tile's average ----
fl = np.array(Image.open(OUT + 'env_floor_coruscant.png').convert('RGB')).astype(float)
muted = fl.copy()
STRENGTH = [0.42, 0.42, 0.30, 0.38, 0.34, 0.30, 0.40, 0.34]  # detail kept per tile (glowing tiles are pulled hardest)
for i in range(8):
    t = fl[:, i * 64:(i + 1) * 64]
    mean = np.median(t.reshape(-1, 3), 0)
    o = mean + (t - mean) * STRENGTH[i]
    lum = o.mean(2, keepdims=True)
    o = lum + (o - lum) * 0.6  # drop saturation so blue glow stops popping
    muted[:, i * 64:(i + 1) * 64] = o
Image.fromarray(np.clip(muted, 0, 255).astype(np.uint8), 'RGB').save(OUT + 'env_floor_muted.png')
manifest['floor_muted'] = {'tile': 64, 'count': 8}

old = json.load(open(OUT + 'manifest.json'))
old['env'] = manifest
json.dump(old, open(OUT + 'manifest.json', 'w'), indent=1)
print(json.dumps(manifest))
