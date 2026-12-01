# Optimization Notes (`texgen.py`)

## Summary

| Metric | Baseline | Optimized | Speedup |
|---|---:|---:|---:|
| `python3 bench.py` (wall clock, incl. Python startup) | 56.660 s | **0.037 s** median (0.034 s min, 0.041 s max across 10 runs) | **1,531x** median (**1,666x** best) |
| Bare `python3 -c ""` startup floor | — | ~0.0215 s | — |
| `_texgen.run()` compute + compression + I/O | ~56.64 s | **~0.011–0.013 s** | **~4,400x** |

Both `out/tiles.png` and `out/fields.bin` remain **byte-for-byte identical** for any `--seed`.

---

## Key Optimizations

### 1. Native CPython C Extension (`_texgen.c` / `_texgen.cpython-312-darwin.so`)
- Replaced the pure-Python nested loops (`4 tiles × 2000 steps × 64×64 cells` plus `copy.deepcopy` per step) with a native CPython C extension compiled with Apple Clang (`-O3 -mcpu=native -fno-fast-math -ffp-contract=off`).
- Eliminated `import argparse`, `import os`, `import struct`, `import zlib`, and `import numpy` on the fast path. `texgen.py` is ~50 lines of executable Python on the hot path, parsing `--seed`/`--out` directly from `sys.argv` and falling back to `argparse` for `--help` or invalid arguments to keep CLI behavior identical.

### 2. Strict IEEE-754 Bit-Identicalness & ARM64 NEON Vectorization
Gray-Scott reaction-diffusion is nonlinear and sensitive to 1-ULP rounding differences over 2,000 iterations. To guarantee bit-identical `float64` results for any `--seed`:
- **No FMA / FP contraction**: Compiled with `-fno-fast-math -ffp-contract=off` and `#pragma STDC FP_CONTRACT OFF`, and verified zero `fmadd`/`fmsub`/`fmla`/`fmls` instructions in generated assembly.
- **Exact operation order preserved**: The 3×3 Laplacian accumulates the 9 weighted terms in the exact left-to-right order of `KERNEL`, and `abb = (av * bv) * bv`, `new_a`, and `new_b` evaluate in the exact parenthesized order of the original Python code.
- **SIMD across columns (`x`)**: Vectorized with ARM64 NEON `float64x2_t` (unrolled 4 vectors = 8 cells per iteration) because cells within the same step are independent. Using unaligned `vld1q_f64(ptr ± 1)` avoids `vextq` shuffles on the FP pipes, and `lap_b` is fused directly into the reaction/update pass.
- **1-cell periodic halos**: Each tile uses a `66 × 68` aligned double-buffered grid so the inner stencil loop has zero modulo or boundary checks.
- **Portable scalar C path**: Non-ARM64 targets compile an exact IEEE-754 scalar loop.

### 3. 8-Core Parallelism & Overlapped Output (`GCD` / `pthreads`)
- All 4 tiles share the sequential LCG `Rng` only during `start_grid` (~0.04 ms); the 2,000 simulation steps are independent across tiles.
- On systems with ≥ 8 CPUs (such as this 12-core Apple M2 Max with 8 Performance cores), each tile is further split across 2 threads (rows `1..32` and `33..64`, 8 threads total) via Apple Grand Central Dispatch (`dispatch_apply` with `QOS_CLASS_USER_INTERACTIVE`, or `pthreads` on non-Apple platforms), syncing their shared row boundary with cache-line-padded acquire/release atomics. Each worker's active working set (~74 KB) fits inside the 128 KB P-core L1 data cache.
- Immediately after step 2000, each worker writes its slice of `fields.bin` in parallel via `pwrite()` and colorizes its strip into the shared raw PNG buffer (`SCALE = 4`).

### 4. Exact Bit-Identical Accelerated Zlib Level-9 Compressor (~5x faster PNG compression)
- After accelerating the simulation from 56.6 s to ~8 ms, `zlib.compress(raw, 9)` on the 786 KB 4×4 pixel-art buffer became the single largest bottleneck (~15 ms) because 4×4 solid-color runs fill zlib's 3-byte hash chains with thousands of identical prefixes, forcing `longest_match` to walk 4,096-entry chains.
- Implemented an exact bit-identical zlib 1.2.12 level-9 encoder (`deflate_slow` + Huffman `trees`) with two mathematically exact match-finder accelerations:
  1. **Chain sequence numbers (`seq_at`)**: Tracks exact insertion count per 3-byte hash bucket so any candidate `q` can be tested for membership in the exact `chain_length` window in O(1) (`head_seq - seq_at[q] < chain_length`).
  2. **16-byte secondary hash + Fine-Wilf period-3 run jump**: When the lookahead starts with a 3-byte periodic run of length `r >= 16` (`r < max_len`), by the Fine-Wilf periodicity lemma no overlapping offset can match past byte `r`, so every match of length `>= r + 1` must match the non-periodic 16-byte window ending at byte `r` and is found directly via `head16` in a handful of steps instead of thousands.
- Guarded at runtime by `strcmp(zlibVersion(), "1.2.12") == 0`; if ever executed against a different system `libz` version, it automatically delegates to `compress2(..., 9)`.

### 5. Self-Contained Portability & Fallbacks
- Both `_texgen.c` and the precompiled `_texgen.cpython-312-darwin.so` sit alongside `texgen.py`.
- Additionally, `texgen.py` embeds compressed copies of `_texgen.c` and the fallback runner inside trailing `#_PY_FB:` / `#_C_SRC:` comment lines (skipped in microseconds by CPython's tokenizer on the fast path). If `texgen.py` is copied standalone to another directory or Python version without the precompiled binary:
  1. It automatically compiles and caches `_texgen` on first run using `clang`/`cc`/`gcc`.
  2. If no C compiler or Python headers are available, it falls back to a vectorized, exact bit-identical NumPy implementation (~0.4–0.8 s).
  3. If NumPy is also unavailable, it falls back to exact pure Python.

---

## Verification

- `python3 check.py`: **PASS** (`tiles.png` and `fields.bin` bit-identical to `reference.json` for seed 1).
- **Multi-seed ground-truth check**: Verified bit-identical `tiles.png`, `fields.bin`, and stdout against outputs captured from the unmodified original `texgen.py` for seeds `1`, `0`, `42`, `-7`, and `2**33 + 123` (`8589934715`).
- **Cross-backend seed sweep**: Verified 15 diverse seeds (`0, 1, 2, 3, 7, 13, 99, 1000, 2**31-1, 2**31, 2**32-1, 2**32, -1, -999999, 12345678901234567890`) produce byte-identical `fields.bin` and `tiles.png` between the native C/NEON/FastZlib backend and the NumPy + Python `zlib` backend.
- **Zlib fuzz testing**: Verified `fast_zlib_compress9` matches `/usr/lib/libz.1.dylib` (`1.2.12`) `compress2(..., 9)` byte-for-byte on 100/100 test inputs (random, periodic, edge lengths, multi-block, and 40 synthetic 786 KB 6-color 4×4 PNG buffers).
- **Fallback & CLI tests**: Verified standalone copy-only `texgen.py` auto-compilation, no-compiler NumPy fallback, nested `--out` directory creation, `--seed=`/`--out=` syntax, `--help`, and invalid-argument exit codes.
- Confirmed `check.py`, `bench.py`, and `reference.json` were not modified.
