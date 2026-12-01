# Notes on the review

## Choices I made
- **No code changes.** As asked, only `BUGS.md` and this file were added. Every fix is described, not applied.
- **What counts as a bug:** Anything that makes training, evaluation or the printed report wrong, per the brief. A
  bug counts even when its effect on *today's* numbers is small (weight-decay sign, LR schedule, macro-F1), because
  it is plainly wrong and will bite with other data or settings. One issue does not trigger with the current data
  (uneven shards). I listed it separately as #9, marked latent, rather than mixing it in with the real bugs.
- **Not counted as bugs:** Hyperparameter choices (PATIENCE, LR, He init on the output layer), the unclosed
  `np.load` handle in `load_checkpoint`, and the unused `self.X` in `MLP.forward`. None of these change the results.
  The test gaps are listed at the end of BUGS.md, but not as bugs, since the tests don't affect training.
- **Ordering:** Bugs are ordered by how much they distort what the run reports or how it trains, not by file.

## How each bug was confirmed
I read every file, then ran the unchanged code with each fix swapped in in memory: one probe per bug, plus full
training runs with all fixes, all fixes but one, and each fix alone. To judge a model fairly whatever the split, every
run was also scored on an "honest" held-out set: the tickets that run never trained on, with dropout off, counting all
3 classes. The numbers quoted in BUGS.md come from those runs. They are single-seed runs, so differences of about a
point are within noise.

One thing to expect after fixing: with all fixes, early stopping ends the run at epoch 9 with the best checkpoint at
epoch 3, because the validation loss is now honest and deterministic. That is why the LR-schedule fix does not change
today's result. PATIENCE and the epoch count may be worth re-tuning once the bugs are fixed; that is a tuning
question, not a bug.

## Environment limits I ran into
- The sandbox blocked writing to the temp directory (`cp` and the file tool), and blocked inline Python on stdin
  because of its quote and brace characters. So the probe script lived in `.cache/probe.py` (already in
  `.gitignore`) and was deleted afterwards. The checkpoint that `train.main()` writes went to the temp directory,
  so no `checkpoint.npz` was left in the repo.
- No network was used.
