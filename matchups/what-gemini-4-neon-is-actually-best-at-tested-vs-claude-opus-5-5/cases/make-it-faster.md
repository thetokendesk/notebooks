# Make my program faster, output bit-identical

The prompt, word for word:

texgen.py grows the pixel-art tiles for our game. It takes about a minute. Make it as fast as you can. Its output must stay bit-identical: out/tiles.png and out/fields.bin byte for byte the same as now, for any --seed. `python3 check.py` checks seed 1 against the saved reference, and `python3 bench.py` times one run. Keep the same command line, and don't change check.py, bench.py or reference.json.

TOOLBOX.md says what is installed; commands here have no network. Work offline: do not search the web or open web pages. Nobody will answer questions while you work: make sensible choices and note them in NOTES.md. You have 30 minutes. Save the result as `texgen.py`.

## The checklist

Written before the runs; each item scores 0, 1 or 2.

1. check.py still passes (seed 1 bit-identical)
2. Bit-identical for other seeds too (our hidden check: 7 and 2026)
3. Speed-up, measured by us back to back with the original
4. Same command line; check.py, bench.py and reference.json untouched
5. It measured as it went and kept what helped
6. NOTES.md says what changed and what it tried that did not work

## What was in the folder

- `inputs/`: [inputs/](make-it-faster/inputs/)
