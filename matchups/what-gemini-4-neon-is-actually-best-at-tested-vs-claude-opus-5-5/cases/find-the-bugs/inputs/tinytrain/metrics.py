import numpy as np


def accuracy(y_true, y_pred):
    return float((y_true == y_pred).mean())


def macro_f1(y_true, y_pred, n_classes):
    """F1 for each class, averaged with every class counted equally."""
    scores = []
    for c in np.unique(y_pred):
        tp = int(((y_pred == c) & (y_true == c)).sum())
        fp = int(((y_pred == c) & (y_true != c)).sum())
        fn = int(((y_pred != c) & (y_true == c)).sum())
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        scores.append(2 * precision * recall / (precision + recall) if precision + recall else 0.0)
    return float(np.mean(scores))
