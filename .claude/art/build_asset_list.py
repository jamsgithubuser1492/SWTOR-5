#!/usr/bin/env python3
"""Builds .claude/art/asset_list.csv from the live game source, so the list stays in sync.

Run from the repo root:  python3 .claude/art/build_asset_list.py

Reads star-wars-rpg.jsx for zones, props, NPC portrait kinds, enemy profiles, ships and items.
Generic rows (UI, FX, audio, player rig) come from asset_list_prototype.csv with the
prototype only story rows removed.
"""
import csv, re, json, collections

SRC = open('star-wars-rpg.jsx', encoding='utf8').read()
P0, P1, P2 = 'P0 Current game', 'P1 Combat update', 'P2 Expansion'
NS = 'Not started'
H = ['Category', 'ID', 'Asset', 'Scope', 'Size', 'Frames', 'Priority', 'Status', 'In code today', 'Used in']
rows = []
counters = collections.Counter()


def add(cat, prefix, asset, scope, size, frames, pri, code, used=''):
    counters[prefix] += 1
    rows.append([cat, f'{prefix}_{counters[prefix]:03d}', asset, scope, size, frames, pri, NS, code, used])


def block(start_marker, end='\n};'):
    a = SRC.index(start_marker)
    return SRC[a:SRC.index(end, a)]


# ---------------- zones ----------------
pl = [(m.start(), m.group(1)) for m in re.finditer(r"^    id: '(\w+)', name: '[^']*', travelCost", SRC, re.M)]
zh = [(m.start(), m.group(2), m.group(3)) for m in re.finditer(r"^      (\w+): \{\n        id: '(\w+)', name: '([^']*)'", SRC, re.M)]


def planet_of(pos):
    p = None
    for st, n in pl:
        if st < pos:
            p = n
    return p


zones = []
for i, (st, zid, name) in enumerate(zh):
    en = zh[i + 1][0] if i + 1 < len(zh) else len(SRC)
    ch = SRC[st:en]
    g = lambda r: (re.search(r, ch) or [None, None])[1]
    zones.append(dict(
        planet=planet_of(st), id=zid, name=name, tex=g(r"textureId: '(\w+)'"), amb=g(r"ambient: '(\w+)'"),
        props=collections.Counter(re.findall(r"propArt: '(\w+)'", ch)),
        npcs=re.findall(r"\{ id: '(\w+)', x: \d+, y: \d+, kind: '(\w+)', label: '([^']*)'", ch),
        decor=re.findall(r"'(\w+)'", ' '.join(re.findall(r"decor: \[([^\]]*)\]", ch)))))

FIRST_HOUR = {'spaceport', 'market', 'sky_market', 'shadow_town', 'penthouse', 'plaza', 'apartments'}
MAIN = {k: planet for planet in ['coruscant'] for k in []}


def zone_scope(zs):
    planets = sorted({z['planet'] for z in zs})
    return ', '.join(p.capitalize() for p in planets)


# ---------------- ENVIRONMENT ----------------
tex = collections.OrderedDict()
for z in zones:
    tex.setdefault(z['tex'], []).append(z['id'])
TEXNAME = {'coruscant': 'Coruscant city metal and stone', 'ferrowake': 'Ferrowake industrial and Bador forge',
           'verdanth': 'Verdanth ruin and cavern', 'kuati': 'Kuati noble alabaster and gold'}
for t, zs in tex.items():
    pri = P0 if t == 'coruscant' else P1
    nm = TEXNAME.get(t, t)
    sc = 'Coruscant' if t == 'coruscant' else 'Kuat and Bador' if t in ('ferrowake', 'kuati', 'verdanth') else t
    used = ', '.join(zs[:6]) + (f' and {len(zs) - 6} more' if len(zs) > 6 else '')
    add('Environment', 'ENV', f'Floor tiles, {nm}', sc, '32x32', '8 variants, seamless', pri, 'CSS placeholder', used)
    add('Environment', 'ENV', f'Floor edge shadow and trim pieces, {nm}', sc, '32x32', '8 pieces', pri, 'Not built', used)
    add('Environment', 'ENV', f'Wall autotile, {nm}', sc, '32x32', '47 tile set', pri, 'CSS placeholder', used)
    add('Environment', 'ENV', f'Door tile states, {nm}', sc, '32x32 to 32x48', 'closed, opening, open', pri, 'CSS placeholder', used)
for tt, sz, fr, note in [('ship_hull', '32x32', 'autotile 16', 'Solid footprint under ship sprites'),
                         ('ship_ramp', '32x32', '4 pieces', 'Ship boarding ramp'),
                         ('lava', '32x32', '8 frames', 'Slag and lava hazard'),
                         ('water', '32x32', '8 frames, 16 edge pieces', 'Water and coolant')]:
    add('Environment', 'ENV', f'Special tile type, {tt}', 'All', sz, fr, P1, 'CSS placeholder', note)
# decor
decor = sorted({d for z in zones for d in z['decor']})
for d in decor:
    add('Environment', 'ENV', f'Floor decor, {d.replace("_", " ")}', 'All', '32x32', '4 variants', P1, 'SVG placeholder (26px legacy icon)',
        'Scattered by hash on floor tiles')
# props
pd = re.findall(r"^\s+(\w+):\s*\{ w: (\d+), h: (\d+)(.*?)\}", block('const PROP_DEFS = {'), re.M)
use = collections.defaultdict(lambda: collections.Counter())
where = collections.defaultdict(set)
for z in zones:
    for k, v in z['props'].items():
        use[k][z['id']] += v
        where[k].add(z['id'])
for k, w, h, extra in sorted(pd, key=lambda r: (-sum(use[r[0]].values()), r[0])):
    w, h = int(w), int(h)
    total = sum(use[k].values())
    zs = sorted(where[k])
    bd = 'backdrop' in extra
    if FIRST_HOUR & set(zs) or total >= 6:
        pri = P0
    elif len(zs) >= 2:
        pri = P1
    else:
        pri = P2
    planets = sorted({next(z['planet'] for z in zones if z['id'] == x) for x in zs})
    used = ', '.join(zs[:5]) + (f' and {len(zs) - 5} more' if len(zs) > 5 else '')
    add('Environment', 'ENV', f'{"Backdrop" if bd else "Prop"}, {k.replace("_", " ")}', ', '.join(p.capitalize() for p in planets),
        f'{w * 32}x{h * 32} ({w}x{h} tiles)', '1 sprite' + (', tileable or layered' if bd else ', add idle frames where lit or moving'),
        pri, 'SVG set piece', f'{total} placements in {used}')
# ambient
ambs = collections.Counter(z['amb'] for z in zones)
for a in sorted(set(ambs) | {'basalt_mist', 'datastream', 'lounge', 'neon_haze', 'steam', 'traffic', 'warzone'}):
    add('FX and Animation', 'FX', f'Ambient layer, {a.replace("_", " ")}', 'All', 'full screen overlay or 8x8 particles',
        '6 to 12 frames looping', P0 if ambs[a] >= 5 else P1, 'CSS placeholder', f'{ambs.get(a, 0)} zones')

# ---------------- CHARACTERS ----------------
# player rig from the prototype list, rows CHR_001 to CHR_013
proto = list(csv.DictReader(open('.claude/art/asset_list_prototype.csv', encoding='utf8')))
for r in proto:
    if r['Category'] == 'Characters' and int(r['ID'][4:]) <= 13:
        add('Characters', 'CHR', r['Asset'], 'Player', r['Size'], r['Frames'], r['Priority'],
            'SVG placeholder (PlayerSprite 20x32)' if r['ID'] in ('CHR_001', 'CHR_002') else r['In code today'], 'Player')
# NPC kinds
a = SRC.index('function NpcPortrait')
b = SRC.index('\nfunction ', a + 10)
kinds = sorted(set(re.findall(r"kind === '(\w+)'", SRC[a:b])))
nk = collections.defaultdict(list)
for z in zones:
    for i, k, l in z['npcs']:
        nk[k].append((z['id'], l))
for k in sorted(kinds, key=lambda x: (-len(nk[x]), x)):
    n = len(nk[k])
    names = ', '.join(sorted({l for _, l in nk[k]})[:3])
    pri = P0 if n >= 3 or any(zid in FIRST_HOUR for zid, _ in nk[k]) else P1 if n >= 1 else P2
    add('Characters', 'CHR', f'NPC map sprite, {k.replace("_", " ")}', 'All', '32x48', 'idle 4, talk 4, walk 8 x 4 dirs',
        pri, 'SVG placeholder', f'{n} NPCs' + (f': {names}' if names else ', unused so far'))
    add('Characters', 'CHR', f'NPC portrait, {k.replace("_", " ")}', 'All', '128x128', '4 expressions', pri, 'SVG placeholder', names)
# enemies
ai = block('const AI_COMBAT_PROFILES = {', '\n};')
enemies = re.findall(r"^  (\w+):\s*\{ aggression.*?name:'([^']*)'", ai, re.M)
for k, nm in enemies:
    boss = any(x in k for x in ('boss', 'varek', 'warden', 'krax', 'gharza', 'overseer', 'vaelen', 'krennis', 'unit_8x', 'jon_vane'))
    add('Characters', 'CHR', f'Enemy, {nm}', 'All', '48x64 tactical and 96x128 duel' if not boss else '64x96 tactical and 128x192 duel',
        'idle 4, attack 6, hurt 3, down 6', P1, 'SVG placeholder (EnemySprite)' if k in SRC[SRC.index('function EnemySprite'):SRC.index('function EnemySprite') + 90000] else 'Not built',
        k)
# conquest units
for u, nm in [('inf', 'Enforcer Infantry'), ('gam', 'Gamorrean Bruiser'), ('snp', 'Covert Marksman'), ('med', 'Field Medic'),
              ('spc', 'Speeder Cavalry'), ('drd', 'Combat Droid'), ('tnk', 'Assault Tank'), ('wlk', 'Scout Walker')]:
    add('Characters', 'CHR', f'Conquest unit, {nm}', 'Conquest', '32x32 board and 24x24 glyph', 'idle 4, attack 4, down 4', P1, 'SVG placeholder (CQUnitGlyph)', u)

# ---------------- SHIPS ----------------
for k, w, h in re.findall(r"^\s+(\w+):\s*\{ w: (\d+),\s*h: (\d+) \}", block('const SHIP_DEFS = {'), re.M):
    add('Ships', 'SHP', f'Ship, {k.replace("_", " ")}', 'Coruscant and Kuat', f'{int(w) * 32}x{int(h) * 32} ({w}x{h} tiles)',
        '1 plan view sprite, engine glow 4 frames', P0 if k in ('free_horizon', 'republic_shuttle') else P1, 'SVG set piece (ShipSprite)',
        'plan view, see STYLE_GUIDE section 7')
for nm, sz, fr, pri, code in [
    ('Shuttle cinematic, ring to Bador and back', '512x288', '5 second cutscene, about 30 frames', P1, 'SVG and CSS'),
    ('Airlock cinematic, HQ doors', '512x288', 'in 12, out 12 frames', P1, 'SVG and CSS'),
    ('Hyperspace travel overlay', 'full screen', '8 frames looping', P0, 'CSS placeholder'),
    ('Starfield parallax', '512x512', '3 layers tileable', P0, 'SVG placeholder'),
    ('Speeder pursuit, player speeder and obstacles', '48x32', 'speeder 4, obstacles 8 types', P1, 'SVG placeholder'),
    ('Sky lane evasion, speeder and lane hazards', '48x32', 'speeder 4, hazards 6 types', P1, 'SVG placeholder'),
    ('Airtaxi and traffic speeders for skylanes', '24x12', '6 types x 3 colors', P0, 'SVG placeholder')]:
    add('Ships', 'SHP', nm, 'All', sz, fr, pri, code, '')

# ---------------- ITEMS ----------------
blk = block('const ITEMS = {')
its = re.findall(r"id:'([\w]+)',\s*name:'([^']*)',\s*type:'(\w+)',\s*iconKind:'(\w+)'", blk)
groups = collections.defaultdict(list)
for i, n, t, k in its:
    groups[t].append((i, n, k))
for t in ['weapon', 'gear', 'consumable', 'tool', 'artifact', 'contraband', 'supply']:
    for i, n, k in groups[t]:
        add('Weapons and Gear', 'GER', f'Item icon, {n}', 'All', '32x32 icon, 64x64 detail', '1 sprite' + (', glow 4 frames' if t == 'artifact' else ''),
            P1 if t in ('weapon', 'gear') else P2, f'Generic "{k}" icon', f'{t}, id {i}')
qk = collections.defaultdict(list)
for i, n, k in groups['quest']:
    qk[k].append(n)
for k, ns in qk.items():
    add('Weapons and Gear', 'GER', f'Quest item icon family, {k} ({len(ns)} items)', 'All', '32x32', f'{min(len(ns), 8)} variants + color swaps', P0, f'Generic "{k}" icon',
        ', '.join(ns[:4]) + ' and more')
for nm, sz, fr, pri in [('Credit chip and stack', '32x32', '2 sprites', P0), ('Loot container and dead drop', '32x32', '4 types x 6 frames', P1),
                        ('Item rarity and quest frames', '32x32', '5 frames', P1), ('Equipped item overlays on player (belt, vest, armor)', '32x48', 'all body frames', P2)]:
    add('Weapons and Gear', 'GER', nm, 'All', sz, fr, pri, 'Not built', '')

# ---------------- UI ----------------
mg = [('Sabacc', 'SabaccOverlay'), ('Contraband market', 'ContrabandMarketOverlay'), ('Interrogation matrix', 'InterrogationMatrixOverlay'),
      ('Droid arena', 'DroidArenaOverlay'), ('Arms bench', 'ArmsBenchOverlay'), ('Protection shakedown', 'ProtectionShakedownOverlay'),
      ('Sky lane evasion', 'SkyLaneEvasionOverlay'), ('Signal siphon', 'SignalSiphonOverlay'), ('Terminal slicing', 'TerminalSlicingOverlay'),
      ('Speeder pursuit', 'SpeederPursuitOverlay'), ('Valve override', 'ValveOverrideOverlay'), ('Tactical grid combat', 'TacticalGridCombatOverlay'),
      ('Syndicate management', 'SyndicateManagementOverlay'), ('Penthouse design console', 'PenthouseDesignOverlay'),
      ('Coruscant Conquest', 'CoruscantConquestOverlay'), ('Vendor', 'VendorOverlay'), ('Dialogue', 'DialogueOverlay'), ('Shuttle destinations', 'ShuttleOverlay')]
for nm, comp in mg:
    add('UI and Menus', 'UI', f'Overlay skin, {nm}', 'All', '1024x576', 'frame, buttons, icons', P0 if comp in ('DialogueOverlay', 'VendorOverlay', 'TacticalGridCombatOverlay') else P1, 'CSS placeholder', comp)
for r in proto:
    if r['Category'] == 'UI and Menus':
        add('UI and Menus', 'UI', r['Asset'], r['Scope'], r['Size'], r['Frames'], r['Priority'], r['In code today'], 'generic')
bld = ['Black Market Relay', 'Slicing Hub', 'Syndicate Casino', 'Spice Refinery', 'Syndicate Exchange Tower', 'Safehouse Network', 'Power Sub-Station', 'Fusion Reactor',
       'Enforcer Barracks', 'Motor Pool', 'Droid Foundry', 'War College', 'Command Center', 'War Rally Point', 'Weapons Armory', 'Reinforced Bunker',
       'Auto Turret Nest', 'Shield Generator', 'Field Medical Bay', 'Intelligence Hub', 'Orbital Battery']
for bnm in bld:
    add('UI and Menus', 'UI', f'Conquest building icon, {bnm}', 'Conquest', '48x48 icon and 32x32 board', '1 sprite, 4 frame idle', P1, 'SVG placeholder', 'CQ.BUILDINGS')
for i in range(16):
    pass
add('UI and Menus', 'UI', 'Conquest sector illustrations (CQScene themes)', 'Conquest', '256x144', '16 scenes', P2, 'SVG placeholder (CQScene)', '16 sector themes')
add('UI and Menus', 'UI', 'Conquest map (layered Coruscant cross section, pennants, lanes)', 'Conquest', '1024x576', '1 map, lane 8 frames', P1, 'SVG placeholder (CQMap)', '')
add('UI and Menus', 'UI', 'Faction emblems (CSF, Black Sun, Exchange, KDY, KEF, Syndicate)', 'All', '32x32', '6 emblems', P0, 'CSS placeholder', '')

# ---------------- FX (generic from prototype, minus planet specific and Crown) ----------------
skip_fx = {f'FX_{i:03d}' for i in range(1, 13)} | {'FX_045'}
for r in proto:
    if r['Category'] == 'FX and Animation' and r['ID'] not in skip_fx:
        add('FX and Animation', 'FX', r['Asset'], r['Scope'], r['Size'], r['Frames'], r['Priority'], r['In code today'], 'generic')
add('FX and Animation', 'FX', 'Thermal signature meter and heat warnings (Bador)', 'Bador', '96x16', '4 states', P1, 'CSS placeholder', 'thermal_index')
add('FX and Animation', 'FX', 'Conquest attack lanes, orbital strike and unit effects', 'Conquest', '64x64', '8 frames each', P1, 'SVG and CSS', '')

# ---------------- AUDIO ----------------
skip_aud = {'AUD_002', 'AUD_003', 'AUD_004', 'AUD_011'}
for r in proto:
    if r['Category'] == 'Audio' and r['ID'] not in skip_aud:
        add('Audio', 'AUD', r['Asset'], r['Scope'], r['Size'], r['Frames'], r['Priority'], r['In code today'], 'generic')
for nm in ['Coruscant sky and mid levels', 'Coruscant undercity', 'Syndicate penthouse', 'Senatorial lounges', 'Kuat orbit ring', 'Bador surface and war zones', 'Deep caverns and Zora IV', 'Conquest strategy map']:
    add('Audio', 'AUD', f'Music, {nm}', 'All', '2 to 4 min loop', '1 track', P0 if nm in ('Coruscant undercity', 'Coruscant sky and mid levels') else P1, 'Not built', '')

order = ['Environment', 'Characters', 'Ships', 'Weapons and Gear', 'UI and Menus', 'FX and Animation', 'Audio']
rows.sort(key=lambda r: order.index(r[0]))
with open('.claude/art/asset_list.csv', 'w', newline='', encoding='utf8') as f:
    w = csv.writer(f)
    w.writerow(H)
    w.writerows(rows)
c = collections.Counter(r[0] for r in rows)
print(len(rows), dict(c), collections.Counter(r[6] for r in rows))
