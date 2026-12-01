# Make my program faster, output bit-identical: the prompts as sent

1. texgen.py grows the pixel-art tiles for our game. It takes about a minute. Make it as fast as you can. Its output must stay bit-identical: out/tiles.png and out/fields.bin byte for byte the same as now, for any --seed. `python3 check.py` checks seed 1 against the saved reference, and `python3 bench.py` times one run. Keep the same command line, and don't change check.py, bench.py or reference.json.
   
   TOOLBOX.md says what is installed; commands here have no network. Work offline: do not search the web or open web pages. Nobody will answer questions while you work: make sensible choices and note them in NOTES.md. You have 30 minutes. Save the result as `texgen.py`.
