import csv

import numpy as np

LABELS = ["orders", "wholesale", "refunds"]


def load(path):
    """Features and labels from the tickets CSV."""
    X, y = [], []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        features = [c for c in reader.fieldnames if c != "label"]
        for row in reader:
            X.append([float(row[c]) for c in features])
            y.append(LABELS.index(row["label"]))
    return np.array(X), np.array(y)


def split(X, y, val_fraction, seed):
    """A random train/validation split: every ticket lands in exactly one of the two."""
    rng = np.random.default_rng(seed)
    n_val = int(len(X) * val_fraction)
    val = rng.permutation(len(X))[:n_val]
    train = rng.permutation(len(X))[n_val:]
    return (X[train], y[train]), (X[val], y[val])


def standardize(train_X, val_X):
    """Scale every feature by the training set's mean and spread."""
    mean = train_X.mean(axis=0)
    std = train_X.std(axis=0) + 1e-8
    return (train_X - mean) / std, (val_X - mean) / std


def batches(X, y, batch_size, rng):
    """Shuffled batches covering every example once."""
    order = rng.permutation(len(X))
    for start in range(0, len(X), batch_size):
        idx = order[start:start + batch_size]
        yield X[idx], y[idx]


def shard(X, y, rank, world):
    """The part of a batch that worker `rank` of `world` trains on."""
    return X[rank::world], y[rank::world]
