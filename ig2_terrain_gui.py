"""
IG2 Terrain Bitmap Generator - GUI
==================================
Turns a map image into a 256x256 8-bit BMP for the terrain import of
Industry Giant 2 (Map Editor -> Terrain -> Load Terrainbitmap).

- Pick an image (PNG, JPG, BMP)
- Tune the water threshold with the slider; the preview shows detected water
- Set the palette index for every terrain type
- Save as an 8-bit BMP that uses the IG2 palette (ig2_palette.act)

Requirements: Python 3, Pillow, NumPy (tkinter ships with python.org installers)
    pip install pillow numpy

Run:  python ig2_terrain_gui.py
Test: python ig2_terrain_gui.py --selftest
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

# Terrain types the generator can detect (order = order in the GUI)
TERRAINS = [
    ("water",       "Water"),
    ("grass_mid",   "Grass (medium) - green areas"),
    ("grass_light", "Grass (light) / desert - pale areas"),
    ("mountain",    "Mountains / rock - grey areas"),
    ("cliff",       "Cliff (reserved)"),
]

# Defaults. 13 = water (confirmed in the editor). 0-3 = observed in tests, see README.
DEFAULT_INDEX = {"water": 13, "grass_mid": 1, "grass_light": 0, "mountain": 2, "cliff": 3}

# Known meanings of palette numbers (see docs/palette_overview.md)
KNOWN_MEANINGS = {
    13: "Water (lake, dark blue-green) - confirmed in editor test",
    1: "Grass medium - observed in test, please verify",
    0: "Grass light - observed in test, please verify",
    2: "Mountains - observed in test, please verify",
    3: "Brown (beach / desert) - observed in test, not confirmed",
}


def load_palette(path=PALETTE_FILE):
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 768:
        raise ValueError("Palette file too short: " + path)
    return [tuple(data[i:i + 3]) for i in range(0, 768, 3)]


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        index = cfg.get("index", {})
        return {
            "threshold": int(cfg.get("threshold", 100)),
            "index": {k: int(index.get(k, DEFAULT_INDEX[k])) for k in DEFAULT_INDEX},
        }
    return {"threshold": 100, "index": dict(DEFAULT_INDEX)}


def save_config(threshold, index):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump({"threshold": threshold, "index": index}, f, indent=2)


def classify(arr, blue_threshold):
    """Return a terrain name per pixel (colour rules, see README 'Known pitfalls')."""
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
        self.title("IG2 Terrain Bitmap Generator")
        self.geometry("900x640")
        self.minsize(840, 580)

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
        ttk.Button(top, text="Choose image ...", command=self.choose_file).pack(side="left")
        self.file_label = ttk.Label(top, text="(no file selected)")
        self.file_label.pack(side="left", padx=10)

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        map_tab = ttk.Frame(self.nb, padding=8)
        nums_tab = ttk.Frame(self.nb, padding=8)
        self.nb.add(map_tab, text="Map")
        self.nb.add(nums_tab, text="Palette numbers")
        self._build_numbers_tab(nums_tab)

        body = ttk.Frame(map_tab)
        body.pack(fill="both", expand=True)

        left = ttk.Frame(body)
        left.pack(side="left", fill="y", padx=(0, 12))

        thr = ttk.LabelFrame(left, text="Water detection", padding=8)
        thr.pack(fill="x")
        ttk.Label(thr, text="Blue threshold (50-150):").pack(anchor="w")
        ttk.Scale(thr, from_=50, to=150, orient="horizontal", length=260,
                  command=lambda v: self.threshold.set(int(float(v)))).pack(anchor="w")
        ttk.Label(thr, textvariable=self.threshold).pack(anchor="w")
        ttk.Label(thr, text="lower = more water, higher = less", foreground="#555").pack(anchor="w")

        idx = ttk.LabelFrame(left, text="Palette number per terrain (0-255)", padding=8)
        idx.pack(fill="x", pady=10)
        for key, label in TERRAINS:
            row = ttk.Frame(idx)
            row.pack(fill="x", pady=2)
            ttk.Label(row, text=label, width=32).pack(side="left")
            ttk.Spinbox(row, from_=0, to=255, width=6, textvariable=self.index_vars[key]).pack(side="left")
        ttk.Label(idx, text="Numbers are only partly confirmed - check in the editor!",
                  foreground="#b00").pack(anchor="w", pady=(6, 0))

        self.stats = ttk.Label(left, text="", justify="left")
        self.stats.pack(anchor="w", pady=6)

        ttk.Button(left, text="Save as BMP ...", command=self.save).pack(anchor="w", pady=6)

        right = ttk.LabelFrame(body, text="Preview (256x256, shown 2x)", padding=8)
        right.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Label(right, text="Choose an image first")
        self.canvas.pack(expand=True)

    def _build_numbers_tab(self, parent):
        info = ttk.Label(parent, justify="left", text=(
            "In a terrain bitmap the PALETTE NUMBER (0-255) decides the terrain, not the colour.\n"
            "The colour shown here is only the display colour from ig2_palette.act.\n"
            "Meaning: confirmed or observed entries are described, everything else is 'open'."))
        info.pack(anchor="w", pady=(0, 6))
        cols = ("nr", "colour", "meaning")
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=20)
        tree.heading("nr", text="No.")
        tree.heading("colour", text="Colour (RGB)")
        tree.heading("meaning", text="Meaning")
        tree.column("nr", width=60, anchor="center")
        tree.column("colour", width=150)
        tree.column("meaning", width=560)
        sb = ttk.Scrollbar(parent, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="left", fill="y")
        for i in range(256):
            rgb = self.palette[i]
            tree.insert("", "end", values=(i, f"{rgb[0]}, {rgb[1]}, {rgb[2]}",
                                           KNOWN_MEANINGS.get(i, "open")))
        ttk.Label(parent, justify="left", text=(
            "Water is not a colour in this palette. The preview shows detected water in blue only\n"
            "as a visual check; the BMP contains the water palette number instead.")
        ).pack(side="bottom", anchor="w", pady=(6, 0))

    # ---------- Actions ----------
    def choose_file(self):
        path = filedialog.askopenfilename(
            title="Choose map image",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")])
        if not path:
            return
        try:
            self.arr = prepare(path)
        except Exception as e:
            messagebox.showerror("Error", f"Image could not be loaded:\n{e}")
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
        pal = np.array(self.palette, dtype=np.uint8)
        rgb = pal[idx]
        # Preview only: show detected water in blue (the palette has no blue)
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
            messagebox.showinfo("Note", "Please choose an image first.")
            return
        base = os.path.splitext(os.path.basename(self.input_path))[0]
        out = filedialog.asksaveasfilename(
            title="Save BMP", defaultextension=".bmp",
            initialfile=f"{base}_terrain.bmp", filetypes=[("BMP", "*.bmp")])
        if not out:
            return
        index = self.current_index()
        names = classify(self.arr, self.threshold.get())
        save_bmp(build_index_map(names, index), out, self.palette)
        save_config(self.threshold.get(), index)
        messagebox.showinfo("Done", f"Saved:\n{out}\n\n256x256, 8-bit palette (IG2).")


def selftest():
    p = load_palette()
    assert len(p) == 256
    test = np.zeros((MAP_SIZE, MAP_SIZE, 3), dtype=np.uint8)
    test[:, :128] = (17, 17, 255)
    test[:, 128:] = (0, 192, 0)
    names = classify(test, 100)
    idx = build_index_map(names, DEFAULT_INDEX)
    path = os.path.join(HERE, "selftest.bmp")
    save_bmp(idx, path, p)
    back = Image.open(path)
    assert back.mode == "P" and back.size == (MAP_SIZE, MAP_SIZE)
    os.remove(path)
    print("Selftest OK")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        App().mainloop()
