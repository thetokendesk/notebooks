"""Trains the ticket router: python3 train.py"""
import math

import numpy as np

from tinytrain.data import LABELS, batches, load, split, standardize
from tinytrain.ddp import DataParallel
from tinytrain.metrics import accuracy, macro_f1
from tinytrain.model import MLP
from tinytrain.optim import SGD, lr_at

WORKERS = 4
BATCH = 64
EPOCHS = 30
BASE_LR = 0.05
WARMUP_STEPS = 50
WEIGHT_DECAY = 1e-4
DROPOUT = 0.2
PATIENCE = 6
HIDDEN = 32


def evaluate(model, X, y):
    p = model.predict_proba(X)
    loss = float(-np.log(p[np.arange(len(y)), y] + 1e-12).mean())
    return loss, accuracy(y, p.argmax(axis=1))


def save_checkpoint(model, path):
    np.savez(path, *model.params())


def load_checkpoint(model, path):
    saved = np.load(path)
    for i, p in enumerate(model.params()):
        p[...] = saved[f"arr_{i}"]


def main():
    X, y = load("data/tickets.csv")
    (train_X, train_y), (val_X, val_y) = split(X, y, val_fraction=0.2, seed=0)
    train_X, val_X = standardize(train_X, val_X)

    dp = DataParallel(lambda s: MLP([train_X.shape[1], HIDDEN, len(LABELS)], s, DROPOUT), WORKERS, seed=0)
    optimizers = [SGD(replica.params(), momentum=0.9, weight_decay=WEIGHT_DECAY) for replica in dp.replicas]
    steps_per_epoch = math.ceil(len(train_X) / BATCH)
    total_steps = EPOCHS * len(train_X)
    rng = np.random.default_rng(1)

    best, bad, step = math.inf, 0, 0
    for epoch in range(EPOCHS):
        for xb, yb in batches(train_X, train_y, BATCH, rng):
            dp.step(xb, yb, optimizers, lr_at(step, total_steps, BASE_LR, WARMUP_STEPS))
            step += 1
        val_loss, val_acc = evaluate(dp.replicas[0], val_X, val_y)
        print(f"epoch {epoch + 1:2d}  val loss {val_loss:.4f}  val acc {val_acc:.3f}")
        if val_loss < best:
            best, bad = val_loss, 0
            save_checkpoint(dp.replicas[0], "checkpoint.npz")
        else:
            bad += 1
            if bad >= PATIENCE:
                print("stopping early")
                break

    model = MLP([train_X.shape[1], HIDDEN, len(LABELS)], seed=0, dropout=DROPOUT)
    load_checkpoint(model, "checkpoint.npz")
    pred = model.predict(train_X)
    print(f"validation accuracy {accuracy(train_y, pred):.3f}  macro-F1 {macro_f1(train_y, pred, len(LABELS)):.3f}")


if __name__ == "__main__":
    main()
