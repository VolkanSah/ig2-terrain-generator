# Changelog

## 1.1.0 – GUI and palette fix

- New GUI (`ig2_terrain_gui.py`): choose image, adjust water threshold, set palette numbers, live preview, save BMP.
- Palette numbers can be changed per terrain and are saved in `ig2_terrain_config.json`.
- Preview shows detected water in blue as a visual check (not written to the file).
- New "Palette numbers" tab with all 256 entries and their meaning.
- Output uses the IG2 community palette (`ig2_palette.act`) instead of an adaptive palette.
- Water set to palette number 13 (confirmed in the editor).
- Default numbers for grass, mountains and brown set from test results (please verify).
- Added examples: island test, ten-zone test, column probe, Europe map with city markers.
- Documentation rewritten: known pitfalls, what is confirmed, what is not.

## 1.0.0 – first version (`ig2_terrain_generator.py`)

- Command-line script, converts an image to a 256×256 BMP.
- Problem: adaptive palette, so palette numbers were random. Water came out brown in the editor.
- Problem: README colour table did not match editor palette numbers.
