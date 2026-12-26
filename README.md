# IG2 Terrain Bitmap Generator

Turn a map image (real map, AI-generated map, satellite image) into a 256×256 terrain bitmap that can be imported into the **Industry Giant 2 Map Editor** (`Terrain → Load Terrainbitmap`).

Status: working. Water (palette number 13) is confirmed in the editor. Land numbers were checked visually and still need your confirmation in the editor (see the table below).

## Quick start

```
pip install pillow numpy
python ig2_terrain_gui.py
```

1. Choose an image (PNG, JPG, BMP).
2. Adjust the blue threshold until the water in the preview looks right. The blue colour in the preview is only a visual check, it is not written to the file.
3. Check the palette number for each terrain type.
4. Save as BMP, then in the editor: `File → New → 256×256`, then `Terrain → Load Terrainbitmap`.

Requirements: Python 3.9+, Pillow, NumPy. `tkinter` comes with the python.org Windows installer.

## How the format works

- The file must be an **8-bit indexed BMP** (256 colours max, no compression).
- IG2 reads the **palette number** of each pixel. The colour is not used for the terrain type.
- `ig2_palette.act` is the palette from the community colour table (Steam forum). It has 14 used entries (0–13).
- The terrain → number mapping is stored in `ig2_terrain_config.json` next to the script.

## Palette numbers

| No. | Terrain | Status |
|---|---|---|
| 13 | Water (lake, dark blue-green) | **confirmed in editor** |
| 0 | Grass light | observed in test, please verify |
| 1 | Grass medium | observed in test, please verify |
| 2 | Mountains | observed in test, please verify |
| 3 | Brown (beach / desert) | observed in test, not confirmed |

Deep sea has not been found yet. Everything that is not confirmed should be checked in the editor.

Full overview: `docs/palette_overview.md`

## Known pitfalls (found during testing)

1. **Palette index, not colour.** The first version wrote the file with an adaptive palette. The palette order was random, so water ended up at an arbitrary index and came out brown in the editor.
2. **The colour list in the old README was wrong for the editor.** The hex codes (e.g. `#1111FF` for water) are display colours from a forum post. They are not palette entries of the editor's terrain table.
3. **Only 14 palette entries are used.** A terrain bitmap can therefore show at most these terrains. Other textures must be painted in the editor.
4. **Non-256 sizes stretch.** The editor distorts images that are not exactly 256×256. The tool always outputs 256×256.
5. **Grey probe files look like "everything is green".** Palette entries that the editor does not know fall back to grass. Use `examples/probe_columns_ACTpalette.bmp` with the real palette, not a grey test palette.
6. **Black dots for cities are read as land.** Black pixels (used as city markers) are classified as light grass. Extract city positions before generating the terrain.
7. **Photos and busy AI maps** often have brown or green mountains. The grey rule misses them. Check the percentages under the preview.

## Limits

- Maximum 256×256. Larger terrain bitmaps are not imported.
- Cities, roads and industries cannot be placed through the bitmap.
- Colour rules are heuristics, not real terrain classification.

## Examples (`examples/`)

- `insel_test_ACTpalette.bmp`: island with water, beach, grass and mountains. Good first test.
- `terrain_test_ACTpalette.bmp`: ten zones using palette numbers 0–9.
- `probe_columns_ACTpalette.bmp`: all 256 numbers as columns. Use it to read which texture belongs to which number.
- `europa_staedte_256.png`: sharpened Europe map with black dots for 23 cities (approximate positions).

## Research notes

This tool was developed with AI-assisted research. The palette and the water number were found by comparing community files, test imports and screenshots in the editor. Things marked "confirmed" were tested in the editor; the rest are informed guesses.

## Files

- `ig2_terrain_gui.py` – GUI and generator
- `ig2_palette.act` – IG2 palette (must stay next to the script)
- `docs/palette_overview.md` – what is known about the palette numbers
- `CHANGELOG.md` – version history
- `examples/` – test files and examples

## Credits

- Palette colour table: community members in the Steam Community thread "[IG2 Map Editor] How to load Terrainbitmap properly?"
- Original terrain generator idea: VolkanSah/ig2-terrain-generator
