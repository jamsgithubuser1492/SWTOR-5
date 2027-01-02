# Art Pipeline: Sprite Sheets and the Asset List

Owner: James (orchestrator). Claude writes sprites into the game when James supplies art files.

## Files
| File | Purpose |
|---|---|
| `.claude/art/asset_list.csv` | The full list: 690 assets in 7 categories, built from the live game. Columns: Category, ID, Asset, Scope, Size, Frames, Priority, Status (Not started, In progress, Done), In code today, Used in |
| `.claude/art/build_asset_list.py` | Regenerates the CSV by reading `star-wars-rpg.jsx` (zones, props, NPC kinds, enemies, ships, items). Run `python3 .claude/art/build_asset_list.py` from the repo root after the game changes. Status values are reset by a rerun, so record progress before regenerating |
| `.claude/art/asset_list_prototype.csv` | The earlier Sundered Crown prototype list (343 assets). Kept for reference and as the source of generic UI, FX, audio and player rig rows |
| `assets/sprites/` | Where finished PNG sheets and JSON frame maps go |

The Google Sheet from the first pass covers only the prototype list. The CSV is now the source of truth.

Priorities: P0 current game (164), P1 combat update (351), P2 expansion (175). P0 means it appears in the first hour zones (spaceport, market, plaza, apartments, sky market, shadow town, penthouse) or is used six or more times.

## How handover works
1. James drops PNG files (and optional JSON) into `assets/sprites/` or sends them to Claude in chat.
2. Claude registers them (a sprite registry beside `WORLD_OBJECT_SPRITES`), swaps the matching SVG or CSS placeholder, keeps the SVG as a fallback if a file fails to load, and runs the tools in `CLAUDE.md` (`lint-art.js`, `validate-world.js --strict`, `zone-snapshot.js`) and looks at the snapshots at 1x.
3. Claude sets the asset's Status to Done in the CSV and the sheet, bumps `?v=` in `index.html`, and pushes.

## Format rules (aligned to STYLE_GUIDE.md and DESIGN_STANDARDS.md)
- 32 px tiles (the game already uses TILE = 32). Draw at native size, the game scales with nearest neighbor.
- Characters 32x48 with feet on the bottom row. Portraits 128x128. Battle sprites 128x160.
- 4 directions: down, up, left, right. Idle 4 frames, walk 8 frames.
- House style is "cel lit noir": flat three tone shapes, palette from the `ART` kit. Do NOT bake outlines, gradients, glows or drop shadows. The engine (`spriteFx`) adds the ink outline, the zone colored rim light and the contact shadow, so new art and old art are lit the same.
- Original designs only, generic species, no copied film ships, logos or named characters.
- Never rely on color alone for factions or states.
- Export transparent PNG, one sheet per asset, a row per direction, a column per frame. File names: `category_planet_name_state_dir_frame` for single frames, or `category_planet_name.png` plus `category_planet_name.json` for sheets. Example: `chr_player_base.png`.
- AI image tools do not output clean pixel grids. Use them for concepts, then clean up and snap to the grid in Aseprite or LibreSprite.

## Top 5 sprites to create first
Chosen from the live game because each proves a different pipeline path and is on screen constantly.

1. **Player character** (CHR_001, CHR_002, CHR_003): 32x48, 4 directions, idle 4 frames, walk 8 frames. Plain clothes traveler. Currently a 20x32 SVG that only faces left or right.
2. **Coruscant floor tiles** (ENV_001): 32x32, 8 variants, seamless. Used in 29 zones. Match the spaceport floor (`#242840`, alt `#2E3350`) and let the engine tint per zone.
3. **Coruscant wall autotile** (ENV_003): 47 piece set. Proves the autotile path on the darkest, most common surface (`#0D0E16`, `#181B2C`).
4. **Console prop** (`console`, 64x64, 2x2 tiles): the most used prop in the game with 49 placements, for example the Customs Terminal at spawn. One sprite plus a screen flicker loop.
5. **Republic guard NPC map sprite** (CHR_018): 32x48, idle 4, talk 4, walk 8 in 4 directions. Ten NPCs use this kind and Officer Vane greets you at the spaceport. Proves the NPC path and the shared character rig.

Note: the CSV prop rows have no fixed ID order guarantee after a rebuild. Match by asset name and size.

## Story note
The live game is a crime lord story on Coruscant, extended to Kuat and Bador. The earlier Sundered Crown prototype (Ferrowake and Verdanth as main worlds) is no longer the target. Ferrowake and Verdanth remain in the code as one zone stubs and as floor textures used on Bador.

## Camera angle and perspective rules
Confirmed in STYLE_GUIDE.md: ships and landing pads are plan view (top down). Light comes from the upper left. Inferred from the current code (PlayerSprite, prop art, tile renderer), so confirm on first delivery: characters and props are a front elevation, slightly high, standing on a top down tile grid.

| Asset type | View | Notes |
|---|---|---|
| Floor tiles | Flat top down texture | Seamless on all four edges, no perspective, no baked shadows |
| Walls | Front face with a thin top cap | Autotile set, joins must be clean at corners and ends |
| Characters and NPCs | Front elevation, slightly high | Feet on the bottom row of the tile. Down, up, left and right sheets. Mirror left and right only if the design is symmetric |
| Props and furniture | Front elevation, slightly high | Footprint in whole tiles (2 by 2 minimum for set pieces), own flat floor shadow |
| Ships on pads | Plan view, top down | Bow pointing anywhere, pad marking and soft floor shadow included |
| Ships in travel scenes | Side view | Full screen scenes only |
| Portraits | Bust, front or slight 3/4 | Face fills about 60 percent of the frame |
| Battle sprites | Side view, player faces right, enemies face left | Larger, same palette |
| Item icons | Flat front view | One clear silhouette |
| UI | Flat 2D | Nine slice where it scales |

Lighting on every asset: highlights on top and left edges, shade on bottom and right, so pieces placed side by side match.

## Instructions to give your image generator
Paste this block at the start of every request, then add the asset line from the CSV.

```
Star Wars style pixel art, original designs only, no copyrighted characters, ships or logos.
House style: cel lit noir. Flat hard edged shapes in three tones (highlight, base, shade).
Dark, muted, worn used future. One strong accent color per place only.
Light from the upper left. Chamfered angular forms, greebles and wear (scratches, grime, patches).
NO outlines, NO gradients, NO glow, NO blur, NO drop shadow, NO anti aliasing, NO text unless stated.
Transparent background. Crisp pixels on a strict grid at native size [WIDTHxHEIGHT].
View: [from the table above]. Frame layout: [rows for directions, columns for frames].
Palette: [zone accent], muted neutrals elsewhere. Coruscant exterior #8FA6FF.
Asset: [copy the Asset line from the CSV]
```

Tips for usable sheets:
1. Generate one sprite or one row at a time, not a whole sheet. Assemble in Aseprite or LibreSprite.
2. Generate large, then downscale with nearest neighbor and clean up by hand. Never scale with smoothing.
3. Lock the palette after the first accepted asset: save a .gpl from Aseprite and index every later asset to it. Colors should come from the game's ART kit (STYLE_GUIDE.md section 3).
4. Keep a front view character reference and feed it to the generator for every pose so the design stays consistent.
5. Check tiles by placing a 3x3 copy. Check characters at 1x beside the current player.
6. Keep the asset ID in every file name, for example `CHR_001_player_base_walk_down.png`, so Claude can match files to the list.
7. If a generator adds outlines, glow or gradients, remove them. The engine adds its own and doubling them looks wrong.


## Delivered and wired (2027-01-01)

Raw sheets live in `assets/source/`. `python3 .claude/art/cut_sheets.py` mattes and cuts them into `assets/sprites/` (atlases plus `manifest.json`). Character atlases are 12 columns by 4 rows (down, up, left, right). Player: 4 idle then 8 walk frames. Droids and guard: 4 idle, 2 talk, 6 walk. In code: `SPRITE_SHEETS`, `FLOOR_ART`, `FLOOR_SETS`, `npcSpriteSheet()` and `SpriteActor` in `star-wars-rpg.jsx`. Coruscant zones use the 8 tile floor strip, chosen by zone ambient in 4 by 4 tile blocks. Bump `ASSET_V` and the `?v=` in `index.html` when art files change.

## Environment sheets wired (2027-01-01, batch 2)

`python3 .claude/art/cut_env.py` cuts wall faces (4 lit panels), the rim plate colour, door states (closed, opening, open), console frames (4) and the crate stack into `assets/sprites/`. In code: `coruscantWall()` (Coruscant textured zones only: a wall with open ground to its south shows a lit face, the row above is the rim plate, deep wall masses are void), `DoorSprite` and `doorState()` (opens as the player approaches, locked doors stay closed), `EnvConsoleSprite` and `EnvCrateSprite` (used by `PropConsole` and `PropCrateStack` for every variant, switch off with `ART_PNG_PROPS`). The ENV_002 sheet was another floor variant, so it is parked in `assets/source/` unused. Snapshots must be written inside the repo (`--out .`) so image paths resolve.

## Batch 3 (2027-01-01)

Crate stack variant 2 (`env_crate_stack2.png`, chosen by variant name), the air taxi (`env_airtaxi.png`, parked on the terminal pad for the clean, official and worn variants) and the yellow AirTaxi droid sheet (`chr_droid_yellow`, used by NPC ids `at9` and `at11`). Re-run `cut_sheets.py` first and `cut_env.py` second, because the first rewrites `manifest.json`.

## Batch 4 (2027-01-01)

Mechanic, smuggler and broker NPC sheets have 5 rows (down, up, left, left again, right), so `cut_npc5.py` drops the duplicate and writes normal 12 by 4 atlases (run it after `cut_sheets.py`, which resets the manifest). NPC ids in `SPRITE_OVERRIDES` pick a sheet when the kind does not fit the person. Wall end posts and the lone pillar come from `ENV_003_wall_corners.jpg` (tone matched to the panels). The floor edge sheet was not usable, so contact shadows along walls are drawn in code (`floorContact`). Order to rebuild everything: `cut_sheets.py`, `cut_npc5.py`, `cut_env.py`.


## Batch 5 (civilians, floor decals, air taxi flyby)

Rebuild order from the repo root: `cut_sheets.py`, `cut_npc5.py`, `cut_env.py`, `cut_decals.py`, `cut_taxi.py`.

- Civilians (`chr_civ_f`, `chr_civ_m`, `chr_civ_a`): the source sheets are not on an even grid, so `cut_npc5.py` detects the real row and column bands and removes the painted ground shadow (the engine draws its own). The 7 generic NPCs and every NPC whose id starts with `ped_` pick a civilian sheet by id hash.
- Ambient pedestrians: `ped_<zone>_<n>` NPCs (kind generic, wander 3) in spaceport, market, plaza, commercial, apartments, sky_market, lower_sky_market, sky_customs and senate_district.
- Floor decals (`env_decals.png`): isometric pieces are rectified to plan view. `zoneDecals()` scatters them deterministically on Coruscant floors, with hazard bands in front of doors and pad arcs beside air taxis, off props, doors, ships and collectibles.
- Air taxi flyby (`env_taxi_l.png`, `env_taxi_r.png`): `TaxiFlyby` crosses the viewport in traffic, sky_high and neon_haze zones. The two lower views of the source sheet are unused.


## Batch 6 (street props, crime thugs, civilian variants)

Rebuild order from the repo root: `cut_sheets.py`, `cut_npc5.py`, `cut_env.py`, `cut_decals.py`, `cut_taxi.py`, `cut_street.py`.

- Civilian variants 2 (`chr_civ_f2`, `chr_civ_m2`, `chr_civ_a2`): cut with the banded cutter in `cut_npc5.py`. Civilians now pick from six sheets by id hash.
- Crime thugs (`chr_thug_h` human, `chr_thug_a` Weequay): the source has only six poses per variant, so `cut_street.py` builds a standard 12 by 4 atlas, mirroring the SE walk pose to make a left walk. Walk cycles are short (two poses). Used by kind `swoop_gang` and ids starting `thug_`.
- Street props (`env_street_*.png`): bench, planter, lamp, parked speeder, food cart, bin. Kinds `street_bench`, `street_planter`, `street_lamp` (variant `flip`), `street_speeder`, `street_cart`, `street_bin`, drawn by `EnvStreetSprite`. The second lamp from the sheet is unused because its baked light cone could not be cleanly separated, so the engine draws the glow. Placed in spaceport, market, plaza, commercial, apartments, lower_sky_market, senate_district and sky_customs.
- 9 `thug_` NPCs in shadow_town, heat_sink_slums, freight_hub, level_1313_subvault and undercity_outskirts.


## Batch 7 (skyline, barricades, notice boards, cantina owner)

Rebuild order from the repo root: `cut_sheets.py`, `cut_npc5.py`, `cut_env.py`, `cut_decals.py`, `cut_taxi.py`, `cut_street.py`, `cut_batch7.py`.

- Skyline (`env_skyline_dusk.png`, `env_skyline_night.png`): each band is squashed vertically to fit the 1216 by 138 window of the `skyline_vista` prop. The brass sill, repulsor lane and the tactical overlay are still drawn in code, and the overlay callouts were re-aimed at the new landmarks.
- Barricades: the front view sheet is used (`env_barricade_kdy`, `_kdy_dmg`, `_rep`, `_rep2`). Variant `scrap` gives the damaged KDY barricade, variant `stage` the second repulsor field. The isometric sheet is unused.
- Notice boards: `BOARD_PNG` maps variants wanted, warrants, prisoners, cellog to the red board, bulletin, clipboard, baylog to the cork board, analysis and faction to the blue board. Text heavy variants (departures, patrol, manifest, mfg_*) keep their code drawn boards so their text stays readable.
- Cantina owner (`chr_cantina`): used by forge_bartender, promenade_vendor and cantina_keep_mirra through SPRITE_OVERRIDES.
- New placements: `life_` objects (cork board in market, bounty board in the slums, warrant board in shadow town, shift display and a repulsor barricade in freight hub, a barricade in sky customs).


## Batch 8 (unique characters and KDY marine)

Rebuild order from the repo root: `cut_sheets.py`, `cut_npc5.py`, `cut_env.py`, `cut_decals.py`, `cut_taxi.py`, `cut_street.py`, `cut_batch7.py`, `cut_unique.py`.

- Unique characters (`chr_varek`, `chr_vael`, `chr_moira`): the sheets have only 4 frames per direction on a grey background, so `cut_unique.py` rebuilds them as standard 12 by 4 atlases (idle is frame 0, talk uses frames 0 and 2, walk is the 4 frame cycle in columns 6 to 9). Varek's source rows run down, left, right, up and are reordered. Grey sheets skip the painted shadow key, which would erase dark armor.
- KDY marine (`chr_marine`): used by every kind `kdy_security_marine` NPC. Human cantina owner (`chr_cantina_h`): forge_bartender. Alien cantina owner stays on promenade_vendor.
- Sprite overrides in `SPRITE_OVERRIDES`: varek_korr, commander_vael, baroness_moira_kuat.


## Batch 9 (named characters: Malis, Kaelen, Horace Vane, Reya, Malak)

Cut by `cut_unique.py` (four frame grey sheets rebuilt as 12 by 4 atlases). Malis rows run down, up, left, right. The other four run down, left, right, up and are reordered. Left and right were judged by eye from the sheets, so if a character looks backwards when walking, swap the two middle entries of its order list in `FOUR`.
- `black_sun_vigo` (Malis), `agent_kaelen_sis` and `kaelen_twi` (Kaelen), `horace_vane`, `reya_shadow`, `malak_shadow` use them through `SPRITE_OVERRIDES`.


## Batch 10 (Slick Marlo, Officer Vane, Jon)

Cut by `cut_unique.py` (chr_slickmarlo, chr_officervane, chr_jon), all with source rows down, left, right, up. `SPRITE_OVERRIDES`: marlo, marlo_sky, marlo_1100 use `slickmarlo` (no longer the generic broker); vane, vane_sky, vane_freight, vane_academy use `officervane`; jon_spaceport, jon_apartment, jon_penthouse use `jon`.
`ENV_003_wall_corners.jpg` is the same sheet already used for end posts and the pillar. `ENV_002_floor_edges_v2.jpg` is still too faint to read at 1x (pieces nearly the same tone as the background), so it stays parked in `assets/source/` and contact shadows remain drawn in code.

## Batch 11 (Captain Vaelen, Lady Kuat)

The two sheets sent (Moira Kuat teal gown, Commander Vael white uniform) are identical to the sources already cut as `chr_moira` and `chr_vael`. They now also cover `lady_kuat` (moira), `captain_vaelen` and `captain_vaelen_post` (vael) through `SPRITE_OVERRIDES`. Lady Kuat only appears once `vaelen_cleared` is set.
