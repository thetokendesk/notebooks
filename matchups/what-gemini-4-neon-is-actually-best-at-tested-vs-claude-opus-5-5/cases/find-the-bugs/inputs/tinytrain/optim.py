import math

import numpy as np


class SGD:
    """SGD with momentum and (L2) weight decay, updating the parameters in place."""

    def __init__(self, params, momentum=0.9, weight_decay=0.0):
        self.params = params
        self.momentum = momentum
        self.weight_decay = weight_decay
        self.velocity = [np.zeros_like(p) for p in params]

    def step(self, grads, lr):
        for p, g, v in zip(self.params, grads, self.velocity):
            g = g - self.weight_decay * p
            v *= self.momentum
            v += g
            p -= lr * v


def lr_at(step, total_steps, base_lr, warmup_steps):
    """Linear warm-up, then cosine decay to zero at `total_steps`."""
    if step < warmup_steps:
        return base_lr * (step + 1) / warmup_steps
    progress = (step - warmup_steps) / max(1, total_steps - warmup_steps)
    return base_lr * 0.5 * (1.0 + math.cos(math.pi * min(progress, 1.0)))
