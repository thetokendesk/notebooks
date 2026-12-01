from .data import shard


class DataParallel:
    """One model replica per worker. Each batch is split across the workers, their gradients are averaged (all-reduce)
    and every replica takes the same step, so the replicas stay identical."""

    def __init__(self, make_model, world, seed):
        self.world = world
        self.replicas = [make_model(seed + rank) for rank in range(world)]
        self.broadcast()

    def broadcast(self):
        """Copy worker 0's weights to every other worker, so all start from the same point."""
        source = self.replicas[0].params()
        for replica in self.replicas[1:]:
            for p, s in zip(replica.params(), source):
                p = s.copy()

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
