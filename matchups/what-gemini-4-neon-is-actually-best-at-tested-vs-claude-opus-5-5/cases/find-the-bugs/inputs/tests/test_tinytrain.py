import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tinytrain.data import batches, shard, split
from tinytrain.ddp import DataParallel
from tinytrain.metrics import accuracy, macro_f1
from tinytrain.model import MLP
from tinytrain.optim import SGD, lr_at


def test_split_sizes():
    X = np.arange(100).reshape(50, 2).astype(float)
    y = np.arange(50) % 3
    (tx, ty), (vx, vy) = split(X, y, 0.2, seed=0)
    assert len(tx) == 40 and len(vx) == 10


def test_batches_cover_everything():
    X = np.arange(10).reshape(10, 1)
    y = np.arange(10)
    seen = np.concatenate([yb for _, yb in batches(X, y, 3, np.random.default_rng(0))])
    assert sorted(seen) == list(range(10))


def test_shards_cover_the_batch():
    X = np.arange(8).reshape(8, 1)
    y = np.arange(8)
    parts = [shard(X, y, r, 4)[1] for r in range(4)]
    assert sorted(np.concatenate(parts)) == list(range(8))


def test_gradients_match_finite_differences():
    rng = np.random.default_rng(0)
    model = MLP([5, 7, 3], seed=1, dropout=0.0)
    X = rng.normal(size=(6, 5))
    y = np.array([0, 1, 2, 1, 0, 2])
    _, grads = model.loss_and_grads(X, y)
    for p, g in zip(model.params(), grads):
        i = np.unravel_index(np.argmax(np.abs(g)), g.shape)
        old = p[i]
        p[i] = old + 1e-5
        up, _ = model.loss_and_grads(X, y)
        p[i] = old - 1e-5
        down, _ = model.loss_and_grads(X, y)
        p[i] = old
        assert abs((up - down) / 2e-5 - g[i]) < 1e-6


def test_warmup_then_decay():
    assert lr_at(0, 100, 1.0, 10) == 0.1
    assert lr_at(9, 100, 1.0, 10) == 1.0
    assert lr_at(100, 100, 1.0, 10) < 1e-9


def test_sgd_moves_downhill():
    p = np.array([1.0, -2.0])
    opt = SGD([p], momentum=0.0, weight_decay=0.0)
    opt.step([np.array([0.5, -0.5])], lr=0.1)
    assert np.allclose(p, [0.95, -1.95])


def test_data_parallel_runs():
    dp = DataParallel(lambda s: MLP([4, 6, 3], s, 0.0), 2, seed=0)
    opts = [SGD(r.params()) for r in dp.replicas]
    X = np.random.default_rng(0).normal(size=(8, 4))
    loss = dp.step(X, np.array([0, 1, 2, 0, 1, 2, 0, 1]), opts, 0.1)
    assert np.isfinite(loss)


def test_metrics():
    y = np.array([0, 1, 2, 2])
    assert accuracy(y, np.array([0, 1, 2, 1])) == 0.75
    assert abs(macro_f1(y, np.array([0, 1, 2, 2]), 3) - 1.0) < 1e-12


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print("ok", t.__name__)
    print(f"{len(tests)} passed")
