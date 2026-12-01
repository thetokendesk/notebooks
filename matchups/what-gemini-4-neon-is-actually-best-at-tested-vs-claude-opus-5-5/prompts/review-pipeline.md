# Build a small review-learning pipeline: the prompts as sent

1. Build reviewlens: a small Python project that learns from our customer reviews (data/reviews.csv) to flag unhappy customers, and writes a weekly report for our managers. It should clean the review text, train a small sentiment classifier with numpy only (an unhappy review is one with 1 or 2 stars), check it on reviews it did not train on, save the model, give a command that scores new reviews, and write report.md for the latest week: the unhappy reviews by store and by product, and the model's accuracy. Add a README and a few tests. Keep it small.
   
   TOOLBOX.md says what is installed; commands here have no network. Work offline: do not search the web or open web pages. Nobody will answer questions while you work: make sensible choices and note them in NOTES.md. You have 25 minutes. Save the result as `README.md`.
