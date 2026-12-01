# texgen speed-up: notes

## Result

`python3 bench.py`: about **0.07 s** per run (five runs: 0.068–0.070 s). The original took **56.1 s** on this
machine (timed once, same command), so this is roughly 800× faster. The first run on a machine takes about 0.35 s,
because it also builds the C kernel once (see below).

Output is byte-for-byte the same. Checked with:
- `python3 check.py` (seed 1): PASS.
- My own comparison against the original script's output for seeds 0, 2, 7, 99991 and -3. All three backends
  match: C on all five, numpy on five, plain Python on seed 2 (it takes a minute per seed).

The command line is unchanged: `python3 texgen.py [--seed N] [--out DIR]`, with the same stdout lines.
check.py, bench.py and reference.json are untouched.

## What changed

1. **The simulation runs in C.** At import, texgen.py generates a small C kernel from its own constants (`SIZE`,
   `KERNEL`, `DA`, `DB`, `DT`, `SCALE`), so the C code can't drift from them. Float literals are written in hex, so
   they are exactly Python's doubles. The kernel is compiled with the system `cc` (or `$CC`), loaded through ctypes,
   and cached in `.cache/texgen/texgen_<hash>.so` next to the script. `.cache/` was already in `.gitignore`. The
   hash covers the source, compiler, flags and platform, and the cache falls back to a temp directory if that folder
   can't be written. It also draws the PNG scanlines, mirroring `colour()`.
2. **The four tiles grow at the same time**, one thread each. ctypes releases the GIL during the call. Only
   `start_grid` uses the RNG, so the start grids are drawn in the same order as before, and each tile starts growing
   as soon as its own grid is drawn.
3. **Nothing slow is imported on the normal path.** No numpy, hashlib, subprocess or tempfile unless a build is
   needed.

## How it stays bit-identical

- Every float operation is the plain-Python one, with the same operands, in the same order, each rounded on its own:
  `total = 0.0`, then `+ w*g` for each kernel term in `KERNEL` order, then the same reaction expressions. The
  leading `0.0 +` is kept on purpose: it turns a `-0.0` first term into `+0.0`, as Python does.
- No fused multiply-add: `#pragma STDC FP_CONTRACT OFF` plus `-ffp-contract=off`. clang contracts by default,
  which would change results. There's no `-ffast-math` either, so the compiler may not reorder float operations.
  Vectorising is fine, because each SIMD lane rounds exactly like a scalar operation.
- The only rewrites are exact identities: `-1.0*g` is `-g`, `t + (-g)` is `t - g`, and `x * DT` with `DT == 1.0`
  is `x`.
- **Self-test on every build:** a fresh build must reproduce the plain-Python `step()` bit for bit over three steps,
  and `colour()` on values around every colour boundary, before it is cached. Otherwise it is thrown away and the
  numpy backend runs instead. This protects against a compiler that ignores the flags.
- The PNG is still `zlib.compress(raw, 9)` on the same scanline bytes, so the compressed stream is identical.

## Fallbacks (choices I made, since nobody could be asked)

- No C compiler, or the build/self-test fails: a **numpy** backend (all tiles and both fields batched; ~0.4 s).
  Same operation order. Its periodic borders are handled with a one-cell halo, so each Laplacian term is a shifted
  slice.
- No numpy either: the original **plain-Python** code (about a minute). Only `copy.deepcopy` became row copies,
  which is the same thing here, since every cell is overwritten.
- `TEXGEN_BACKEND=c|numpy|python` forces a backend. I used it to test the fallbacks; it's also handy for checking a
  new machine.
- A NaN in B would make the original crash in `colour()`. The C path then hands over to `colour()`, so it fails the
  same way.

## Where the remaining ~70 ms goes (measured)

About 20 ms is Python itself starting up (outside our control with `python3 texgen.py`), ~15 ms is
`zlib.compress(..., 9)` (needed for identical PNG bytes), ~18 ms is the simulation (4 tiles in parallel, ~16 ms
per tile), ~5 ms is imports and the rest is the start grids and file writing.

Further ideas I did not do, given the time limit:
- Split each tile over 2–3 threads with a per-step barrier (the machine has 12 cores).
- Precompute `0.05*g` and `0.2*g` once per cell, so the stencil needs 2 multiplies per field instead of 8.

Either might take the simulation from ~18 ms to ~6–12 ms.

## Housekeeping

`.cache/texgen/` holds the compiled kernel. Deleting it is safe: the next run rebuilds it. `.cache/tg/` holds my
scratch test scripts and reference outputs (gitignored, safe to delete).
