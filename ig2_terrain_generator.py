# Copyright 2026  Volkan Sah
# source: https://github.com/VolkanSah/Industry-Giant-2-Terrain-Map-Generator/
"""
Industry Giant 2 - Terrain Map Generator
=========================================

Generates 256x256 terrain maps for Industry Giant 2 from real-world map images.

IMPORTANT LIMITATIONS:
- IG2 Editor only supports 256x256 terrain bitmap imports (hardcoded engine limit)
- Larger maps (512x512, 1024x1024) are NOT supported by the game's import function
- This is a known limitation discovered after extensive testing with Claude.ai
- For larger maps, you must build terrain manually in the IG2 Editor

Developed collaboratively by a human and Claude.ai (Anthropic)
After hours of research and testing, we confirmed 256x256 is the maximum possible.

Usage:
    python ig2_terrain_generator.py

Requirements:
    - Python 3.7+
    - Pillow (PIL): pip install pillow
    - NumPy: pip install numpy

Author: Community contribution
License: MIT
"""

from PIL import Image
import numpy as np

# IG2 Terrain Colors (exact RGB values from Steam community documentation)
# Source: https://steamcommunity.com/app/271360/discussions/
IG2_TERRAIN_COLORS = {
    'water': (17, 17, 255),         # Blue - deep water
    'grass_light': (128, 255, 128), # Light green - grassland
    'grass_mid': (0, 192, 0),       # Medium green - grass
    'mountain': (73, 71, 71),       # Gray - mountains/mineral desert
    'cliff': (255, 0, 255)          # Pink/Magenta - steep cliffs
}

def generate_terrain_map(input_image_path, output_bmp_path, 
                        blue_threshold=100, enable_debug=False):
    """
    Generate IG2-compatible terrain map from a colored map image.
    
    This function converts real-world maps (e.g., from atlas sources) into
    Industry Giant 2 terrain bitmaps. It detects water (blue areas) and land
    (green/gray/beige areas) and assigns appropriate IG2 terrain colors.
    
    Args:
        input_image_path (str): Path to input map image (PNG, JPG, etc.)
        output_bmp_path (str): Path for output BMP file (must end in .bmp)
        blue_threshold (int): Threshold for water detection (50-150)
                             Higher = less water detected
                             Lower = more water detected
                             Default 100 works well for most maps
        enable_debug (bool): If True, generates debug visualization images
    
    Returns:
        None
    
    Raises:
        FileNotFoundError: If input image doesn't exist
        ValueError: If image cannot be processed
    
    Example:
        >>> generate_terrain_map("europe.png", "europe_terrain.bmp")
        >>> generate_terrain_map("asia.jpg", "asia_terrain.bmp", blue_threshold=80)
    """
    
    # Fixed size - IG2 Editor limitation (cannot import larger than 256x256)
    MAP_SIZE = 256
    SIZE = (MAP_SIZE, MAP_SIZE)
    
    print(f"Loading image: {input_image_path}")
    
    # Load and resize image
    img = Image.open(input_image_path).convert("RGB")
    img = img.resize(SIZE, Image.Resampling.LANCZOS)
    arr = np.array(img)
    
    # Extract RGB channels for analysis
    r = arr[:, :, 0].astype(float)
    g = arr[:, :, 1].astype(float)
    b = arr[:, :, 2].astype(float)
    
    # Water detection algorithm:
    # A pixel is water if:
    # - Blue channel is dominant (higher than red and green)
    # - Blue value exceeds threshold
    is_blue = (b > r + 20) & (b > g + 20) & (b > blue_threshold)
    water_mask = is_blue
    
    # Initialize terrain array (will hold final IG2 colors)
    terrain = np.zeros((SIZE[0], SIZE[1], 3), dtype=np.uint8)
    
    # Assign water terrain
    terrain[water_mask] = IG2_TERRAIN_COLORS['water']
    
    # Process land areas
    land_mask = ~water_mask
    
    if np.any(land_mask):
        # Green areas = Grassland (typical for Europe, fertile regions)
        is_green = (g > r) & (g > b) & land_mask
        terrain[is_green] = IG2_TERRAIN_COLORS['grass_mid']
        
        # Gray/White areas = Mountains/Snow (Scandinavia, Alps, etc.)
        gray_level = (r + g + b) / 3
        is_gray = (np.abs(r - g) < 30) & (np.abs(g - b) < 30) & land_mask
        terrain[is_gray & (gray_level > 180)] = IG2_TERRAIN_COLORS['mountain']
        terrain[is_gray & (gray_level <= 180)] = IG2_TERRAIN_COLORS['grass_light']
        
        # Beige/Yellow areas = Desert -> Light grass (North Africa, deserts)
        is_beige = (r > g) & (g > b) & land_mask
        terrain[is_beige] = IG2_TERRAIN_COLORS['grass_light']
        
        # Any remaining unassigned land -> Medium grass (fallback)
        unassigned = land_mask & (terrain.sum(axis=2) == 0)
        terrain[unassigned] = IG2_TERRAIN_COLORS['grass_mid']
    
    # Debug visualization (optional)
    if enable_debug:
        # Water mask visualization (blue=water, green=land)
        debug = np.zeros_like(arr)
        debug[water_mask] = [0, 0, 255]
        debug[~water_mask] = [0, 255, 0]
        Image.fromarray(debug).save("debug_water_detection.png")
        
        # Final terrain colors
        Image.fromarray(terrain).save("debug_terrain_colors.png")
        
        print("✓ Debug images created:")
        print("  - debug_water_detection.png (blue=water, green=land)")
        print("  - debug_terrain_colors.png (final IG2 colors)")
    
    # Save as 8-bit palette BMP (required by IG2)
    # The game requires 256-color palette format, not 24-bit RGB
    result = Image.fromarray(terrain, mode='RGB')
    result = result.convert('P', palette=Image.ADAPTIVE, colors=256)
    result.save(output_bmp_path, "BMP")
    
    # Statistics
    total_pixels = SIZE[0] * SIZE[1]
    water_pixels = np.sum(water_mask)
    land_pixels = np.sum(land_mask)
    
    print(f"\n✓ Terrain map created successfully!")
    print(f"  Output: {output_bmp_path}")
    print(f"  Size: {MAP_SIZE}x{MAP_SIZE} (max supported by IG2)")
    print(f"  Format: 8-bit palette BMP")
    print(f"  Water: {water_pixels} pixels ({100*water_pixels/total_pixels:.1f}%)")
    print(f"  Land:  {land_pixels} pixels ({100*land_pixels/total_pixels:.1f}%)")
    
    # Warnings
    if water_pixels < total_pixels * 0.1:
        print(f"\n⚠ Warning: Low water detection ({100*water_pixels/total_pixels:.1f}%)")
        print("  Try lowering blue_threshold (e.g., 80 or 70)")
    elif water_pixels > total_pixels * 0.8:
        print(f"\n⚠ Warning: High water detection ({100*water_pixels/total_pixels:.1f}%)")
        print("  Try raising blue_threshold (e.g., 120 or 130)")


def batch_generate_thresholds(input_image_path, output_prefix="test"):
    """
    Generate multiple terrain maps with different water detection thresholds.
    Useful for finding the optimal threshold for your specific map.
    
    Args:
        input_image_path (str): Path to input map image
        output_prefix (str): Prefix for output files
    
    Creates 4 files:
        - {prefix}_threshold70.bmp
        - {prefix}_threshold90.bmp
        - {prefix}_threshold110.bmp
        - {prefix}_threshold130.bmp
    """
    print("=== Batch Generation: Testing Multiple Thresholds ===\n")
    
    thresholds = [70, 90, 110, 130]
    
    for threshold in thresholds:
        output = f"{output_prefix}_threshold{threshold}.bmp"
        print(f"Generating with threshold={threshold}...")
        generate_terrain_map(input_image_path, output, 
                           blue_threshold=threshold, 
                           enable_debug=False)
        print()
    
    print("✓ Batch generation complete!")
    print(f"  Created {len(thresholds)} variants")
    print("  Test each BMP in IG2 Editor to find the best result")


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    # Configuration
    INPUT_MAP = "europa.png"  # <-- Change this to your map image
    
    # Generate single terrain map with debug output
    print("=" * 60)
    print("Industry Giant 2 - Terrain Map Generator")
    print("=" * 60)
    print()
    
    generate_terrain_map(
        input_image_path=INPUT_MAP,
        output_bmp_path="terrain_output.bmp",
        blue_threshold=100,      # Adjust if water detection is off
        enable_debug=True        # Creates debug visualization images
    )
    
    print("\n" + "=" * 60)
    print("HOW TO USE IN IG2 EDITOR:")
    print("=" * 60)
    print("1. Open Industry Giant 2 Map Editor")
    print("2. Create new map (File -> New)")
    print("3. Set size to 256x256")
    print("4. Import terrain: Terrain -> Load Terrainbitmap")
    print("5. Select the generated .bmp file")
    print("6. Save your map and start building!")
    print()
    print("NOTE: 256x256 is the maximum size supported by IG2's")
    print("      terrain import feature. Larger maps must be")
    print("      created manually in the editor.")
    print("=" * 60)
    
    # Optional: Uncomment to test multiple thresholds
    # print("\n")
    # batch_generate_thresholds(INPUT_MAP, output_prefix="europe")
