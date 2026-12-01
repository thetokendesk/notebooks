# Bugs in `tinytrain`

Nine bugs were found across `tinytrain` and `train.py`: eight actively corrupt training, evaluation, or reporting on the current `train.py` run, and one is an edge-case bug in `DataParallel.step` triggered whenever a batch size is not divisible by `world`.

---

## 1. Train/validation data leakage and dropped examples in `split`

- **File and line:** `tinytrain/data.py`, lines 24–25
- **Code:**
  ```python
  val = rng.permutation(len(X))[:n_val]
  train = rng.permutation(len(X))[n_val:]
  ```
- **What goes wrong:** `rng.permutation(len(X))` is called twice, producing two independent random permutations instead of partitioning a single permutation. As a result:
  - Roughly `1 - val_fraction` (~80%) of validation examples also appear in the training set, leaking validation data into training and inflating validation metrics. On `data/tickets.csv` (`N = 2400`, `val_fraction = 0.2`, `seed = 0`), **385 of 480 validation tickets (80.2%)** are also in `train`.
  - Roughly `val_fraction * (1 - val_fraction)` (~16%) of the dataset is dropped from both splits (**385 of 2400 tickets** appear in neither `train` nor `val`).
  - Violates the docstring guarantee that *"every ticket lands in exactly one of the two."*
- **Fix:** Permute once and slice `val` and `train` from the same permutation:
  ```python
  perm = rng.permutation(len(X))
  val = perm[:n_val]
  train = perm[n_val:]
  ```

---

## 2. Dropout remains active during evaluation and inference

- **File and line:** `tinytrain/model.py`, line 26
- **Code:**
  ```python
  if self.training or self.dropout > 0:
  ```
- **What goes wrong:** The boolean operator is `or` instead of `and`. Whenever `self.dropout > 0` (in `train.py`, `DROPOUT = 0.2`), the condition still evaluates to `True` even when `predict_proba` sets `self.training = False`. Consequently:
  - Random hidden units are dropped and rescaled during validation (`evaluate`) and final prediction (`predict`), making evaluation noisy and non-deterministic (on `data/tickets.csv`, consecutive `predict_proba` calls on the same inputs differ in predicted probabilities by up to `~0.32`).
  - Noisy validation loss corrupts best-checkpoint selection and early stopping decisions.
  - Conversely, when `self.training` is `True` and `self.dropout == 0.0`, it unnecessarily allocates an all-ones mask and advances `self.rng`.
- **Fix:** Use `and` so dropout is only applied during training with a positive dropout rate:
  ```python
  if self.training and self.dropout > 0:
  ```

---

## 3. Weight decay has the inverted sign (grows weights instead of decaying them)

- **File and line:** `tinytrain/optim.py`, line 17
- **Code:**
  ```python
  g = g - self.weight_decay * p
  ```
- **What goes wrong:** For L2 regularization $\mathcal{L}_{\text{reg}} = \mathcal{L} + \frac{\lambda}{2}\|p\|_2^2$, the gradient with respect to $p$ is $g + \lambda p$, so subtracting `lr * v` shrinks $p$ toward zero. Because line 17 subtracts `self.weight_decay * p` instead of adding it, the update `p -= lr * v` **adds** `+lr * weight_decay * p` (amplified by momentum), pushing parameters *away* from zero rather than regularizing them. For example, starting from `p = [1.0, -2.0]` with zero gradient, `weight_decay = 0.1`, `momentum = 0.0`, and `lr = 1.0`, `SGD.step` produces `[1.1, -2.2]` instead of `[0.9, -1.8]`.
- **Fix:** Add the weight decay term to the gradient:
  ```python
  g = g + self.weight_decay * p
  ```

---

## 4. `DataParallel.broadcast` is a no-op; workers start and stay with different weights

- **File and line:** `tinytrain/ddp.py`, line 18
- **Code:**
  ```python
  for replica in self.replicas[1:]:
      for p, s in zip(replica.params(), source):
          p = s.copy()
  ```
- **What goes wrong:** `p = s.copy()` only rebinds the local loop variable `p`; it never writes into `replica`'s underlying NumPy parameter arrays (`W1`, `b1`, `W2`, `b2`). Because each replica is initialized with a different seed (`seed + rank`), workers `1..world-1` keep completely different random weights from worker `0` (max `|W1|` difference `~1.6` right after `__init__`) and never synchronize. During training, gradients computed at four unrelated points in weight space are averaged together and applied to four different models, breaking the core data-parallel invariant.
- **Fix:** Copy into each replica's parameter arrays in place:
  ```python
  for replica in self.replicas[1:]:
      for p, s in zip(replica.params(), source):
          p[...] = s
  ```

---

## 5. `DataParallel.step` drops the last worker's gradients while still dividing by `world`

- **File and line:** `tinytrain/ddp.py`, line 27
- **Code:**
  ```python
  averaged = [sum(grads[r][i] for r in range(self.world - 1)) / self.world for i in range(len(grads[0]))]
  ```
- **What goes wrong:** Summing over `range(self.world - 1)` excludes the last worker (`rank == self.world - 1`) from the gradient all-reduce even though its shard was computed on line 24, while still dividing by `self.world`. With `WORKERS = 4`:
  - 25% of every training batch (worker 3's shard) is completely ignored in weight updates.
  - The remaining workers' gradients are systematically scaled down by `(world - 1) / world` (`3/4 = 0.75`), reducing the effective learning rate on data gradients relative to weight decay.
- **Fix:** Sum over all `self.world` workers (or weight by shard size; see Bug 9 below):
  ```python
  averaged = [sum(grads[r][i] for r in range(self.world)) / self.world for i in range(len(grads[0]))]
  ```

---

## 6. `macro_f1` omits unpredicted classes, inflating reported macro-F1

- **File and line:** `tinytrain/metrics.py`, line 11
- **Code:**
  ```python
  def macro_f1(y_true, y_pred, n_classes):
      """F1 for each class, averaged with every class counted equally."""
      scores = []
      for c in np.unique(y_pred):
  ```
- **What goes wrong:** Iterating over `np.unique(y_pred)` ignores `n_classes` and skips any class that the model never predicts instead of giving it an F1 score of `0.0`. A degenerate model that never predicts a minority class (such as `refunds`) has that class excluded from the average rather than penalized. For instance, predicting only class `0` on a balanced 3-class dataset reports `macro_f1 = 0.500` instead of the true `0.167`. (If `y_pred` is empty, `np.mean([])` also returns `nan`.)
- **Fix:** Iterate over all `n_classes`:
  ```python
  for c in range(n_classes):
  ```

---

## 7. Cosine learning-rate schedule uses example count instead of step count (`total_steps` is 64x too large)

- **File and line:** `train.py`, line 47
- **Code:**
  ```python
  steps_per_epoch = math.ceil(len(train_X) / BATCH)
  total_steps = EPOCHS * len(train_X)
  ```
- **What goes wrong:** `steps_per_epoch` (`30`) is computed on line 46 and never used; line 47 multiplies `EPOCHS` (`30`) by `len(train_X)` (`1920`) instead of `steps_per_epoch`, setting `total_steps = 57,600` instead of `900`. Because training takes at most `900` optimizer steps (`step` from `0` to `899`), the cosine decay barely moves: at the final step (`step = 899`), `lr_at` still returns `0.04997` (**99.95%** of `BASE_LR = 0.05`) instead of decaying smoothly toward `0.0` (`~1.7e-7`).
- **Fix:** Multiply `EPOCHS` by `steps_per_epoch`:
  ```python
  total_steps = EPOCHS * steps_per_epoch
  ```

---

## 8. Final evaluation runs on the training set while reporting it as validation metrics

- **File and line:** `train.py`, lines 68–69
- **Code:**
  ```python
  pred = model.predict(train_X)
  print(f"validation accuracy {accuracy(train_y, pred):.3f}  macro-F1 {macro_f1(train_y, pred, len(LABELS)):.3f}")
  ```
- **What goes wrong:** After loading the best checkpoint from `checkpoint.npz`, `train.py` computes predictions, accuracy, and macro-F1 on `train_X` and `train_y` (the training set) but prints them labeled as `validation accuracy` and `macro-F1`, misreporting in-sample training performance as held-out validation performance.
- **Fix:** Predict and score on `val_X` and `val_y`:
  ```python
  pred = model.predict(val_X)
  print(f"validation accuracy {accuracy(val_y, pred):.3f}  macro-F1 {macro_f1(val_y, pred, len(LABELS)):.3f}")
  ```

---

## 9. `DataParallel.step` misweights uneven shards and produces `NaN` on empty shards

- **File and line:** `tinytrain/ddp.py`, lines 21–30
- **Code:**
  ```python
  def step(self, X, y, optimizers, lr):
      losses, grads = [], []
      for rank, replica in enumerate(self.replicas):
          Xs, ys = shard(X, y, rank, self.world)
          loss, g = replica.loss_and_grads(Xs, ys)
          losses.append(loss)
          grads.append(g)
      averaged = [sum(grads[r][i] for r in range(self.world - 1)) / self.world for i in range(len(grads[0]))]
      for opt in optimizers:
          opt.step(averaged, lr)
      return sum(losses) / self.world
  ```
- **What goes wrong:** Even after fixing `range(self.world - 1)` (Bug 5), averaging worker losses and gradients with equal weight `1 / self.world` assumes every shard has the same size. `tinytrain.data.batches` does not drop the final partial batch, so whenever `len(X)` is not divisible by `self.world` (note: in the current `train.py` run `len(train_X) = 1920`, `BATCH = 64`, `WORKERS = 4`, so every batch happens to divide evenly, but changing dataset size or `BATCH` triggers this):
  - If `len(X) >= self.world` and `len(X) % self.world != 0` (e.g., 6 examples across 4 workers → shard sizes 2, 2, 1, 1), examples in smaller shards receive higher weight than examples in larger shards, biasing both the gradient and returned loss away from the true batch mean.
  - If `len(X) < self.world` (e.g., final batch of 1–3 examples across 4 workers), idle workers receive empty shards (`len(Xs) == 0`), causing `MLP.loss_and_grads` to return `loss = nan` (mean of an empty slice), poisoning the returned loss with `NaN` and diluting the averaged gradient by `len(X) / self.world`.
- **Fix:** Skip empty shards and weight each non-empty worker's loss and gradients by `len(Xs) / len(X)` (which also resolves Bug 5):
  ```python
  def step(self, X, y, optimizers, lr):
      n = len(X)
      total_loss = 0.0
      averaged = [np.zeros_like(p) for p in self.replicas[0].params()]
      for rank, replica in enumerate(self.replicas):
          Xs, ys = shard(X, y, rank, self.world)
          if len(Xs) == 0:
              continue
          loss, g = replica.loss_and_grads(Xs, ys)
          weight = len(Xs) / n
          total_loss += weight * loss
          for i, gi in enumerate(g):
              averaged[i] += weight * gi
      for opt in optimizers:
          opt.step(averaged, lr)
      return total_loss
  ```
  *(Requires `import numpy as np` at the top of `tinytrain/ddp.py`.)*
