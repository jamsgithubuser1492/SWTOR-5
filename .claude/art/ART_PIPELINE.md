# Art Pipeline: Sprite Sheets and the Asset List

Owner: James (orchestrator). Claude writes sprites into the game when James supplies art files.

## Files
| File | Purpose |
|---|---|
| `.claude/art/asset_list.csv` | The full list: 343 assets in 7 categories (Environment, Characters, Ships, Weapons and Gear, UI and Menus, FX and Animation, Audio), each with priority and Status (Not started, In progress, Done) |
| `.claude/art/build_csv.py` | Generates the CSV. Edit it, then run `python3 .claude/art/build_csv.py` from the repo root |
| `assets/sprites/` | Where finished PNG sheets and JSON frame maps go |
| Google Sheet | Same list with a full art direction column and live counts: https://claude.ai/artifact/12FJumaWeC8JniionehoBr |

Priorities: P0 current game (122), P1 combat update (174), P2 expansion (47).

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
Chosen because each proves a different pipeline path and is on screen constantly.

1. **Player character** (CHR_001, CHR_002, CHR_003): 32x48, 4 directions, idle 4 frames, walk 8 frames. Plain clothes traveler: tan tunic, dark vest, trousers, boots, short brown hair. On screen every second, and the engine currently draws it from SVG only facing left or right.
2. **Coruscant durasteel deck plate floor** (ENV_003): 32x32, 4 variants that tile with no visible seam. Proves floor tiling and covers the most common surface of the starting spaceport area. Check the spaceport zone first and match its real floor look.
3. **Coruscant landing pad** (ENV_016): 64x64 (2x2 tiles), 8 frame chasing ring light loop. The player arrives here every game and it is the first set piece a new player sees.
4. **Jedi Archivist map sprite** (CHR_014): 32x48, idle 4, talk 4, walk 8 in 4 directions. Human woman in layered temple robes with a hood, belt and a lightsaber hilt. Proves the NPC path and the shared character rig.
5. **Crown shard 1** (GER_041): pale blue white crystal in a broken archive case. Sizes 32x32 (world), 64x64 (icon), 128x128 (large view), idle glow 6 frames. Proves the prop and item path and is the centre of the story.

## Known mismatch: list versus live game
The asset list was designed around an earlier prototype (the Sundered Crown mystery on Coruscant, Ferrowake and Verdanth). CLAUDE.md describes the live game as a crime lord story that starts in `shadow_town` on Coruscant, with Kuat and Bador as later worlds, a syndicate, Conquest mode and 27 plus zones. Before any of the top 5 is drawn, James decides one of:
1. Keep the Crown story as a new storyline and keep the list as is.
2. Re-target the list to the live game: its zones, its NPC kinds (see the list in CLAUDE.md) and its three tiers (sky, mid levels, undercity). The Characters, Environment and Gear tabs would be regenerated from the zone data.
Items that hold either way: the player character, 4 direction rig, floor and wall autotiles, generic props, UI, FX, audio and the format rules in this document.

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
