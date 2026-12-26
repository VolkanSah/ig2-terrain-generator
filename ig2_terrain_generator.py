"""
IG2 Terrainbitmap Generator - GUI
=================================
- Bild auswaehlen (PNG/JPG/BMP), Wasser-Schwelle per Schieberegler justieren
- Vorschau der erkannten Terrains
- Palettenindex pro Terrain einstellbar (wird in ig2_terrain_config.json gespeichert)
- Ausgabe: 256x256 8-Bit-BMP mit der IG2-Palette (ig2_palette.act)

Benoetigt: Python 3, Pillow, NumPy  (tkinter ist bei python.org-Installern dabei)
    pip install pillow numpy
"""
import json
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import numpy as np
from PIL import Image, ImageTk

HERE = os.path.dirname(os.path.abspath(__file__))
PALETTE_FILE = os.path.join(HERE, "ig2_palette.act")
CONFIG_FILE = os.path.join(HERE, "ig2_terrain_config.json")
MAP_SIZE = 256

# Terrains, die das Skript unterscheiden kann (Reihenfolge = Anzeige in der GUI)
TERRAINS = [
    ("water",       "Wasser"),
    ("grass_mid",   "Gras (mittel)"),
    ("grass_light", "Gras (hell) / Wueste"),
    ("mountain",    "Gebirge / Gestein"),
    ("cliff",       "Klippe"),
]

# Gesicherte Bedeutungen (Stand: Recherche). Alles andere = "offen".
KNOWN_MEANINGS = {
    0: "weiss - vermutlich Standard/Leerfeld (nicht bestaetigt)",
    11: "Sumpf? (Steam-Thread, Hinweis aus Einzeltest, nicht bestaetigt)",
}

# Platzhalter: Indizes muessen per IG2-Test bestaetigt werden
DEFAULT_INDEX = {"water": 0, "grass_mid": 1, "grass_light": 2, "mountain": 3, "cliff": 4}


def load_palette(path=PALETTE_FILE):
    data = open(path, "rb").read()
    if len(data) < 768:
        raise ValueError("Palettendatei zu kurz: " + path)
    return [tuple(data[i:i + 3]) for i in range(0, 768, 3)]


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        return {"threshold": cfg.get("threshold", 100),
                "index": {k: int(cfg.get("index", {}).get(k, DEFAULT_INDEX[k])) for k in DEFAULT_INDEX}}
    return {"threshold": 100, "index": dict(DEFAULT_INDEX)}


def save_config(threshold, index):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump({"threshold": threshold, "index": index}, f, indent=2)


def classify(arr, blue_threshold):
    """Liefert pro Pixel einen Terrain-Namen (Heuristik aus dem Original-Skript)."""
    r, g, b = [arr[:, :, i].astype(float) for i in range(3)]
    water = (b > r + 20) & (b > g + 20) & (b > blue_threshold)
    land = ~water
    names = np.full(arr.shape[:2], "grass_mid", dtype=object)
    names[land & (g > r) & (g > b)] = "grass_mid"
    gray = (np.abs(r - g) < 30) & (np.abs(g - b) < 30) & land
    level = (r + g + b) / 3
    names[gray & (level > 180)] = "mountain"
    names[gray & (level <= 180)] = "grass_light"
    names[land & (r > g) & (g > b)] = "grass_light"
    names[water] = "water"
    return names


def prepare(input_path):
    img = Image.open(input_path).convert("RGB")
    img = img.resize((MAP_SIZE, MAP_SIZE), Image.Resampling.LANCZOS)
    return np.array(img)


def build_index_map(names, index):
    idx = np.zeros((MAP_SIZE, MAP_SIZE), dtype=np.uint8)
    for key, value in index.items():
        idx[names == key] = value
    return idx


def save_bmp(idx, out_path, palette):
    im = Image.fromarray(idx, mode="P")
    flat = [c for t in palette for c in t]
    im.putpalette(flat)
    im.save(out_path, "BMP")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("IG2 Terrainbitmap Generator")
        self.geometry("880x620")
        self.minsize(820, 560)

        self.palette = load_palette()
        cfg = load_config()
        self.input_path = None
        self.arr = None
        self.threshold = tk.IntVar(value=cfg["threshold"])
        self.index_vars = {k: tk.IntVar(value=cfg["index"][k]) for k, _ in TERRAINS}
        self.preview_photo = None

        self._build_ui()
        self.threshold.trace_add("write", lambda *a: self.update_preview())
        for v in self.index_vars.values():
            v.trace_add("write", lambda *a: self.update_preview())

    # ---------- UI ----------
    def _build_ui(self):
        top = ttk.Frame(self, padding=8)
        top.pack(fill="x")
        ttk.Button(top, text="Bild waehlen ...", command=self.choose_file).pack(side="left")
        self.file_label = ttk.Label(top, text="(keine Datei)")
        self.file_label.pack(side="left", padx=10)

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        map_tab = ttk.Frame(self.nb, padding=8)
        nums_tab = ttk.Frame(self.nb, padding=8)
        self.nb.add(map_tab, text="Karte")
        self.nb.add(nums_tab, text="Terrain-Nummern")
        self._build_numbers_tab(nums_tab)
        body = ttk.Frame(map_tab)
        body.pack(fill="both", expand=True)

        left = ttk.Frame(body)
        left.pack(side="left", fill="y", padx=(0, 12))

        thr = ttk.LabelFrame(left, text="Wasser-Erkennung", padding=8)
        thr.pack(fill="x")
        ttk.Label(thr, text="Blau-Schwelle (50-150):").pack(anchor="w")
        ttk.Scale(thr, from_=50, to=150, orient="horizontal", length=260,
                  command=lambda v: self.threshold.set(int(float(v)))).pack(anchor="w")
        ttk.Label(thr, textvariable=self.threshold).pack(anchor="w")
        ttk.Label(thr, text="niedriger = mehr Wasser, hoeher = weniger", foreground="#555").pack(anchor="w")

        idx = ttk.LabelFrame(left, text="Palettenindex je Terrain (0-255)", padding=8)
        idx.pack(fill="x", pady=10)
        for key, label in TERRAINS:
            row = ttk.Frame(idx)
            row.pack(fill="x", pady=2)
            ttk.Label(row, text=label, width=22).pack(side="left")
            ttk.Spinbox(row, from_=0, to=255, width=6, textvariable=self.index_vars[key]).pack(side="left")
        ttk.Label(idx, text="Indizes erst nach IG2-Test setzen!", foreground="#b00").pack(anchor="w", pady=(6, 0))

        self.stats = ttk.Label(left, text="", justify="left")
        self.stats.pack(anchor="w", pady=6)

        ttk.Button(left, text="Speichern als BMP ...", command=self.save).pack(anchor="w", pady=6)

        right = ttk.LabelFrame(body, text="Vorschau (256x256, 2x)", padding=8)
        right.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Label(right, text="Bitte zuerst ein Bild waehlen")
        self.canvas.pack(expand=True)

    # ---------- Tab: Terrain-Nummern ----------
    def _build_numbers_tab(self, parent):
        info = ttk.Label(parent, justify="left", text=(
            "Im Terrainbitmap zaehlt die PALETTENNUMMER (0-255), nicht die Farbe.\n"
            "Die Farbe ist nur die Anzeige aus ig2_palette.act.\n"
            "Bedeutung: gesichert/bekannt steht da, sonst 'offen' (per IG2-Probe bestaetigen)."))
        info.pack(anchor="w", pady=(0, 6))
        cols = ("nr", "farbe", "bedeutung")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=20)
        tree.heading("nr", text="Nr.")
        tree.heading("farbe", text="Farbe (RGB)")
        tree.heading("bedeutung", text="Bedeutung")
        tree.column("nr", width=60, anchor="center")
        tree.column("farbe", width=150)
        tree.column("bedeutung", width=560)
        sb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        for i in range(256):
            rgb = self.palette[i]
            tree.insert("", "end", values=(i, f"{rgb[0]}, {rgb[1]}, {rgb[2]}",
                                           KNOWN_MEANINGS.get(i, "offen")))
        ttk.Label(parent, justify="left", text=(
            "Wasser ist nicht in der Palette enthalten (kein Blau). In der Vorschau wird erkanntes\n"
            "Wasser nur zur Kontrolle blau gezeigt; in der BMP steht dort der Wasser-Index.")
        ).pack(side="bottom", anchor="w", pady=(6, 0))

    # ---------- Aktionen ----------
    def choose_file(self):
        path = filedialog.askopenfilename(
            title="Kartenbild waehlen",
            filetypes=[("Bilder", "*.png *.jpg *.jpeg *.bmp"), ("Alle Dateien", "*.*")])
        if not path:
            return
        try:
            self.arr = prepare(path)
        except Exception as e:
            messagebox.showerror("Fehler", f"Bild konnte nicht geladen werden:\n{e}")
            return
        self.input_path = path
        self.file_label.config(text=os.path.basename(path))
        self.update_preview()

    def current_index(self):
        out = {}
        for key, var in self.index_vars.items():
            try:
                v = int(var.get())
            except (tk.TclError, ValueError):
                v = 0
            out[key] = max(0, min(255, v))
        return out

    def update_preview(self):
        if self.arr is None:
            return
        names = classify(self.arr, self.threshold.get())
        idx = build_index_map(names, self.current_index())
        # Vorschau: Palettenfarben aus der IG2-Tabelle
        pal = np.array(self.palette, dtype=np.uint8)
        rgb = pal[idx]
        # Nur Vorschau: erkanntes Wasser tief blau zeigen (IG2-Palette hat kein Blau)
        rgb[names == "water"] = (17, 17, 255)
        img = Image.fromarray(rgb, mode="RGB").resize((MAP_SIZE * 2, MAP_SIZE * 2), Image.Resampling.NEAREST)
        self.preview_photo = ImageTk.PhotoImage(img)
        self.canvas.config(image=self.preview_photo, text="")
        total = MAP_SIZE * MAP_SIZE
        lines = []
        for key, label in TERRAINS:
            n = int(np.sum(names == key))
            lines.append(f"{label}: {100 * n / total:.1f} %")
        self.stats.config(text="\n".join(lines))

    def save(self):
        if self.arr is None:
            messagebox.showinfo("Hinweis", "Bitte zuerst ein Bild waehlen.")
            return
        base = os.path.splitext(os.path.basename(self.input_path))[0]
        out = filedialog.asksaveasfilename(
            title="BMP speichern", defaultextension=".bmp",
            initialfile=f"{base}_terrain.bmp", filetypes=[("BMP", "*.bmp")])
        if not out:
            return
        index = self.current_index()
        names = classify(self.arr, self.threshold.get())
        save_bmp(build_index_map(names, index), out, self.palette)
        save_config(self.threshold.get(), index)
        messagebox.showinfo("Fertig", f"Gespeichert:\n{out}\n\n256x256, 8-Bit-Palette (IG2).")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        # Kurztest ohne GUI
        p = load_palette()
        assert len(p) == 256
        test = np.zeros((MAP_SIZE, MAP_SIZE, 3), dtype=np.uint8)
        test[:, :128] = (17, 17, 255)
        test[:, 128:] = (0, 192, 0)
        names = classify(test, 100)
        idx = build_index_map(names, DEFAULT_INDEX)
        save_bmp(idx, os.path.join(HERE, "selftest.bmp"), p)
        back = Image.open(os.path.join(HERE, "selftest.bmp"))
        assert back.mode == "P" and back.size == (MAP_SIZE, MAP_SIZE)
        print("Selftest OK")
    else:
        App().mainloop()
