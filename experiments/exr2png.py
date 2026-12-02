"""Turn Blender's linear EXR frames into PNGs: filmic (ACES-like) tone curve, sRGB, keep transparency."""
import os
import sys
from pathlib import Path

import imageio.v3 as iio  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402


def tonemap(x: np.ndarray, exposure: float = 1.0) -> np.ndarray:
    x = np.clip(x * exposure, 0, None)
    y = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)          # Narkowicz ACES fit
    y = np.clip(y, 0, 1)
    return np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.power(y, 1 / 2.4) - 0.055)


def convert(src: Path, exposure: float) -> Path:
    im = iio.imread(src).astype(np.float32)                           # RGBA float, colour premultiplied by alpha
    rgb, a = im[..., :3], np.clip(im[..., 3:4], 0, 1)
    straight = np.where(a > 1e-4, rgb / np.maximum(a, 1e-4), 0)
    out = np.concatenate([tonemap(straight, exposure), a], axis=2)
    dst = src.with_suffix(".png")
    Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA").save(dst)
    return dst


if __name__ == "__main__":
    exp = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    for p in sorted(Path(sys.argv[1]).glob("*.exr")):
        convert(p, exp)
