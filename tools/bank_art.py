"""The riverbank's ground (Chapters I and XII): "sitting by her sister on the bank" ... "picking the daisies".

- bank_grass_tile: meadow grass with daisies and clover from straight above, tiling both ways.
  Softened (lifted toward the paper, contrast reduced) so it doesn't shimmer or band at a low
  camera angle, and its edges cross-faded with the opposite side so the repeats join.
- bank_edge: the bank's grassy lip, side on; cut out from white, its two ends cross-faded so it
  repeats sideways.

- clouds_two: two loose clouds, cut out separately, hung low behind the hedge so the riverbank's
  closer shots (the Rabbit, the hole) have clouds too (owner).
- sky_summer: the hot day's sky (every outdoor scene shares it), no hills; ends joined.

Usage: python3 tools/bank_art.py   -> public/art/ai/bank_grass.webp, bank_edge.webp, sky.webp, cloud_a.webp, cloud_b.webp
Requires Pillow, NumPy and SciPy.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

PAPER = np.array([0xEF, 0xE9, 0xDA], np.float32)
SOFT = 0.55  # how much of the ink's darkness is kept on the ground tile


def wrap(a, axis, n):
    """Cross-fade the last n pixels along axis into the first n, then drop them: seamless."""
    a = np.moveaxis(a, axis, 0).astype(np.float32)
    k = np.linspace(0, 1, n)[(...,) + (None,) * (a.ndim - 1)]
    head = a[:n] * k + a[-n:] * (1 - k)
    out = np.concatenate([head, a[n:-n]], 0)
    return np.moveaxis(out, 0, axis)


def main():
    g = np.asarray(Image.open("source/ai/bank_grass_tile.png").convert("L"), np.float32)
    g = wrap(wrap(g, 0, 48), 1, 48)
    g = 255 - (255 - g) * SOFT
    Image.fromarray((g[..., None] / 255 * PAPER).astype(np.uint8), "RGB").resize((768, 768), Image.LANCZOS) \
        .save("public/art/ai/bank_grass.webp", quality=88, method=6)
    print("public/art/ai/bank_grass.webp")
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, "engine/tools/whitecut.py", "source/ai/bank_edge.png", f"{d}/c.png", "--seal", "1"], check=True, stdout=subprocess.DEVNULL)
        cut = np.asarray(Image.open(f"{d}/c.png").convert("RGBA"), np.float32)
    cut = wrap(cut, 1, 60)
    img = Image.fromarray(cut.astype(np.uint8), "RGBA")
    img = img.resize((1400, round(img.height * 1400 / img.width)), Image.LANCZOS)
    img.save("public/art/ai/bank_edge.webp", quality=90, method=6)
    print(f"public/art/ai/bank_edge.webp: {img.size[0]}x{img.size[1]}")
    sky = np.asarray(Image.open("source/ai/sky_summer.png").convert("L"), np.float32)
    sky = wrap(sky, 1, 80)
    Image.fromarray((sky[..., None] / 255 * PAPER).astype(np.uint8), "RGB").save("public/art/ai/sky.webp", quality=88, method=6)
    print("public/art/ai/sky.webp")
    # Seals: cloud_b's outline has gaps a 2 px seal misses, so its inside went see-through: 3 px (2026-12-24).
    # cloud_a keeps 2 px, which leaves the sky in the V tips where its billows meet, except the hook its lower left
    # lobe's outline curls into (x 183-200, y 337-353), which only a 3 px seal keeps (2026-12-25).
    for name, box, seal, mend in (("cloud_a", (20, 250, 930, 660), "2", (183, 337, 201, 354)),
                                  ("cloud_b", (990, 420, 1515, 640), "3", None)):
        with tempfile.TemporaryDirectory() as d:
            Image.open("source/ai/clouds_two.png").convert("RGB").crop(box).save(f"{d}/c.png")
            subprocess.run([sys.executable, "engine/tools/whitecut.py", f"{d}/c.png", f"{d}/o.png", "--seal", seal], check=True, stdout=subprocess.DEVNULL)
            out = np.array(Image.open(f"{d}/o.png").convert("RGBA"))
            if mend:
                subprocess.run([sys.executable, "engine/tools/whitecut.py", f"{d}/c.png", f"{d}/m.png", "--seal", "3"], check=True, stdout=subprocess.DEVNULL)
                x0, y0, x1, y1 = mend
                out[y0:y1, x0:x1] = np.asarray(Image.open(f"{d}/m.png").convert("RGBA"))[y0:y1, x0:x1]
        Image.fromarray(out, "RGBA").save(f"public/art/ai/{name}.webp", quality=90, method=6)
        print(f"public/art/ai/{name}.webp")

if __name__ == "__main__":
    main()
