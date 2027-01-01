#!/usr/bin/env python3
"""Cuts the 5 row NPC sheets (mechanic, smuggler, broker) into the same 12 by 4 atlases the game already reads.

Run from the repo root:  python3 .claude/art/cut_npc5.py
These sheets have 5 rows: down, up, left, left again (a duplicate), right. The duplicate row is dropped so the
atlas rows are down, up, left, right like every other character atlas. Uses the matte and cell logic of cut_sheets.py.
"""
import importlib.util
import json
from PIL import Image

spec = importlib.util.spec_from_file_location('cut_sheets', '.claude/art/cut_sheets.py')
cs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cs)

SHEETS5 = {
    'chr_mechanic': 'CHR_014_npc_mechanic.jpg',
    'chr_smuggler': 'CHR_smuggler_npc.jpg',
    'chr_broker': 'CHR_broker_npc.jpg',
}
KEEP_ROWS = [0, 1, 2, 4]  # down, up, left, right

mf = json.load(open(cs.OUT + 'manifest.json'))
for name, fn in SHEETS5.items():
    cs.ROWS = 5
    info = cs.cut_character(name, fn)
    atlas = Image.open(cs.OUT + name + '.png')
    cw, ch = info['cellW'], info['cellH']
    out = Image.new('RGBA', (cw * cs.COLS, ch * 4), (0, 0, 0, 0))
    for new_r, old_r in enumerate(KEEP_ROWS):
        out.paste(atlas.crop((0, old_r * ch, cw * cs.COLS, (old_r + 1) * ch)), (0, new_r * ch))
    out.save(cs.OUT + name + '.png', optimize=True)
    info['rows'] = 4
    mf['characters'][name] = info
json.dump(mf, open(cs.OUT + 'manifest.json', 'w'), indent=2)
print(json.dumps({k: (v['cellW'], v['cellH']) for k, v in mf['characters'].items()}))
