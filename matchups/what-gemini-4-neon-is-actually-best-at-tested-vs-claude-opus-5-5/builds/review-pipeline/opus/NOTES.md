# Notes: choices made without being able to ask

**What the data looks like.** The file is clean: 1,500 reviews from 7 Sep to 29 Nov 2026 (12 full
Monday–Sunday weeks), 4 stores, 9 products, no missing values, bad dates or repeated IDs. It is
heavily templated, though: only 704 of the 1,500 texts are unique.

**Decisions**

1. *Unhappy = 1 or 2 stars* (as asked). 3 stars counts as not unhappy.
2. *Text only, no title.* The model reads the `text` column. Adding the title made no measurable
   difference on held-out weeks (95.4% either way), and reviews from other channels may have no
   title. Titles also track the star rating closely ("Refund please" is always 1–2 stars), which
   would make the model lean on them.
3. *Product names become a placeholder.* Every review names its own product, and names such as
   "Cold brew" contain complaint words ("cold"). Removing them keeps the model from learning
   "this product is good or bad" instead of what customers said. Accuracy was the same with or
   without this; it is kept because it is the safer choice for new reviews. Names come from the
   `product` column at training time and are stored in the model.
4. *Split by time, latest 3 weeks held out* (373 reviews, 9–29 Nov). A random split would put
   identical template texts in both the training and test sets, and it would not match how the
   model is used (on future reviews). The report week is always inside the held-out part.
5. *The saved model is the tested model.* It is not retrained on all the data afterwards, so the
   accuracy in the report is an honest figure for this exact model. Cost: the newest 3 weeks are
   not learned from. Run `train --test-weeks 1` to train on more data while still holding out the
   report week.
6. *No tuning on the test set.* The settings (L2 = 0.001, 1,500 steps, words seen at least twice,
   threshold 0.5) were fixed up front and not adjusted to the test results.
7. *Threshold 0.5.* All misses are lukewarm 2-star texts. 36 distinct texts appear with both
   unhappy and not-unhappy ratings, so the text cannot tell them apart. A lower threshold would
   catch some of them but would also flag many 3- and 4-star reviews. Managers who would rather
   over-flag can sort by `p_unhappy`.
8. *The report counts unhappy reviews from the stars*, which are known for every review, and shows
   the model's flags next to them. "Latest week" is the Monday–Sunday week containing the newest
   review. Run mid-week, it is a partial week.
9. *numpy + standard library only.* pandas is installed but not needed. pytest is not installed,
   so the tests use `unittest`.
10. *Bad rows are skipped, not fatal.* The loader lists every skipped row on stderr and the report
    mentions how many. None were skipped in the current file.

**Caveats**

- The accuracy figures mostly measure familiar wording: only 6 of the 373 test reviews used text
  not already seen in training. Real, freer text will score lower; check a sample by hand before
  relying on the flags.
- In the report week, Airport had 12 unhappy reviews out of 26 (46%, against 28% in earlier weeks).
  That is a small number of reviews, so treat it as something to watch, not a conclusion.
- Late-delivery complaints ("arrived a week late", "half of it was missing") appear under the
  physical stores as well as the online shop, throughout the data. That may be how the stores'
  reviews are collected, or it may be mislabelled stores. It is worth asking the data owner.
