"""Encode the assembly as a short, one-shot GIF with an assembled final frame."""
from pathlib import Path
from PIL import Image
import sys

folder, still, output = map(Path, sys.argv[1:])
# Adaptive shared palette keeps the cobalt shapes and text stable between frames.
final = Image.open(still).convert("RGB")
palette = final.quantize(colors=256)
frames = [Image.open(p).convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE)
          for p in sorted(folder.glob("*.png"))]
# The animation assembles once and stays assembled. No looping metadata.
# The first frame is already legible; the geometry settles over about 1.5 seconds.
frames.append(palette)
durations = [110] + [65] * (len(frames)-2) + [1500]
frames[0].save(output, save_all=True, append_images=frames[1:], duration=durations,
               optimize=True, disposal=1)
