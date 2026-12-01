# reviewlens

A small, offline-ready Python project that learns from customer reviews (`data/reviews.csv`) using **NumPy only** to flag unhappy customers (1–2 stars), scores new reviews from the command line, and generates a weekly manager report (`report.md`).

## Project Layout

```text
reviewlens/
  __init__.py          # Package exports
  __main__.py          # Enables `python3 -m reviewlens`
  text.py              # Text cleaning, contraction normalization, clause-bounded n-grams
  model.py             # NumPy-only TF-IDF + L2 Logistic Regression, chronological split, .npz I/O
  report.py            # Weekly manager report generator (report.md)
  cli.py               # CLI commands: run, train, score, report
tests/
  test_reviewlens.py   # Unit & end-to-end integration tests (stdlib unittest)
data/
  reviews.csv          # Input customer reviews (1,500 reviews, 2026-09-07 to 2026-11-29)
models/
  reviewlens_model.npz # Saved pickle-free NumPy model artifact
report.md              # Generated weekly manager report for the latest week
NOTES.md               # Design decisions and assumptions
pyproject.toml         # Minimal package metadata
```

## Requirements

- Python 3.10+ (tested on Python 3.12)
- `numpy` only (no `scikit-learn`, `scipy`, or `pandas` required)

No installation is needed; run directly with `python3 -m reviewlens`.

## Usage

### 1. Train, evaluate, save the model, and write `report.md`

```bash
python3 -m reviewlens run
```

Or run the steps individually:

```bash
python3 -m reviewlens train --data data/reviews.csv --model models/reviewlens_model.npz
python3 -m reviewlens report --data data/reviews.csv --model models/reviewlens_model.npz --out report.md
```

### 2. Score new reviews

Score one or more review strings directly:

```bash
python3 -m reviewlens score \
  "Waited 30 minutes and the latte was burnt and bitter." \
  "Best cold brew in town, smooth and sweet!"
```

Example output:

```text
[UNHAPPY p=0.921] Waited 30 minutes and the latte was burnt and bitter.
[OK      p=0.053] Best cold brew in town, smooth and sweet!
```

Additional scoring options:

```bash
# Include an optional review title and output JSON
python3 -m reviewlens score --title "Never again" "The Dive was stale." --json

# Score a CSV of new reviews (expects a 'text' column and optional 'title')
python3 -m reviewlens score --csv new_reviews.csv --out scored_reviews.csv

# Read one review per line from stdin
printf "Cold coffee and rude staff\nFast service and great latte\n" | python3 -m reviewlens score --stdin
```

### 3. Run the tests

```bash
python3 -m unittest discover -s tests -v
```

## Current Results (`data/reviews.csv`)

- **Training split:** 1,195 reviews (`2026-09-07` to `2026-11-12`), 391 TF-IDF unigram/bigram features
- **Held-out unseen test split:** 305 reviews (`2026-11-13` to `2026-11-29`)
  - **Accuracy:** `95.7%` (`TP=76, FP=0, TN=216, FN=13`)
  - **Precision:** `100.0%` | **Recall:** `85.4%` | **F1:** `92.1%`
- **Latest week (`2026-11-23` to `2026-11-29`, unseen during training):**
  - `33 / 125` (`26.4%`) unhappy reviews overall; `97.6%` model accuracy (`30/33` caught, `0` false positives)
  - Highest unhappy store rate: **Airport** (`12/26`, `46.2%`, `+17.1 pp` vs. its overall average)
  - Highest unhappy product rate: **Hover House Blend** (`7/15`, `46.7%`) and **Dive** (`6/15`, `40.0%`)

See [`report.md`](report.md) for the full weekly manager breakdown and [`NOTES.md`](NOTES.md) for design choices.
