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
