# tinytrain

Routes Kestrine Coffee support tickets to the right team (orders, wholesale, refunds). Each ticket arrives as 16
numbers from our embedding step (`data/tickets.csv`); tinytrain trains a small neural network on them, spreading each
batch over 4 workers the way our GPU trainer does (data parallel), and reports how well it does on tickets it held out.

```sh
python3 train.py          # trains, saves checkpoint.npz, prints validation accuracy and macro-F1
python3 tests/test_tinytrain.py   # unit tests
```

Layout: `tinytrain/data.py` (loading, the train/validation split, batches, shards), `model.py` (the network),
`optim.py` (SGD with momentum and weight decay, the learning-rate schedule), `ddp.py` (data parallel over workers),
`metrics.py`, and `train.py` (the training run).
