#!/usr/bin/env python3
"""Generate grayscale noise tile PNG from the command line.

Requires: pip install pillow numpy

Usage examples:
  python noise_tile.py --mode random --density 0.35 --output noise.png
  python noise_tile.py --mode blue   --density 0.40 --blur 1.0
  python noise_tile.py --mode perlin --density 0.60 --min 10 --max 200
  python noise_tile.py --mode simplex --seed 42 --output simplex.png
"""

import argparse

import numpy as np
from PIL import Image, ImageFilter


# ---------------------------------------------------------------------------
# Noise generators — each returns a uint8 array of shape (size, size)
# ---------------------------------------------------------------------------

def _threshold_and_range(field: np.ndarray, density: float, min_val: int, max_val: int, bg: int, rng) -> np.ndarray:
    """Apply a density threshold to a [0,1] field, map survivors to [min_val, max_val]."""
    mask = field >= (1.0 - density)
    result = np.full(field.shape, bg, dtype=np.uint8)
    n = int(mask.sum())
    if n > 0:
        result[mask] = rng.integers(min_val, max_val + 1, n, dtype=np.uint8)
    return result


def mode_random(size: int, density: float, min_val: int, max_val: int, bg: int, seed) -> np.ndarray:
    rng = np.random.default_rng(seed)
    mask = rng.random((size, size)) < density
    result = np.full((size, size), bg, dtype=np.uint8)
    n = int(mask.sum())
    if n > 0:
        result[mask] = rng.integers(min_val, max_val + 1, n, dtype=np.uint8)
    return result


def mode_blue(size: int, density: float, min_val: int, max_val: int, bg: int, seed) -> np.ndarray:
    """Spectral blue noise: shape white noise in freq domain so power ∝ |f|."""
    rng = np.random.default_rng(seed)
    half = size // 2 + 1
    freq = (rng.standard_normal((size, half)) + 1j * rng.standard_normal((size, half))).astype(np.complex64)

    fy = np.fft.fftfreq(size).astype(np.float32)[:, None]
    fx = np.fft.rfftfreq(size).astype(np.float32)[None, :]
    f_mag = np.sqrt(fx ** 2 + fy ** 2)
    f_mag[0, 0] = 1.0  # avoid amplifying DC

    freq *= f_mag  # blue: amplify high frequencies

    field = np.fft.irfft2(freq, s=(size, size)).astype(np.float32)
    lo, hi = field.min(), field.max()
    field = (field - lo) / (hi - lo + 1e-8)
    return _threshold_and_range(field, density, min_val, max_val, bg, rng)


def mode_perlin(size: int, density: float, min_val: int, max_val: int, bg: int, seed) -> np.ndarray:
    """Multi-octave Perlin noise (4 octaves, persistence 0.5)."""
    rng = np.random.default_rng(seed)
    scale = 4.0 / max(density, 0.01)

    def fade(t):
        return t * t * t * (t * (t * 6 - 15) + 10)

    def octave(nx: int, ny: int) -> np.ndarray:
        angles = rng.random((ny + 1, nx + 1)).astype(np.float32) * (2 * np.pi)
        gx, gy = np.cos(angles), np.sin(angles)

        xs = np.linspace(0, nx, size, endpoint=False, dtype=np.float32)
        ys = np.linspace(0, ny, size, endpoint=False, dtype=np.float32)
        X, Y = np.meshgrid(xs, ys)
        X0, Y0 = X.astype(np.int32), Y.astype(np.int32)
        u, v = fade(X - X0), fade(Y - Y0)

        def dot(ix, iy):
            ix = np.clip(ix, 0, nx)
            iy = np.clip(iy, 0, ny)
            return gx[iy, ix] * (X - ix) + gy[iy, ix] * (Y - iy)

        n00 = dot(X0,     Y0)
        n10 = dot(X0 + 1, Y0)
        n01 = dot(X0,     Y0 + 1)
        n11 = dot(X0 + 1, Y0 + 1)
        return (n00 + u * (n10 - n00)) + v * ((n01 + u * (n11 - n01)) - (n00 + u * (n10 - n00)))

    field = np.zeros((size, size), dtype=np.float32)
    amp, total, freq = 1.0, 0.0, 1.0
    for _ in range(4):
        nx = ny = max(2, int(size / scale * freq))
        field += amp * octave(nx, ny)
        total += amp
        amp *= 0.5
        freq *= 2.0

    field /= total
    lo, hi = field.min(), field.max()
    field = (field - lo) / (hi - lo + 1e-8)
    return _threshold_and_range(field, density, min_val, max_val, bg, rng)


def mode_simplex(size: int, density: float, min_val: int, max_val: int, bg: int, seed) -> np.ndarray:
    """Multi-octave 2D Simplex noise (4 octaves, persistence 0.5)."""
    rng = np.random.default_rng(seed)
    scale = 4.0 / max(density, 0.01)

    perm = np.tile(rng.permutation(256).astype(np.int32), 2)  # len 512

    GRAD2 = np.array([
        [1, 1], [-1, 1], [1, -1], [-1, -1],
        [1, 0], [-1, 0], [0,  1], [0,  -1],
    ], dtype=np.float32)

    F2 = float(0.5 * (np.sqrt(3.0) - 1.0))
    G2 = float((3.0 - np.sqrt(3.0)) / 6.0)

    def simplex_octave(sc: float) -> np.ndarray:
        xs = np.linspace(0, size / sc, size, endpoint=False, dtype=np.float32)
        ys = np.linspace(0, size / sc, size, endpoint=False, dtype=np.float32)
        X, Y = np.meshgrid(xs, ys)

        s = (X + Y) * F2
        i = np.floor(X + s).astype(np.int32)
        j = np.floor(Y + s).astype(np.int32)
        t = (i + j) * G2
        x0 = X - (i - t)
        y0 = Y - (j - t)

        i1 = (x0 > y0).astype(np.int32)
        j1 = 1 - i1

        x1 = x0 - i1 + G2
        y1 = y0 - j1 + G2
        x2 = x0 - 1.0 + 2.0 * G2
        y2 = y0 - 1.0 + 2.0 * G2

        ii, jj = i & 255, j & 255
        gi0 = perm[ii     + perm[jj]]         % 8
        gi1 = perm[ii + i1 + perm[jj + j1]]   % 8
        gi2 = perm[ii + 1  + perm[jj + 1]]    % 8

        def contrib(x, y, gi):
            t_val = 0.5 - x * x - y * y
            pos = t_val > 0
            c = np.zeros_like(x)
            c[pos] = (t_val[pos] ** 4) * (GRAD2[gi[pos], 0] * x[pos] + GRAD2[gi[pos], 1] * y[pos])
            return c

        return 70.0 * (contrib(x0, y0, gi0) + contrib(x1, y1, gi1) + contrib(x2, y2, gi2))

    field = np.zeros((size, size), dtype=np.float32)
    amp, total, freq = 1.0, 0.0, 1.0
    for _ in range(4):
        field += amp * simplex_octave(scale / freq)
        total += amp
        amp *= 0.5
        freq *= 2.0

    field /= total
    lo, hi = field.min(), field.max()
    field = (field - lo) / (hi - lo + 1e-8)
    return _threshold_and_range(field, density, min_val, max_val, bg, rng)


# ---------------------------------------------------------------------------
# Colorization
# ---------------------------------------------------------------------------

def parse_color(s: str) -> tuple:
    s = s.lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: #{s}")
    return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))


def colorize(arr: np.ndarray, bg_color: tuple, dot_color: tuple) -> np.ndarray:
    """Map grayscale [0,255] to RGB interpolating between bg_color and dot_color."""
    t = arr.astype(np.float32) / 255.0
    bg = np.array(bg_color,  dtype=np.float32)
    fg = np.array(dot_color, dtype=np.float32)
    rgb = bg + t[:, :, None] * (fg - bg)
    return np.clip(rgb, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

GENERATORS = {
    "random":  mode_random,
    "blue":    mode_blue,
    "perlin":  mode_perlin,
    "simplex": mode_simplex,
}


def main():
    parser = argparse.ArgumentParser(
        description="Generate a grayscale noise tile PNG.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--size",    type=int,   default=512,      help="Tile size in pixels (square)")
    parser.add_argument("--density", type=float, default=0.35,     help="Noise density 0.0–1.0")
    parser.add_argument("--min",     type=int,   default=30,  dest="min_val", metavar="MIN", help="Minimum pixel brightness")
    parser.add_argument("--max",     type=int,   default=255, dest="max_val", metavar="MAX", help="Maximum pixel brightness")
    parser.add_argument("--blur",    type=float, default=0.5,      help="Gaussian blur radius (0 = none)")
    parser.add_argument("--bg",      type=int,   default=0,   metavar="BG", help="Background brightness for inactive pixels (0–254)")
    parser.add_argument("--bg-color",  default=None, metavar="HEX", help="Background color hex (e.g. 1a2035). Enables RGB output.")
    parser.add_argument("--dot-color", default="ffffff", metavar="HEX", help="Dot color hex (default ffffff)")
    parser.add_argument("--seed",    type=int,   default=None,     help="Random seed for reproducibility")
    parser.add_argument("--output",  default="noise.png",          help="Output PNG path")
    parser.add_argument("--mode",    choices=list(GENERATORS),
                        default="random", help="Noise algorithm")

    args = parser.parse_args()

    if not (0.0 <= args.density <= 1.0):
        parser.error("--density must be in [0.0, 1.0]")
    if not (0 <= args.min_val <= args.max_val <= 255):
        parser.error("--min and --max must satisfy 0 ≤ min ≤ max ≤ 255")
    if not (0 <= args.bg <= 255):
        parser.error("--bg must be in [0, 255]")

    arr = GENERATORS[args.mode](args.size, args.density, args.min_val, args.max_val, args.bg, args.seed)
    img = Image.fromarray(arr)

    if args.blur > 0:
        img = img.filter(ImageFilter.GaussianBlur(radius=args.blur))

    if args.bg_color:
        try:
            bg_rgb  = parse_color(args.bg_color)
            dot_rgb = parse_color(args.dot_color)
        except ValueError as e:
            parser.error(str(e))
        img = Image.fromarray(colorize(np.array(img), bg_rgb, dot_rgb))

    img.save(args.output)
    color_info = f", bg-color=#{args.bg_color} dot-color=#{args.dot_color}" if args.bg_color else ""
    print(
        f"Saved: {args.output}  "
        f"(mode={args.mode}, size={args.size}×{args.size}, "
        f"density={args.density}, blur={args.blur}, bg={args.bg}{color_info})"
    )


if __name__ == "__main__":
    main()
