# IG2 Terrain Palette – Overview

The terrain bitmap uses **palette numbers**, not colours. The colour in the palette is only what you see in the bitmap editor of the tool.

## 1. Palette in `ig2_palette.act`

Source: community colour table from the Steam Community thread "[IG2 Map Editor] How to load Terrainbitmap properly?"

| No. | RGB | Hex | Meaning | Status |
|---|---|---|---|---|
| 0 | 255, 255, 255 | #FFFFFF | grass light (observed) | please verify |
| 1 | 73, 173, 0 | #49AD00 | grass medium (observed) | please verify |
| 2 | 8, 81, 0 | #085100 | mountains (observed) | please verify |
| 3 | 169, 89, 25 | #A95919 | brown, beach/desert (observed) | not confirmed |
| 4 | 162, 154, 33 | #A29A21 | open | |
| 5 | 160, 25, 25 | #A01919 | open | |
| 6 | 108, 64, 25 | #6C4019 | open | |
| 7 | 110, 103, 92 | #6E675C | open | |
| 8 | 157, 160, 167 | #9DA0A7 | open | |
| 9 | 238, 187, 98 | #EEBB62 | open | |
| 10 | 112, 114, 159 | #70729F | open | |
| 11 | 104, 159, 123 | #689F7B | open | |
| 12 | 74, 81, 102 | #4A5166 | open | |
| 13 | 9, 116, 77 | #09744D | **water (lake, dark blue-green)** | **confirmed in editor** |
| 14–255 | 0, 0, 0 | – | not used | |

## 2. Colour names from the community (not palette entries)

The forum post also lists display colours for named terrains. They are **not** in the palette above, so they do not select a terrain by themselves.

| Name | Hex |
|---|---|
| Cliffs | #FF00FF |
| Water | #1111FF |
| Grass Light | #80FF80 |
| Grass Medium | #00C000 |
| Grass Dark | #008000 |
| Swamp | #00C0C0 |
| Sand desert | #FFFF00 |
| Wood | #9D7537 |
| Mineral desert | #494747 |
| Pebbles | #C1B7B7 |

## 3. What we know from tests

- Water is number 13 (confirmed in the editor).
- Numbers 0–3 showed light grass, medium grass, mountains and brown in an island test.
- A test with the ten colour names in palette numbers 0–9 showed only water in the editor. The palette numbers therefore matter, not the colour names.
- The probe `examples/probe_columns_ACTpalette.bmp` shows the textures of the palette numbers as columns. Use it to find the number for a texture.

## 4. Open questions

- Number for deep sea.
- Numbers for sand/desert, forest, swamp, rock and snow.
- Confirmation of numbers 0–3 in the editor.
