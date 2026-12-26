# IG2 Terrainbitmap Generator + Europa Map

Erzeugt aus einem Kartenbild eine 256×256-BMP für den Terrainimport im Industry Giant 2 Map Editor.

## Start

```
pip install pillow numpy
python ig2_terrain_gui.py
```

- Bild wählen (PNG, JPG, BMP)
- Wasser-Schwelle einstellen (Vorschau zeigt erkanntes Wasser blau, nur zur Kontrolle)
- Palettenindex je Terrain einstellen
- Als BMP speichern

## Wie das Format funktioniert

- Die BMP ist 8-Bit-indiziert. IG2 liest die **Palettennummer** pro Pixel, nicht die Farbe.
- Die Palette steht in `ig2_palette.act` (Community-Farbtabelle aus dem Steam-Thread). Belegt sind die Einträge 0 bis 13.
- Die Zuordnung Terrain → Nummer steht in der GUI und in `ig2_terrain_config.json`.

## Bestätigte und offene Zuordnungen

| Nummer | Terrain | Status |
|---|---|---|
| 13 | Wasser (See) | im Editor-Test bestätigt |
| 1 | Gras mittel | im Editor-Test bestätigt h |
| 0 | Gras hell | im Editor-Test bestätigt  |
| 2 | Gebirge | im Editor-Test bestätigt h |
| 3 | braun (Wüste/Sand) | im Editor-Test bestätigt  |

Tiefes Meer ist noch nicht gefunden. Alles, was nicht bestätigt ist, bitte im Editor prüfen.

## Grenzen

- Nur 256×256. Größere Terrainbitmaps werden vom Import nicht übernommen.
- Städte, Straßen und Industrie lassen sich über das Bitmap nicht setzen.
- Die Erkennung arbeitet mit Farbregeln. Gebirge in bunten Karten werden oft als Gras erkannt.

## Dateien

- `ig2_terrain_gui.py` – Oberfläche und Generator
- `ig2_palette.act` – IG2-Palette (muss neben dem Skript liegen)
- `ig2_terrain_generator_v2.py` – alter Entwurf, nicht mehr nötig
- `probe_*.bmp` – Testdateien zum Ablesen der Nummern im Editor
- `ig2_palette_uebersicht.md` – Übersicht, was belegt ist
