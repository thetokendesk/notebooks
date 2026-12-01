# Bugs in tinytrain

Eight bugs, ordered roughly by how much they distort what the run tells you, plus one latent issue (#9) that does not
trigger with today's data. I confirmed each one by running the unchanged code with the fix swapped in, one at a time,
in memory (see NOTES.md for how). The unit tests all pass with every bug present; see the end for why.

**Net effect on today's run.** `python3 train.py` prints `validation accuracy 0.929  macro-F1 0.914`, but that is
measured on the **training** set (#2). The same checkpoint scores 0.923 / 0.908 on the tickets it never trained on.
With all eight fixes, the printed number is honest: 0.938 / 0.920 on a clean held-out set. That is one seed on 480
tickets, so treat differences of about a point as noise. The real gain is that the reported number now means what it
says.

---

## 1. The train/validation split leaks: 80% of validation tickets are also training tickets
**File:** `tinytrain/data.py:24-25`

```python
val = rng.permutation(len(X))[:n_val]
train = rng.permutation(len(X))[n_val:]
```

**What goes wrong:** The code calls `rng.permutation` twice, so `val` and `train` come from two unrelated shuffles.
With the real data, 385 of the 480 validation tickets (80%) are also in the training set. Another 385 tickets (16% of
the data) are in neither set, so they are never used. Validation loss and accuracy are therefore largely measured on
training data. That inflates the reported accuracy and corrupts early stopping and checkpoint selection, which both
run on validation loss. The docstring promises that "every ticket lands in exactly one of the two", and the code does
not do that.

**Fix:** Shuffle once and slice the same permutation:
```python
perm = rng.permutation(len(X))
val, train = perm[:n_val], perm[n_val:]
```

## 2. The final "validation" accuracy and macro-F1 are computed on the training set
**File:** `train.py:68-69`

```python
pred = model.predict(train_X)
print(f"validation accuracy {accuracy(train_y, pred):.3f}  macro-F1 {macro_f1(train_y, pred, len(LABELS)):.3f}")
```

**What goes wrong:** The headline number the README promises ("prints validation accuracy and macro-F1") is the
model's score on the data it was trained on, labelled as validation. With everything else fixed, this line prints
0.949 / 0.940; the real held-out score is 0.938 / 0.920.

**Fix:**
```python
pred = model.predict(val_X)
print(f"validation accuracy {accuracy(val_y, pred):.3f}  macro-F1 {macro_f1(val_y, pred, len(LABELS)):.3f}")
```

## 3. Dropout stays on during evaluation and prediction
**File:** `tinytrain/model.py:26`

```python
if self.training or self.dropout > 0:
```

**What goes wrong:** `predict_proba` sets `training = False`, but `dropout > 0` is still true (DROPOUT = 0.2), so the
`or` lets dropout run anyway. Every evaluation and every prediction randomly zeroes 20% of hidden units. Two calls to
`predict_proba` on the same input give probabilities that differ by up to 0.44. So:
- the per-epoch validation loss and accuracy are noisy;
- early stopping and "best checkpoint" are chosen on that noise. With only this bug fixed, the run trains to epoch 30
  and picks epoch 26, instead of stopping at 22 with epoch 16;
- the final reported accuracy and F1 are random, and so are production predictions from the checkpoint;
- each evaluation also draws from the replica's random generator, which shifts the training dropout masks after it.

**Fix:** `if self.training and self.dropout > 0:`

## 4. `broadcast` does nothing, so the replicas never start from (or stay at) the same weights
**File:** `tinytrain/ddp.py:18`

```python
for p, s in zip(replica.params(), source):
    p = s.copy()
```

**What goes wrong:** `p = s.copy()` only rebinds the loop variable; the replica's arrays are never touched. Each of
the 4 replicas keeps its own random init from `make_model(seed + rank)`. Right after construction they differ from
replica 0 by up to about 1.6 per weight. Because every replica then applies the same averaged update to *different*
weights, they never converge (still about 1.7 apart at the end of training). Each step averages gradients taken at 4
different points in weight space, which is not the gradient of the model being trained. Only replica 0 is evaluated
and saved, so the docstring's promise that "the replicas stay identical" is false.

**Fix:** Copy in place: `p[...] = s`. It must be in place, not `replica.W1 = s.copy()`, because each `SGD` holds
references to the replica's original arrays.

## 5. The all-reduce drops the last worker's gradient but still divides by the full world size
**File:** `tinytrain/ddp.py:27`

```python
averaged = [sum(grads[r][i] for r in range(self.world - 1)) / self.world for i in range(len(grads[0]))]
```

**What goes wrong:** `range(self.world - 1)` sums workers 0–2 only, and the result is divided by 4. Every step
ignores worker 3's quarter of the batch (16 of 64 tickets) and shrinks the gradient to about ¾. That is the same as a
smaller batch with a 25%-lower learning rate. Measured on a real batch, the averaged gradient's projection on the true
batch gradient is 0.78–0.84 instead of 1.0, with an absolute error of up to 0.19 per entry.

**Fix:** `sum(grads[r][i] for r in range(self.world)) / self.world`. After the fix, the averaged gradient matches the
full-batch gradient to 1e-16.

## 6. Weight decay has the wrong sign: it grows the weights instead of shrinking them
**File:** `tinytrain/optim.py:17`

```python
g = g - self.weight_decay * p
```

**What goes wrong:** The L2 penalty `½·wd·‖p‖²` has gradient `+wd·p`. Subtracting it pushes every weight *away* from
zero each step, so it works against regularisation. With a zero gradient, wd = 0.1 and lr = 1, `p = [1, -2]` becomes
`[1.1, -2.2]` instead of `[0.9, -1.8]`. At WEIGHT_DECAY = 1e-4 the effect on today's short run is small, but it is
backwards and grows with longer training or a larger decay.

**Fix:** `g = g + self.weight_decay * p`

## 7. The learning-rate schedule uses examples instead of steps, so the LR never decays
**File:** `train.py:47`

```python
total_steps = EPOCHS * len(train_X)
```

**What goes wrong:** `lr_at` decays the learning rate to zero at `total_steps`, but `total_steps` is set to
30 × 1920 = 57,600, while the run only takes 30 × 30 = 900 optimizer steps. The cosine schedule only gets 1.5% of the
way through, so the LR is still 0.04997 (of 0.05) at the last step instead of 0, and 0.04999 instead of 0.0273
halfway through. The run never gets the low-LR phase that the schedule exists for. `steps_per_epoch` is computed on
the line above and never used. With today's settings, early stopping (#1, #3) ends the run before this matters much,
but it matters on any run that trains longer.

**Fix:** `total_steps = EPOCHS * steps_per_epoch`

## 8. Macro-F1 silently leaves out classes that are never predicted
**File:** `tinytrain/metrics.py:11`

```python
for c in np.unique(y_pred):
```

**What goes wrong:** The loop only visits classes that appear in the predictions. A class the model never predicts
(F1 = 0) is dropped from the average instead of counting as 0, and the `n_classes` argument is ignored. Macro-F1
exists to catch exactly that failure: a router that never sends anything to `refunds` (the 16% minority class).
Example: true `[0,1,2,2]` with predicted `[0,0,0,0]` gives 0.400; the correct macro-F1 is 0.133. True `[0,1,2,2]` with
predicted `[0,1,1,1]` gives 0.750; the correct value is 0.500. Today's model predicts all three classes, so the printed
number happens to be unaffected.

**Fix:** `for c in range(n_classes):`

---

## 9. (Latent, does not trigger today) Uneven shards are averaged as if they were equal
**File:** `tinytrain/ddp.py:27` together with `tinytrain/data.py:46`

**What goes wrong:** Each worker returns the *mean* gradient over its own shard, and the all-reduce averages those
means equally. That equals the batch gradient only when every shard is the same size. Today it always is: 1920
training tickets = 30 full batches of 64, and 64 = 4 × 16. If the data size changes so the last batch is not a
multiple of 4, small shards are over-weighted. A shard can even be empty (batch < 4): it contributes a zero gradient
and a NaN loss, which `dp.step` returns. With a 5-ticket batch (shards of 2, 1, 1, 1), the averaged gradient is off by
up to 0.44 per entry.

**Fix:** Weight each worker by its shard size: `sum(len_r * g_r) / len(batch)`, skipping empty shards. Or drop or pad
the last partial batch (`drop_last`), which is what real DDP setups usually do.

---

## Why the tests did not catch these
All 8 tests pass with every bug above present:
- `test_split_sizes` checks only the sizes, not that train and validation are disjoint (#1).
- `test_data_parallel_runs` checks only that the loss is finite. It never checks that replicas are identical after
  `__init__` and after `step` (#4), or that the averaged gradient equals the full-batch gradient (#5).
- `test_sgd_moves_downhill` uses `weight_decay=0.0` (#6).
- `test_gradients_match_finite_differences` uses `dropout=0.0`, and nothing checks that `predict_proba` is
  deterministic (#3).
- `test_metrics` only tests perfect predictions, never a class that goes unpredicted (#8).
- Nothing tests `train.py` (#2, #7).

Adding one assertion per item above would pin each fix.
