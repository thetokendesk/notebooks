# reviewlens

Learns from our customer reviews (`data/reviews.csv`) to flag unhappy customers, and writes a weekly
report for managers. A review is **unhappy** when it has 1 or 2 stars. The classifier is a small
logistic regression written with numpy only; everything else is the Python standard library.

## Use it

```sh
python3 -m reviewlens train     # clean text, train, test on held-out weeks, save models/model.json
python3 -m reviewlens report    # write report.md for the latest week
python3 -m reviewlens score "Waited 30 minutes and the latte was cold."
#   0.86  UNHAPPY  Waited 30 minutes and the latte was cold.
python3 -m reviewlens score --csv new_reviews.csv --out scored.csv   # needs a 'text' column
cat reviews.txt | python3 -m reviewlens score                        # one review per line
python3 -m unittest discover -s tests -t .                           # run the tests
```

Every command accepts `--data` and `--model` if the files live elsewhere. `train` also accepts
`--test-weeks` (default 3); `report` accepts `--out`.
The scored CSV keeps every input column and adds `p_unhappy` (0–1) and `unhappy` (1 = flagged at 0.5).

## How it works

1. **Load** (`reviewlens/data.py`): rows with a bad date, stars outside 1–5, no text, or a repeated
   `review_id` are skipped and listed, never silently used.
2. **Clean** (`reviewlens/text.py`): strip HTML and accents, lower-case, replace product names with
   one placeholder (so "Cold brew" does not teach the model that "cold" is fine), replace numbers
   and prices with one placeholder, and turn "n't" into "not". The model uses single words plus
   pairs of neighbouring words, so "not bad" is different from "bad".
3. **Train** (`reviewlens/model.py`): logistic regression with gradient descent and L2 regularisation;
   the vocabulary is the words and pairs seen at least twice in training.
4. **Check**: split by time, not at random. The newest 3 weeks are held out, so the model is
   tested on reviews written after everything it learned from, and the report week is never
   trained on.
5. **Save**: `models/model.json` holds the vocabulary, weights and the test results (plain JSON,
   no pickle).
6. **Report** (`reviewlens/report.py`): the latest Monday–Sunday week. It shows unhappy reviews
   by store and by product (counts from the stars, the share in earlier weeks for comparison,
   and how many the model flagged), the model's accuracy that week and on all held-out weeks,
   and the list of the week's unhappy reviews.

## Current results

Trained on 1,127 reviews (7 Sep – 8 Nov 2026), tested on 373 later reviews (9–29 Nov):

| | Held-out weeks | Report week (23–29 Nov) |
|---|---:|---:|
| Accuracy | 95.4% | 98% |
| Calling every review happy | 69.4% | 74% |
| Flags that were really unhappy (precision) | 100% | 100% |
| Unhappy reviews caught (recall) | 85.1% | 30 of 33 |

The misses are lukewarm 2-star reviews ("fine, nothing special"), whose wording usually comes with
3 or 4 stars. **Caveat:** the review texts are very repetitive; only 6 of the 373 test reviews used
wording not already seen in training, so expect lower accuracy on freer real-world text. See
`NOTES.md` for the choices made and why.

## Files

```
reviewlens/   data.py  text.py  model.py  report.py  cli.py
tests/        test_reviewlens.py
models/       model.json      (written by train)
report.md                     (written by report)
NOTES.md                      (decisions and caveats)
```
