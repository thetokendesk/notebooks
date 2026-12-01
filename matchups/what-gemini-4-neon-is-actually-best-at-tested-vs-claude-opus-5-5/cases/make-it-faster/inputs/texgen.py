"""texgen: grows seamless pixel-art tiles for our game by reaction-diffusion (Gray-Scott).

    python3 texgen.py [--seed 1] [--out out]

Writes:
  out/tiles.png   the tiles side by side, each pixel drawn 4x4, for the artists
  out/fields.bin  the raw fields, float64 little-endian, tile after tile (A then B, row by row); the game loads these
"""
import argparse
import copy
import os
import struct
import zlib

SIZE = 64          # tile width and height, in cells
STEPS = 2000       # simulation steps per tile
DA, DB = 0.5, 0.25  # diffusion rates
DT = 1.0
SCALE = 4          # pixels per cell in tiles.png

# (name, feed, kill)
PRESETS = [
    ("coral", 0.0545, 0.062),
    ("spots", 0.0367, 0.0649),
    ("maze", 0.029, 0.057),
    ("holes", 0.039, 0.058),
]

# 3x3 Laplacian: (dy, dx, weight)
KERNEL = [
    (-1, -1, 0.05), (-1, 0, 0.2), (-1, 1, 0.05),
    (0, -1, 0.2), (0, 0, -1.0), (0, 1, 0.2),
    (1, -1, 0.05), (1, 0, 0.2), (1, 1, 0.05),
]

# Colours for the artists' sheet: low B -> high B
PALETTE = [(20, 16, 36), (52, 38, 82), (92, 66, 128), (148, 102, 160), (210, 150, 170), (246, 214, 180)]


class Rng:
    """A small linear congruential generator, so every machine grows the same tiles."""

    def __init__(self, seed):
        self.state = seed & 0xFFFFFFFF

    def next(self):
        self.state = (1664525 * self.state + 1013904223) & 0xFFFFFFFF
        return self.state / 4294967296.0


def start_grid(rng):
    a = [[1.0 for x in range(SIZE)] for y in range(SIZE)]
    b = [[0.0 for x in range(SIZE)] for y in range(SIZE)]
    for _ in range(10):
        cx = int(rng.next() * SIZE)
        cy = int(rng.next() * SIZE)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                a[(cy + dy) % SIZE][(cx + dx) % SIZE] = 0.5
                b[(cy + dy) % SIZE][(cx + dx) % SIZE] = 0.25
    for y in range(SIZE):
        for x in range(SIZE):
            b[y][x] = b[y][x] + 0.01 * rng.next()
    return a, b


def laplacian(g, y, x):
    total = 0.0
    for dy, dx, w in KERNEL:
        total = total + w * g[(y + dy) % SIZE][(x + dx) % SIZE]
    return total


def step(a, b, feed, kill):
    new_a = copy.deepcopy(a)
    new_b = copy.deepcopy(b)
    for y in range(SIZE):
        for x in range(SIZE):
            av = a[y][x]
            bv = b[y][x]
            abb = av * bv * bv
            new_a[y][x] = av + (DA * laplacian(a, y, x) - abb + feed * (1.0 - av)) * DT
            new_b[y][x] = bv + (DB * laplacian(b, y, x) + abb - (kill + feed) * bv) * DT
    return new_a, new_b


def grow(feed, kill, rng):
    a, b = start_grid(rng)
    for _ in range(STEPS):
        a, b = step(a, b, feed, kill)
    return a, b


def colour(v):
    v = min(max(v, 0.0), 1.0)
    i = min(int(v * 13.0), len(PALETTE) - 1)
    return PALETTE[i]


def write_png(path, width, height, rows):
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + bytes(row) for row in rows)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default="out")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    rng = Rng(args.seed)
    tiles = []
    for name, feed, kill in PRESETS:
        a, b = grow(feed, kill, rng)
        tiles.append((name, a, b))
        print(f"grew {name}")

    with open(os.path.join(args.out, "fields.bin"), "wb") as f:
        for name, a, b in tiles:
            for grid in (a, b):
                for row in grid:
                    for v in row:
                        f.write(struct.pack("<d", v))

    width = SIZE * SCALE * len(tiles)
    height = SIZE * SCALE
    rows = []
    for y in range(SIZE):
        row = []
        for name, a, b in tiles:
            for x in range(SIZE):
                row.extend(colour(b[y][x]) * SCALE)
        for _ in range(SCALE):
            rows.append(row)
    write_png(os.path.join(args.out, "tiles.png"), width, height, rows)
    print(f"wrote {args.out}/tiles.png and {args.out}/fields.bin")


if __name__ == "__main__":
    main()
