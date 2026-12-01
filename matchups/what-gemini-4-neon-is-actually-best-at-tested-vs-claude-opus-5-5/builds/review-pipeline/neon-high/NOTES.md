# Design Notes & Choices (`reviewlens`)

This file documents the engineering decisions made for `reviewlens` in the absence of interactive clarification.

## 1. Definition of "Latest Week"
- **Choice:** Rolling 7-day window `[max_date - 6 days, max_date]` based on the latest `date` in `data/reviews.csv`.
- **Why:** In `data/reviews.csv` (`2026-09-07` through `2026-11-29`, 84 days = 12 full Monday–Sunday weeks), the last 7 days (`2026-11-23` to `2026-11-29`, 125 reviews) match ISO week `2026-W48` exactly. Using a 7-day rolling window also prevents partial-week reports if future exports are pulled mid-week.

## 2. Target Label & Inputs
- **Label:** Binary `unhappy = 1` if `stars <= 2` (1 or 2 stars), else `0` (3–5 stars), matching the requirement.
- **Text input:** Combines `title` and `text` separated by a sentence boundary (`". "`). Titles carry strong sentiment signal (e.g., `"Not good"`, `"Never again"`, `"Refund please"`), while joining with a sentence boundary prevents spurious cross-boundary bigrams between the title and body. When scoring new reviews without a title via CLI, the model still scores body text accurately (e.g., `p=0.92` on `"Waited 30 minutes and the latte was burnt and bitter."`).

## 3. Text Cleaning & Features
- **Cleaning (`reviewlens/text.py`):** HTML unescaping/tag stripping, curly-quote normalization, Unicode NFKD ASCII folding (e.g., `café` -> `cafe`), lowercasing, and negation-contraction expansion (`wasn't` -> `was not`, `can't` -> `can not`, `won't` -> `will not`).
- **No stopword removal:** Keeping words like `not`, `never`, and `no` is critical because the dataset contains negated praise such as `"The Dive was not excellent at all, burnt."`
- **Features:** Unigrams + within-clause bigrams (clauses split on `.!?;,\n`) with `min_df=2` built strictly on the training split, weighted with sublinear TF-IDF (`log(1 + tf) * idf`) and L2-normalized per review. Clause-bounded bigrams capture phrases like `not_excellent`, `not_good`, `not_bad`, and `never_again` without creating noisy bigrams across punctuation.

## 4. Train / Unseen Evaluation Split
- **Choice:** Chronological whole-day split targeting 80% train / 20% test (`1,195` older reviews `2026-09-07..2026-11-12` for training; `305` newer reviews `2026-11-13..2026-11-29` held out as unseen test data).
- **Why:** A chronological split mirrors production deployment (predicting on future reviews) with zero temporal leakage, keeps whole calendar days together, and ensures the entire latest week (`2026-11-23..2026-11-29`, 125 reviews) is 100% unseen during training.

## 5. Classifier & Model Persistence (NumPy Only)
- **Model:** L2-regularized binary Logistic Regression (`l2=0.25`) trained with deterministic batch gradient descent in pure `numpy` (no `scikit-learn` or `scipy`). Logistic regression handles correlated unigram + bigram features cleanly (unlike Naive Bayes, which double-counts overlapping n-grams) and outputs calibrated probabilities `p(unhappy)` in `(0, 1)`.
- **Persistence:** Saved to a single pickle-free `models/reviewlens_model.npz` file (`allow_pickle=False` on load), storing `vocab`, `idf`, `weights`, `bias`, and JSON-encoded evaluation metadata.
- **Error analysis:** On the 305 unseen test reviews, the model reaches **95.7% accuracy** (100.0% precision, 85.4% recall, 92.1% F1; `TP=76, FP=0, TN=216, FN=13`). All 13 false negatives are ambiguous 2-star reviews with neutral/mixed wording (e.g., `"The Ridgeline Espresso was not bad, but the wait was 40 minutes"`, `"Not the best Latte, not the worst either"`) whose wording overlaps directly with 3- and 4-star reviews.

## 6. Weekly Manager Report (`report.md`)
- Reports both **actual unhappy reviews (1–2★)** and **model-flagged counts** by store and by product for the latest week, sorted by unhappy count descending so hotspots stand out immediately.
- Includes week-over-week context, 12-week baseline comparison per store and product, 5 high-confidence flagged reviews as concrete examples, and unseen model accuracy on both the full held-out test set and the latest week.

## 7. Dependencies & Tests
- **Runtime:** Python 3.12 standard library + `numpy` only (works completely offline via `python3 -m reviewlens` with no installation step).
- **Tests:** Implemented with stdlib `unittest` (`python3 -m unittest discover -s tests -v`) because `pytest` is not installed in the offline environment.
