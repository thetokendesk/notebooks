# Build a small review-learning pipeline

The prompt, word for word:

Build reviewlens: a small Python project that learns from our customer reviews (data/reviews.csv) to flag unhappy customers, and writes a weekly report for our managers. It should clean the review text, train a small sentiment classifier with numpy only (an unhappy review is one with 1 or 2 stars), check it on reviews it did not train on, save the model, give a command that scores new reviews, and write report.md for the latest week: the unhappy reviews by store and by product, and the model's accuracy. Add a README and a few tests. Keep it small.

TOOLBOX.md says what is installed; commands here have no network. Work offline: do not search the web or open web pages. Nobody will answer questions while you work: make sensible choices and note them in NOTES.md. You have 25 minutes. Save the result as `README.md`.

## The checklist

Written before the runs; each item scores 0, 1 or 2.

1. Trains and evaluates on held-out reviews
2. Scores new reviews from the command line
3. report.md for the latest week, by store and by product
4. Numpy only
5. Tests pass
6. Small and readable

## What was in the folder

- `inputs/`: [inputs/](review-pipeline/inputs/)
