# Review Notes

## Verification approach
- No workspace source files were modified (`train.py`, `tinytrain/*`, `tests/*`, `data/*` remain untouched).
- Each bug was verified quantitatively using read-only Python checks against `data/tickets.csv` and by applying the proposed fixes in an isolated temporary directory copy to verify end-to-end behavior.
- Gradient math in `MLP.loss_and_grads` was verified against central finite differences across all parameters both without dropout and with `dropout = 0.3` (holding the RNG state fixed across perturbations; max error `1.57e-11`), confirming the forward/backward equations themselves are exact once the `or`/`and` dropout guard is fixed.
- The weighted `DataParallel.step` fix (Bug 9) was verified against single-model full-batch `loss_and_grads` for batch sizes `64`, `6`, `2`, and `1` with `world = 4` (loss error `0.0`, max gradient error `<= 1.1e-16`, all replicas identical).

## Observed training run (unmodified vs. temp fixed copy)
- **Unmodified code:** Runs 22 epochs before early stopping (epoch 1 val loss `0.8032`, val acc `0.671`; best epoch 16 val loss `0.2768`, val acc `0.927`; prints `validation accuracy 0.929  macro-F1 0.914` computed on `train_X`/`train_y` with active dropout and 80.2% train/val overlap).
- **Isolated fixed copy (Bugs 1–8 applied):** Converges much faster and cleanly without leakage (epoch 1 val loss `0.3051`, val acc `0.917`; best epoch 3 val loss `0.2492`, val acc `0.938`; early-stops at epoch 9; prints `validation accuracy 0.938  macro-F1 0.920` on `val_X`/`val_y`, matching the saved best checkpoint exactly).

## Scope choices & non-bug observations
The following items were inspected and intentionally **not** listed as bugs in `BUGS.md`:
1. **Standardization statistics not stored in `checkpoint.npz` (`train.py:29-36`):** `save_checkpoint` saves only the 4 model weight arrays, not the feature `mean` and `std` from `standardize`. Within `train.py` this does not break training, evaluation, or reporting (since `val_X` is standardized in memory before evaluation), though production inference on raw embeddings would also need the saved `mean`/`std`.
2. **L2 weight decay applied to biases (`tinytrain/optim.py:16-17`):** `SGD` applies weight decay to all parameters passed to it (including `b1` and `b2`). This matches standard PyTorch `torch.optim.SGD` behavior and the class docstring, so only the inverted sign (`-` instead of `+`) is reported as a bug.
3. **`np.load` without context manager (`train.py:34`):** `load_checkpoint` opens `checkpoint.npz` via `saved = np.load(path)` without `with np.load(path) as saved:`. Minor resource-cleanup detail; does not affect correctness.
4. **Why `tests/test_tinytrain.py` passes all 8 tests despite the bugs:** Each existing test avoids triggering the corresponding bug (`test_split_sizes` checks lengths only, not disjointness/coverage; `test_gradients_match_finite_differences` uses `dropout=0.0` and does not test eval determinism; `test_sgd_moves_downhill` uses `weight_decay=0.0`; `test_data_parallel_runs` only checks `np.isfinite(loss)`; `test_metrics` predicts all 3 classes; `train.py` is untested).
