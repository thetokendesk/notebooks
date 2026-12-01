"""texgen: grows seamless pixel-art tiles for our game by reaction-diffusion (Gray-Scott).

    python3 texgen.py [--seed 1] [--out out]

Writes:
  out/tiles.png   the tiles side by side, each pixel drawn 4x4, for the artists
  out/fields.bin  the raw fields, float64 little-endian, tile after tile (A then B, row by row); the game loads these

Speed: the simulation runs in a small C kernel that is generated from the constants below, compiled once with the
system C compiler (cached in .cache/texgen/ next to this file) and called through ctypes; the tiles grow at the same
time on separate threads. Without a working C compiler it falls back to numpy, and without numpy to plain Python.
All three give bit-identical output: every float operation is done in the same order as the plain-Python code
(step/laplacian below), with no fused multiply-adds. TEXGEN_BACKEND=c, numpy or python forces one backend.
"""
import argparse
import os
import struct
import sys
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


# ---------------------------------------------------------------------------------------------------------------
# Plain-Python backend. This is the reference definition of one step; the other backends copy its float operations
# exactly (same operands, same order, each operation rounded on its own).

def laplacian(g, y, x):
    total = 0.0
    for dy, dx, w in KERNEL:
        total = total + w * g[(y + dy) % SIZE][(x + dx) % SIZE]
    return total


def step(a, b, feed, kill):
    new_a = [row[:] for row in a]
    new_b = [row[:] for row in b]
    for y in range(SIZE):
        for x in range(SIZE):
            av = a[y][x]
            bv = b[y][x]
            abb = av * bv * bv
            new_a[y][x] = av + (DA * laplacian(a, y, x) - abb + feed * (1.0 - av)) * DT
            new_b[y][x] = bv + (DB * laplacian(b, y, x) + abb - (kill + feed) * bv) * DT
    return new_a, new_b


def grow_python(starts):
    """starts: [(a, b)] per preset, as lists of rows. Returns the grown fields as one flat list, fields.bin order."""
    out = []
    for (name, feed, kill), (a, b) in zip(PRESETS, starts):
        for _ in range(STEPS):
            a, b = step(a, b, feed, kill)
        for grid in (a, b):
            for row in grid:
                out.extend(row)
    return out


# ---------------------------------------------------------------------------------------------------------------
# numpy backend: all tiles and both fields at once. The fields live in a buffer with a one-cell periodic border, so
# every neighbour term of the Laplacian is a plain shifted slice of the flattened buffer.

def grow_numpy(starts):
    import numpy as np

    T, S, P = len(PRESETS), SIZE, SIZE + 2
    H = T * P * P                       # cells in one field's block (all tiles, with borders)
    g = np.zeros((2, T, P, P))
    for t, (a, b) in enumerate(starts):
        g[0, t, 1:-1, 1:-1] = a
        g[1, t, 1:-1, 1:-1] = b
    ng = np.zeros_like(g)
    lap = np.zeros(2 * H)
    prod = {w: np.empty(2 * H) for _, _, w in KERNEL if w not in (1.0, -1.0)}
    tmp1, tmp2, tmp3 = (np.empty((T, P * P)) for _ in range(3))
    feed = np.array([[f] for _, f, _ in PRESETS])
    kill_feed = np.array([[k + f] for _, f, k in PRESETS])
    lo, hi = P + 1, 2 * H - P - 1       # flat range that covers every inner cell
    lapv = lap[lo:hi]

    def wrap(buf):
        v = buf.reshape(2 * T, P, P)
        v[:, 1:-1, 0] = v[:, 1:-1, -2]
        v[:, 1:-1, -1] = v[:, 1:-1, 1]
        v[:, 0, :] = v[:, -2, :]
        v[:, -1, :] = v[:, 1, :]

    with np.errstate(all="ignore"):
        wrap(g)
        for _ in range(STEPS):
            flat = g.reshape(-1)
            for w, arr in prod.items():
                np.multiply(flat, w, out=arr)
            first = True
            for dy, dx, w in KERNEL:
                off = dy * P + dx
                src = (flat if w in (1.0, -1.0) else prod[w])[lo + off:hi + off]
                if first:               # total = 0.0 + w * g
                    if w == -1.0:
                        np.subtract(0.0, src, out=lapv)
                    else:
                        np.add(src, 0.0, out=lapv)
                    first = False
                elif w == -1.0:         # total + (-1.0 * g) == total - g, exactly
                    np.subtract(lapv, src, out=lapv)
                else:
                    np.add(lapv, src, out=lapv)
            av, bv = flat[:H].reshape(T, -1), flat[H:].reshape(T, -1)
            la, lb = lap[:H].reshape(T, -1), lap[H:].reshape(T, -1)
            nflat = ng.reshape(-1)
            na, nb = nflat[:H].reshape(T, -1), nflat[H:].reshape(T, -1)
            abb = np.multiply(av, bv, out=tmp1)
            np.multiply(abb, bv, out=abb)
            np.multiply(la, DA, out=tmp2)
            np.subtract(tmp2, abb, out=tmp2)
            np.subtract(1.0, av, out=tmp3)
            np.multiply(feed, tmp3, out=tmp3)
            np.add(tmp2, tmp3, out=tmp2)
            if DT != 1.0:
                np.multiply(tmp2, DT, out=tmp2)
            np.add(av, tmp2, out=na)
            np.multiply(lb, DB, out=tmp2)
            np.add(tmp2, abb, out=tmp2)
            np.multiply(kill_feed, bv, out=tmp3)
            np.subtract(tmp2, tmp3, out=tmp2)
            if DT != 1.0:
                np.multiply(tmp2, DT, out=tmp2)
            np.add(bv, tmp2, out=nb)
            g, ng = ng, g
            wrap(g)
    return g[:, :, 1:-1, 1:-1].transpose(1, 0, 2, 3).reshape(-1).tolist()


# ---------------------------------------------------------------------------------------------------------------
# C backend. The source is generated from the constants above, so it cannot drift from them; float literals are
# written in hex, so they are exactly Python's doubles. FP_CONTRACT OFF and -ffp-contract=off forbid fused
# multiply-adds; without -ffast-math the compiler may not reorder float operations (vectorising is fine: each lane
# rounds the same way).

_C_SOURCE = r"""
#include <stdlib.h>
#include <string.h>
#pragma STDC FP_CONTRACT OFF

#define S @SIZE@
#define P (S + 2)

static void wrap(double *g)
{
    for (int y = 1; y <= S; y++) {
        g[y * P] = g[y * P + S];
        g[y * P + S + 1] = g[y * P + 1];
    }
    memcpy(g, g + S * P, P * sizeof(double));
    memcpy(g + (S + 1) * P, g + P, P * sizeof(double));
}

/* Grows one tile in place: ab holds the S*S cells of A then the S*S cells of B, row by row. */
int texgen_grow(double *ab, double feed, double kill, int steps)
{
    double *buf = (double *)calloc(4 * P * P, sizeof(double));
    if (!buf)
        return -1;
    double *a = buf, *b = buf + P * P, *na = buf + 2 * P * P, *nb = buf + 3 * P * P;
    for (int y = 0; y < S; y++) {
        memcpy(a + (y + 1) * P + 1, ab + y * S, S * sizeof(double));
        memcpy(b + (y + 1) * P + 1, ab + S * S + y * S, S * sizeof(double));
    }
    const double kill_feed = kill + feed;
    for (int s = 0; s < steps; s++) {
        wrap(a);
        wrap(b);
        for (int y = 1; y <= S; y++) {
            const double *restrict ar = a + y * P;
            const double *restrict br = b + y * P;
            double *restrict nar = na + y * P;
            double *restrict nbr = nb + y * P;
            for (int x = 1; x <= S; x++) {
                const double av = ar[x], bv = br[x];
                const double lap_a = @LAP_A@;
                const double lap_b = @LAP_B@;
                const double abb = av * bv * bv;
                nar[x] = av + (@DA@ * lap_a - abb + feed * (1.0 - av)) * @DT@;
                nbr[x] = bv + (@DB@ * lap_b + abb - kill_feed * bv) * @DT@;
            }
        }
        double *t = a; a = na; na = t;
        t = b; b = nb; nb = t;
    }
    for (int y = 0; y < S; y++) {
        memcpy(ab + y * S, a + (y + 1) * P + 1, S * sizeof(double));
        memcpy(ab + S * S + y * S, b + (y + 1) * P + 1, S * sizeof(double));
    }
    free(buf);
    return 0;
}

/* PNG scanlines (filter byte 0, then RGB) of the B fields of ntiles tiles laid out as texgen_grow leaves them.
   The colour index is colour() in texgen.py; returns -1 on NaN, where colour() raises. */
int texgen_render(const double *tiles, int ntiles, const unsigned char *pal, int npal, unsigned char *out)
{
    const size_t rowlen = 1 + (size_t)3 * @SCALE@ * S * ntiles;
    for (int y = 0; y < S; y++) {
        unsigned char *row = out + (size_t)y * @SCALE@ * rowlen, *p = row;
        *p++ = 0;
        for (int t = 0; t < ntiles; t++) {
            const double *bv = tiles + (size_t)t * 2 * S * S + S * S + (size_t)y * S;
            for (int x = 0; x < S; x++) {
                double v = bv[x];
                if (v != v)
                    return -1;
                if (0.0 > v)
                    v = 0.0;
                if (1.0 < v)
                    v = 1.0;
                int i = (int)(v * 13.0);
                if (i > npal - 1)
                    i = npal - 1;
                for (int k = 0; k < @SCALE@; k++) {
                    *p++ = pal[3 * i];
                    *p++ = pal[3 * i + 1];
                    *p++ = pal[3 * i + 2];
                }
            }
        }
        for (int k = 1; k < @SCALE@; k++)
            memcpy(row + k * rowlen, row, rowlen);
    }
    return 0;
}
"""

_C_FLAGS = ["-std=c99", "-O3", "-ffp-contract=off", "-fno-fast-math", "-fPIC", "-shared"]


def _c_source():
    def lit(v):
        return "(" + float(v).hex() + ")"

    def lap(row):
        expr = "0.0"
        for dy, dx, w in KERNEL:
            expr = f"({expr} + {lit(w)} * {row}[x + ({dy} * P + {dx})])"
        return expr

    src = _C_SOURCE
    for key, val in (("@SIZE@", str(SIZE)), ("@SCALE@", str(SCALE)), ("@DA@", lit(DA)), ("@DB@", lit(DB)),
                     ("@DT@", lit(DT)), ("@LAP_A@", lap("ar")), ("@LAP_B@", lap("br"))):
        src = src.replace(key, val)
    return src


def _c_selftest(lib):
    """Compares a fresh build with the plain-Python code on a couple of steps and on colour(); run once per build."""
    import ctypes

    rng = Rng(12345)
    a, b = start_grid(rng)
    for y in range(SIZE):               # make A vary too, and put B values on and around every colour boundary
        for x in range(SIZE):
            a[y][x] = a[y][x] - 0.3 * rng.next()
    edges = [-0.5, -0.0, 0.0, 1.0, 1.5, 2.0] + [k / 13.0 for k in range(14)]
    edges += [e + d for e in edges for d in (-1e-12, 1e-12)]
    _, feed, kill = PRESETS[0]
    want_a, want_b = a, b
    for _ in range(3):
        want_a, want_b = step(want_a, want_b, feed, kill)
    n = SIZE * SIZE
    buf = (ctypes.c_double * (2 * n))(*[v for g in (a, b) for row in g for v in row])
    if lib.texgen_grow(buf, feed, kill, 3) != 0:
        return False
    if list(buf) != [v for g in (want_a, want_b) for row in g for v in row]:
        return False
    vals = (edges * (n // len(edges) + 1))[:n]
    buf[n:] = vals
    out = (ctypes.c_ubyte * (SIZE * SCALE * (1 + 3 * SCALE * SIZE)))()
    pal = bytes(c for rgb in PALETTE for c in rgb)
    if lib.texgen_render(buf, 1, pal, len(PALETTE), out) != 0:
        return False
    want = b"".join((b"\x00" + b"".join(bytes(colour(v) * SCALE) for v in vals[y * SIZE:(y + 1) * SIZE])) * SCALE
                    for y in range(SIZE))
    return bytes(out) == want


def _c_kernel():
    """Loads the cached build of the C kernel, building (and self-testing) it first if needed."""
    import ctypes

    src = _c_source()
    cc = os.environ.get("CC", "cc")
    ident = "\0".join([src, cc, *_C_FLAGS, sys.platform, os.uname().machine if hasattr(os, "uname") else ""])
    ident = ident.encode()
    name = "texgen_%08x%08x.so" % (zlib.crc32(ident), zlib.adler32(ident))   # cheap to import, unlike hashlib
    dirs = [os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache", "texgen")]

    def load(path):
        lib = ctypes.CDLL(path)
        dp, ub = ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_ubyte)
        lib.texgen_grow.argtypes = [dp, ctypes.c_double, ctypes.c_double, ctypes.c_int]
        lib.texgen_grow.restype = ctypes.c_int
        lib.texgen_render.argtypes = [dp, ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ub]
        lib.texgen_render.restype = ctypes.c_int
        return lib

    def cached():
        for d in dirs:
            path = os.path.join(d, name)
            if os.path.exists(path):
                try:
                    return load(path)
                except OSError:
                    pass
        return None

    lib = cached()
    if lib is not None:
        return lib
    import subprocess
    import tempfile

    dirs.append(os.path.join(tempfile.gettempdir(), f"texgen-cache-{os.getuid() if hasattr(os, 'getuid') else 0}"))
    lib = cached()
    if lib is not None:
        return lib
    for d in dirs:
        try:
            os.makedirs(d, exist_ok=True)
            fd, tmp = tempfile.mkstemp(suffix=".so", dir=d)
            os.close(fd)
        except OSError:
            continue
        try:
            with open(tmp[:-3] + ".c", "w") as f:
                f.write(src)
            subprocess.run([cc, *_C_FLAGS, "-o", tmp, tmp[:-3] + ".c"], check=True, timeout=120,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            lib = load(tmp)
            if not _c_selftest(lib):
                raise RuntimeError("C kernel does not match the Python reference")
            path = os.path.join(d, name)
            os.replace(tmp, path)
            return lib
        finally:
            for junk in (tmp, tmp[:-3] + ".c"):
                if os.path.exists(junk):
                    os.remove(junk)
    raise RuntimeError("could not build the C kernel")


def grow_c(rng, lib):
    """Grows every tile on its own thread (ctypes lets go of the GIL), starting each one as soon as its start grid
    is drawn, so the next start grid is drawn while it grows. Returns the ctypes buffer, in fields.bin order."""
    import ctypes
    import threading

    n = SIZE * SIZE
    buf = (ctypes.c_double * (len(PRESETS) * 2 * n))()
    codes = [None] * len(PRESETS)

    def run(t, tile, feed, kill):
        codes[t] = lib.texgen_grow(tile, feed, kill, STEPS)

    threads = []
    for t, (_, feed, kill) in enumerate(PRESETS):
        a, b = start_grid(rng)
        tile = (ctypes.c_double * (2 * n)).from_buffer(buf, t * 2 * n * ctypes.sizeof(ctypes.c_double))
        tile[:] = [v for g in (a, b) for row in g for v in row]
        threads.append(threading.Thread(target=run, args=(t, tile, feed, kill)))
        threads[-1].start()
    for th in threads:
        th.join()
    if codes != [0] * len(PRESETS):
        raise MemoryError("C kernel failed")
    return buf


# ---------------------------------------------------------------------------------------------------------------

def colour(v):
    v = min(max(v, 0.0), 1.0)
    i = min(int(v * 13.0), len(PALETTE) - 1)
    return PALETTE[i]


def write_png(path, width, height, raw):
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def scanlines(values):
    """PNG scanlines of the B fields, from the grown fields in fields.bin order."""
    n = SIZE * SIZE
    lines = []
    for y in range(SIZE):
        row = [b"\x00"]
        for t in range(len(PRESETS)):
            base = t * 2 * n + n + y * SIZE
            row.extend(bytes(colour(v) * SCALE) for v in values[base:base + SIZE])
        lines.append(b"".join(row) * SCALE)
    return b"".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default="out")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    rng = Rng(args.seed)
    backend = os.environ.get("TEXGEN_BACKEND", "")
    lib = None
    if backend in ("", "c"):
        try:
            lib = _c_kernel()
        except Exception:
            if backend == "c":
                raise
    if lib is not None:
        buf = grow_c(rng, lib)
        fields = bytes(buf)
        raw = bytearray(SIZE * SCALE * (1 + 3 * SCALE * SIZE * len(PRESETS)))
        pal = bytes(c for rgb in PALETTE for c in rgb)
        import ctypes
        if lib.texgen_render(buf, len(PRESETS), pal, len(PALETTE), (ctypes.c_ubyte * len(raw)).from_buffer(raw)):
            raw = scanlines(list(buf))  # NaN somewhere: let colour() fail the way it always has
        if sys.byteorder != "little":
            fields = struct.pack(f"<{len(buf)}d", *buf)
    else:
        starts = [start_grid(rng) for _ in PRESETS]
        values = None
        if backend in ("", "numpy"):
            try:
                values = grow_numpy(starts)
            except ImportError:
                if backend == "numpy":
                    raise
        if values is None:
            values = grow_python(starts)
        fields = struct.pack(f"<{len(values)}d", *values)
        raw = scanlines(values)
    for name, _, _ in PRESETS:
        print(f"grew {name}")

    with open(os.path.join(args.out, "fields.bin"), "wb") as f:
        f.write(fields)
    write_png(os.path.join(args.out, "tiles.png"), SIZE * SCALE * len(PRESETS), SIZE * SCALE, bytes(raw))
    print(f"wrote {args.out}/tiles.png and {args.out}/fields.bin")


if __name__ == "__main__":
    main()
