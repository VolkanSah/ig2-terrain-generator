# Industry Giant 2 - Terrain Map Generator
![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.7+-green)
###### with europe map example

**Automatically generate terrain maps for Industry Giant 2 from real-world map images!**



##  What is this?

This tool converts real-world map images (from atlases, satellite imagery, or AI-generated maps) into terrain bitmaps that can be imported directly into the **Industry Giant 2 Map Editor**.

Instead of manually clicking terrain for hours, simply provide a map image and get a ready-to-use IG2 terrain file in seconds!

## ⚠️ Important Limitations & Known Issues

### Size Limitation: 256x256 Maximum

After extensive testing and research (in collaboration with Claude.ai), we discovered that Industry Giant 2's terrain import feature has a **hardcoded engine limitation of 256x256**. 

- ✅ **256x256 works perfectly** - Directly importable
- ❌ **512x512, 1024x1024+ DO NOT work** - Engine limitation, not a bug in this tool
- 📝 For larger maps, use this tool to create a 256x256 base, then expand/refine manually in the IG2 Editor

This limitation is confirmed by the IG2 community and cannot be bypassed without access to the game's source code.

### Water Detection Issues

**⚠️ Known bug: Water areas often show up as brown/incorrect terrain instead of blue water.**

Despite using the correct IG2 water color codes, the imported terrain sometimes doesn't properly display water areas. This appears to be an issue with how IG2's terrain import interprets the bitmap data.

**Workaround:**
1. Import the generated terrain (land shapes will be correct ✅)
2. Manually paint water areas in the IG2 Editor (5-10 minutes)
3. Much faster than building the entire map from scratch!

**What works well:**
- Land mass shapes and borders (continents, countries visible)
-  Mountain/terrain variations
- Overall map structure

**What needs manual fixing:**
-  Water bodies (oceans, seas, lakes) - shows as brown terrain
-  Fine details and coastlines

**Bottom line:** The tool gives you an 80% complete map. You save hours of clicking, just need to touch up water areas manually.

##  Quick Start

### Installation

```bash
# Clone this repository
git clone https://github.com//volkansah/ig2-terrain-generator.git
cd ig2-terrain-generator

# Install dependencies
pip install pillow numpy
```

### Basic Usage

```python
# 1. Place your map image in the same folder
# 2. Edit the script and change INPUT_MAP to your filename
INPUT_MAP = "your_map.png"

# 3. Run the script
python ig2_terrain_generator.py
```

The script will generate `terrain_output.bmp` ready for import into IG2!

##  How to Use

### Step 1: Prepare Your Map Image

Get a map of your desired region:
- Download from online map sources
- Use satellite imagery
- Generate with AI (like we did for our Europe map!)
- Scan physical atlases

**Recommended colors for best results:**
- 🔵 **Blue** = Water (oceans, seas, lakes)
- 🟢 **Green** = Grassland (fertile regions)
- ⬜ **Gray/White** = Mountains (Alps, Scandinavia)
- 🟡 **Beige/Yellow** = Deserts (North Africa)

### Step 2: Generate Terrain

```python
from ig2_terrain_generator import generate_terrain_map

generate_terrain_map(
    input_image_path="europe.png",
    output_bmp_path="europe_terrain.bmp",
    blue_threshold=100,    # Adjust for water sensitivity
    enable_debug=True      # Creates visualization images
)
```

### Step 3: Import into IG2

1. Open **Industry Giant 2 Map Editor**
2. File → New → Select **256x256** size
3. Terrain → **Load Terrainbitmap**
4. Select your generated `.bmp` file
5. Build cities, industries, and infrastructure!

##  IG2 Terrain Colors

The tool uses exact color codes from IG2's terrain system:

| Terrain Type | RGB Color | Hex Code | Usage |
|--------------|-----------|----------|-------|
| Water | `(17, 17, 255)` | `#1111FF` | Oceans, seas, rivers |
| Grass Light | `(128, 255, 128)` | `#80FF80` | Plains, deserts converted |
| Grass Medium | `(0, 192, 0)` | `#00C000` | Standard grassland |
| Mountain | `(73, 71, 71)` | `#494747` | Mountains, mineral deposits |
| Cliff | `(255, 0, 255)` | `#FF00FF` | Steep terrain (rare) |

*Source: IG2 Steam Community forums*

## 🔧 Configuration Options

### Adjusting Water Detection

If water areas are detected incorrectly, adjust the `blue_threshold` parameter:

```python
# Too much land detected as water? Increase threshold
generate_terrain_map("map.png", "out.bmp", blue_threshold=120)

# Too little water detected? Decrease threshold  
generate_terrain_map("map.png", "out.bmp", blue_threshold=80)
```

### Testing Multiple Thresholds

Not sure which threshold works best? Generate multiple versions:

```python
from ig2_terrain_generator import batch_generate_thresholds

batch_generate_thresholds("map.png", output_prefix="europe")
# Creates: europe_threshold70.bmp, europe_threshold90.bmp, etc.
```

### Debug Mode

Enable debug mode to see what the tool detects:

```python
generate_terrain_map("map.png", "out.bmp", enable_debug=True)
# Creates:
# - debug_water_detection.png (shows water vs land)
# - debug_terrain_colors.png (shows final IG2 colors)
```

## Example Results

**Input:** AI-generated colored map of Europe (1024x1024 source, resized to 256x256)

**Output:** IG2 terrain bitmap with:
-  European continent shapes clearly visible
-  Country borders and landmasses accurate
-  Alps, Pyrenees, Scandinavian mountains detected
- ⚠️ Water areas show as brown (needs manual fix)

**Time saved:** 
- Manual building: 2-3 hours
- Tool + water touch-up: 15-20 minutes
- **Saved: ~2.5 hours per map!** ⏱️

**Recommended workflow:**
1. Generate map with this tool (10 seconds)
2. Import into IG2 Editor
3. Verify land shapes look correct 
4. Paint water areas manually (5-10 minutes)
5. Add cities and infrastructure!

## Contributing

This tool was developed through collaboration between a human IG2 player and Claude.ai (Anthropic). 

We spent hours researching IG2's file formats, testing different approaches, and ultimately confirming the 256x256 limitation through:
- Steam Community forum research
- Manual testing with the IG2 Editor
- Analysis of `.ter` file formats
- Hex editing attempts (unsuccessful for larger maps)

Contributions welcome! If you discover new techniques or find ways to work around the size limitation, please open an issue or PR.
---
## Technical Details

### Why 256x256 Limitation?

Through extensive research, we found:

1. **Engine Hardcoded Limit**: IG2's terrain import reads a maximum 256x256 bitmap
2. **Stretching Bug**: Larger images get distorted (horizontal OK, vertical compressed)
3. **TER Format**: Game's native `.ter` files are only 64x64 (even more limited!)
4. **No Workaround**: Without source code access, this cannot be bypassed

*References:*
- [Steam Community Discussion](https://steamcommunity.com/app/271360/discussions/0/2259061617888235775/)
- User 'pastuh' confirmed through testing (2020-2021)
- Multiple community members verified independently

### File Format

The tool generates 8-bit palette BMP files, which IG2 requires:
- **Not** 24-bit RGB (won't import correctly)
- **Not** compressed (IG2 doesn't support RLE)
- Must use exactly 256-color palette

  
---
## 🐛 Troubleshooting

### "Import fails" or "Map looks wrong"

1. Ensure output is exactly **256x256** pixels
2. Check file is **8-bit BMP** format (not PNG/JPG)
3. Try different `blue_threshold` values (70-130)
4. Enable `debug=True` to visualize detection

### "Water shows up brown instead of blue"

This is a **known issue** with IG2's terrain import. The tool generates correct color codes, but IG2 doesn't always interpret them properly.

**Solution:** Manually paint water in the IG2 Editor after import. The land shapes will be correct, saving you most of the work!

### "Can I use 512x512 or larger?"

No. This is a confirmed IG2 engine limitation. Options:
1. Use 256x256 (recommended)
2. Import 256x256, then manually expand in editor
3. Build larger maps entirely by hand in editor




---

## 🎮 Background Story

After years away from Industry Giant 2, I wanted to dive back in - especially since **Industry Giant 4 turned out to be a disappointment**. 

The problem? IG2's default maps are completely worn out after 20+ years. Building custom maps manually takes 2-3 hours of tedious clicking. As a lazy developer, I thought: *"There must be a better way!"*

### The Development Journey (aka Bug Hell)

What seemed like a simple project turned into a multi-day debugging marathon:

1. **First attempt with DeepSeek** - Let's just say it struggled with basic syntax (missing brackets, anyone? 🤦‍♂️). Despite the hype, it wasn't up to the task.

2. **Second attempt with Google Gemini** - My usual go-to for quick tasks, but even Gemini couldn't crack IG2's quirky terrain format. 

3. **Final attempt with Claude.ai** - After hours of collaborative debugging, testing different approaches, and diving deep into IG2's engine limitations, we finally got it working!

### The Reality Check

Even with Claude's help, we hit a brick wall: **IG2's engine is hardcoded to 256x256 for terrain imports**. We tried everything - different formats, hex editing, analyzing .ter files - but the limitation is baked into the game engine.

**The result?** A working terrain generator that saves hours of work, even if it's "only" 256x256. Sometimes you have to work within limitations rather than fight them.

**Lesson learned:** Old games have old quirks, and even AI can't magically fix hardcoded engine limits. But combining human persistence with AI assistance? That gets results! 🚀

Cheers.


## Credits

- **Development**: Collaborative effort between human creativity and Claude.ai (Anthropic)
- **Research**: IG2 Steam Community (special thanks to user 'pastuh')
- **Testing**: Hours of trial and error to confirm limitations
- **Inspiration**: The IG2 modding community keeping this 2002 game alive!

## Contact

Found a bug? Have an idea? Open an issue on GitHub! Please! Do not let old cool games die! IG 4 is shit!



**Made with ❤️ for the Industry Giant 2 community**

*"After hours of research with Claude.ai, we proved 256x256 is the limit - but hey, at least we automated it!"* 😄

