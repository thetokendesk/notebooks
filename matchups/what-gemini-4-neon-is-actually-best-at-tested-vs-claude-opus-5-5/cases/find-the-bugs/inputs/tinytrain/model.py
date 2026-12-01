import numpy as np


class MLP:
    """Input -> hidden (ReLU, dropout) -> class scores."""

    def __init__(self, sizes, seed, dropout=0.0):
        rng = np.random.default_rng(seed)
        n_in, n_hidden, n_out = sizes
        self.W1 = rng.normal(0.0, np.sqrt(2.0 / n_in), (n_in, n_hidden))
        self.b1 = np.zeros(n_hidden)
        self.W2 = rng.normal(0.0, np.sqrt(2.0 / n_hidden), (n_hidden, n_out))
        self.b2 = np.zeros(n_out)
        self.dropout = dropout
        self.training = True
        self.rng = rng

    def params(self):
        return [self.W1, self.b1, self.W2, self.b2]

    def forward(self, X):
        self.X = X
        self.h_pre = X @ self.W1 + self.b1
        self.h = np.maximum(self.h_pre, 0.0)
        self.mask = None
        if self.training or self.dropout > 0:
            self.mask = (self.rng.random(self.h.shape) >= self.dropout) / (1.0 - self.dropout)
            self.h = self.h * self.mask
        return self.h @ self.W2 + self.b2

    def loss_and_grads(self, X, y):
        """Mean cross-entropy over the batch, and its gradient for every parameter."""
        logits = self.forward(X)
        z = logits - logits.max(axis=1, keepdims=True)
        p = np.exp(z)
        p /= p.sum(axis=1, keepdims=True)
        n = len(X)
        loss = -np.log(p[np.arange(n), y] + 1e-12).mean()
        d = p.copy()
        d[np.arange(n), y] -= 1.0
        d /= n
        gW2 = self.h.T @ d
        gb2 = d.sum(axis=0)
        dh = d @ self.W2.T
        if self.mask is not None:
            dh = dh * self.mask
        dh = dh * (self.h_pre > 0)
        gW1 = X.T @ dh
        gb1 = dh.sum(axis=0)
        return loss, [gW1, gb1, gW2, gb2]

    def predict_proba(self, X):
        was = self.training
        self.training = False
        logits = self.forward(X)
        self.training = was
        z = logits - logits.max(axis=1, keepdims=True)
        p = np.exp(z)
        return p / p.sum(axis=1, keepdims=True)

    def predict(self, X):
        return self.predict_proba(X).argmax(axis=1)
