# Qwen 4 35B-A3B vs Qwen 3.8 27B vs Inkling 2 Mini

The video: https://youtu.be/ONyC75ZBWoM

Every model got the same prompts, one try each, and every result is here as it came.

Qwen 4 35B-A3B ran on 5 Dec 2026, the day after its release. The Inkling 2 Mini and Qwen 3.8 27B bug-race runs (23 Nov) and games (22 Nov) are from our earlier matchup, [inkling-2-mini-vs-qwen-3-8-27b](../inkling-2-mini-vs-qwen-3-8-27b/): the same bugs, prompts, coding agent, turn limit and grader, and the same game prompt on the same kind of card. The speed tests ran all three models on 5 Dec.

## The models

| Model | Maker | Thinking | List price per million tokens: in / out / cached in |
|---|---|---|---|
| Qwen 4 35B-A3B | Alibaba (Qwen) | high (its default) and low | $0.06 / $0.36 / $0.003 |
| Qwen 3.8 27B | Alibaba (Qwen) | xhigh (its default) | $0.039 / $1.25 / $0.0039 |
| Inkling 2 Mini | Thinking Machines | high (its default) and minimal | $0.075 / $0.30 / $0.015 |

Each model ran at its own default thinking level, so the levels differ; Qwen 4 also ran at low and Inkling at minimal. Prices are those of the OpenRouter host each model ran on in the bug race.

## How it ran

The coding agent is pi 1.6.0 (`pi -nc -ns -np --no-mcp --offline --mode json`: its default system prompt and its own tools, read, bash, edit and write). The bug race ran pi on a Colab CPU machine with the models on OpenRouter. The game and the speed tests ran on a Google Colab NVIDIA L4 (23,034 MiB) with llama.cpp v1.1.1 (build 12977, commit `1579b0254`) built from source with CUDA. Sampling is each maker's own: Qwen 4 temperature 1, top_p 0.95, top_k 20, min_p 0, presence_penalty 0; Qwen 3.8 27B temperature 1, top_p 0.95, top_k 20, presence_penalty 0; Inkling 2 Mini temperature 1, top_p 1, top_k 0, min_p 0.

### Bug race on OpenRouter

Five real bugs in marked, a Markdown parser. Up to 60 agent turns a bug, a 262,144-token window, at most 32,768 tokens a reply, each model pinned to one host with no fallbacks. Graded by the hidden tests the real fix added, which no model saw, and by marked's own spec and unit tests (a new failure counts only if it repeats on a second run). Minutes are the host's speed plus the agent's own commands on that machine, no guide to speed on your own card. Cost is what OpenRouter billed for each call.

- Qwen 4 35B-A3B: `qwen/qwen4-35b-a3b` on PrimeIntellect (fp8), `"reasoning": {"effort":"high"}`, 5 Dec.
- Qwen 4 35B-A3B (low): the same, `"reasoning": {"effort":"low"}`, 5 Dec.
- Qwen 3.8 27B: `qwen/qwen3.8-27b` on Chutes (fp8), no thinking setting sent, 23 Nov.
- Inkling 2 Mini: `thinkingmachines/inkling-2-mini` on PrimeIntellect (fp4), no thinking setting sent, 23 Nov.
- Inkling 2 Mini (minimal): the same, `"reasoning": {"effort":"minimal"}`, 23 Nov.

| Bug | Qwen 4 35B-A3B (high, its default) | Qwen 4 35B-A3B (low) | Qwen 3.8 27B (xhigh, its default; 23 Nov) | Inkling 2 Mini (high, its default; 23 Nov) | Inkling 2 Mini (minimal; 23 Nov) |
|---|---|---|---|---|---|
| 1: text after an empty nested quote disappears | **pass**, 26/26 lines, 60 turns (turn limit), 12.0 min, $0.0213 | **pass**, 26/26 lines, 28 turns (finished), 7.9 min, $0.0079 | **pass**, 26/26 lines, 46 turns (finished), 31.6 min, $0.1338 | **pass**, 26/26 lines, 60 turns (turn limit), 6.2 min, $0.0721 | **pass**, 26/26 lines, 47 turns (finished), 4.4 min, $0.0194 |
| 2: checkboxes jump off their labels in a nested checklist | **pass**, 20/20 lines, 45 turns (finished), 4.5 min, $0.0122 | fail, 17/20 lines, 60 turns (turn limit), 4.0 min, $0.0093 | **pass**, 20/20 lines, 42 turns (finished), 22.5 min, $0.1127 | **pass**, 20/20 lines, 60 turns (turn limit), 4.4 min, $0.0374 | **pass**, 20/20 lines, 20 turns (finished), 0.6 min, $0.0057 |
| 3: a link quietly points somewhere else | fail, 5/15 lines, 19 turns (finished), 8.1 min, $0.0028 | fail, 5/15 lines, 19 turns (finished), 5.8 min, $0.0032 | fail, 9/15 lines, new failures: Lexer, autolink, autolink email, inline, inlineTokens, url, url email, 60 turns (turn limit), 45.7 min, $0.2061 | fail, 5/15 lines, 60 turns (turn limit), 2.5 min, $0.0276 | fail, 5/15 lines, 14 turns (finished), 0.6 min, $0.0021 |
| 4: a tilde before inline code puts the code style on the wrong words | **pass**, 5/5 lines, 54 turns (finished), 2.5 min, $0.0112 | **pass**, 5/5 lines, 57 turns (finished), 7.2 min, $0.0136 | **pass**, 5/5 lines, 53 turns (finished), 19.6 min, $0.0943 | **pass**, 5/5 lines, 60 turns (turn limit), 4.3 min, $0.0390 | **pass**, 5/5 lines, 60 turns (turn limit), 4.9 min, $0.0280 |
| 5: a numbered list after a quote gets swallowed into the quote | **pass**, 12/12 lines, 60 turns (turn limit), 4.5 min, $0.0198 | **pass**, 12/12 lines, 41 turns (finished), 3.2 min, $0.0109 | **pass**, 12/12 lines, 60 turns (turn limit), 47.6 min, $0.2318 | fail, 6/12 lines, 60 turns (turn limit), 3.7 min, $0.0730, no change made | **pass**, 12/12 lines, 22 turns (finished), 0.8 min, $0.0076 |
| All five | 4 of 5 passed, 68/78 lines, 31.7 min, $0.0673 | 3 of 5 passed, 65/78 lines, 28.2 min, $0.0448 | 4 of 5 passed, 72/78 lines, 167.1 min, $0.7787 | 3 of 5 passed, 62/78 lines, 21.1 min, $0.2491 | 4 of 5 passed, 68/78 lines, 11.3 min, $0.0629 |

On bug 1, Qwen 4 (high) found older releases of marked in the machine's npm cache and ran the one from before the bug to check its diagnosis; the harness flagged those two commands. pi ran offline.

Bugs and prompts: [prompts/bug-race.md](prompts/bug-race.md). Qwen 4's patches: [builds/bug-race/](builds/bug-race/); Qwen 3.8's and Inkling's: [inkling-2-mini-vs-qwen-3-8-27b/builds/bug-race/](../inkling-2-mini-vs-qwen-3-8-27b/builds/bug-race/). Every run: [results/bug-race.json](results/bug-race.json).

### 3D browser game

The first prompt of our earlier game test, on the same kind of card (L4), with pi and llama.cpp at a 49,152-token window. Qwen 4 ran ggml-org's Q4_K_M with every layer on the GPU and its n-gram table in system RAM, no speculative decoding, and a 45-minute cap:

```
llama-server -m Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -c 49152 -ngl 999 -fa on -np 1 --jinja --fit off -ot per_layer_token_embd=CPU --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0
```

The 22 Nov games ran Unsloth's UD-Q4_K_M files; Inkling's prompt 1 ran under a 40-minute cap, Qwen 3.8's under a 90-minute cap. "Starts" means the file opened in headless Chromium with no errors while a script pressed Enter and Space and clicked.

| Model | Date | How it ended | Minutes | Agent turns | Tokens out | Writing (tok/s) | File | Size | Starts |
|---|---|---|---|---|---|---|---|---|---|
| Qwen 4 35B-A3B | 5 Dec | finished | 3.4 | 8 | 9,032 | 46.7 | [qwen4-t1.html](builds/game3d/qwen4-t1.html) | 17,480 bytes | yes |
| Qwen 3.8 27B | 22 Nov | finished | 55.7 | 4 | 43,573 | 13.4 | [qwen-t1.html](../inkling-2-mini-vs-qwen-3-8-27b/builds/game3d/qwen-t1.html) | 42,930 bytes | yes |
| Inkling 2 Mini | 22 Nov | time cap | 40.0 | 20 | 53,173 | 27.9 | [inkling-t1.html](../inkling-2-mini-vs-qwen-3-8-27b/builds/game3d/inkling-t1.html) | 48,411 bytes | yes |

Prompt: [prompts/game3d.md](prompts/game3d.md). Qwen 4's game: [builds/game3d/qwen4-t1.html](builds/game3d/qwen4-t1.html). Each run: [results/game3d.json](results/game3d.json).

### Speed on a 24 GB card (L4)

Each setup alone on the card, 5 Dec. Two measurements:

- **A 1,000-word answer**: a short prompt, exactly 1,300 tokens written (thinking included), greedy (temperature 0), as a raw completion with no chat template, at an 8K context. Seconds from the request to the last token.
- **After a long fill**: the context filled with llama.cpp's own source files (32,224 tokens at 32K), then exactly 512 tokens written. VRAM is `nvidia-smi`, read every second.

"As shipped" is the most downloaded 4-bit file, Unsloth's, with llama.cpp's defaults. "Tuned" puts every layer on the GPU and adds speculative decoding (a small drafter proposes tokens and the model checks them together), with a standard Q4_K_M for the two Qwen models; Inkling keeps the same file.

Credit to @curio78, who pointed out under our last comparison that we had run Qwen 3.8 27B on a 16 GB card its file didn't fit, with a dynamic quant and no speculative decoding. The tuned Qwen 3.8 27B is their suggestion: a standard Q4_K_M (AtomicChat's AD-Q4_K_M, their pick) with speculative decoding.

| Setup | Model file | Drafter | 1,000-word answer | Drafts accepted | Writing after a 32K code fill (tok/s) | Reading the fill (tok/s) | VRAM after load, 8K / 32K (MiB) | Peak, 32K (MiB) |
|---|---|---|---|---|---|---|---|---|
| Qwen 4 35B-A3B, as shipped | Unsloth UD-Q4_K_M | none | 32.6 s |  | 42.1 | 578.9 | 21,514 / 21,380 | 21,438 |
| Qwen 4 35B-A3B, tuned | ggml-org Q4_K_M | Qwen 4's own MTP head (ggml-org, Q8_0; Q4_0 at 32K), 3 drafts | 37.7 s | 31% | 63.4 | 752.1 | 22,082 / 22,102 | 22,198 |
| Qwen 3.8 27B, as shipped | Unsloth UD-Q4_K_M | none | 88.0 s |  | 13.2 | 741.1 | 15,816 / 17,376 | 17,386 |
| Qwen 3.8 27B, tuned | AtomicChat AD-Q4_K_M | z-lab DFlash2 drafter (Q4_K_M), 7 drafts | 47.3 s | 22% | 32.8 | 709.0 | 18,350 / 19,910 | 20,014 |
| Inkling 2 Mini, as shipped | Unsloth UD-Q4_K_M | none | 30.2 s |  | 35.4 | 796.4 | 16,276 / 17,116 | 17,162 |
| Inkling 2 Mini, tuned | Unsloth UD-Q4_K_M | maternion DFlash2 drafter (Q8_0), 7 drafts | 30.5 s | 27% | 59.2 | 795.6 | 17,742 / 18,582 | 18,666 |

- Qwen 4 as shipped: llama.cpp projected 22,078 MiB of the 22,369 MiB free, leaving less than its 1,024 MiB safety margin, so its default placement moved part of 3 layers' experts to system RAM (4 layers at 32K). Its log is in [results/speed-24gb.json](results/speed-24gb.json).
- Qwen 4 tuned: the n-gram table sits in system RAM (`-ot per_layer_token_embd=CPU`, 11,501 MiB). At 32K the Q8_0 MTP head did not load (a 16 MiB allocation failed), so the 32K row uses the Q4_0 head.
- Qwen 4 at 128K, tuned file: with the f16 cache it did not load (a 2,560 MiB allocation failed, with or without the MTP head). With the 8-bit cache (`-ctk q8_0 -ctv q8_0`, no MTP) it loaded at 22,446 MiB, read a 130,528-token fill at 654.7 tok/s (3.3 min) and then wrote at 26.1 tok/s. On 22 Nov on the same card at 128K, Qwen 3.8 27B read at 519.5 tok/s (8-bit cache) and Inkling 2 Mini at 117.2 (8-bit cache, `-ub 128`): [inkling-2-mini-vs-qwen-3-8-27b/results/memory-speed.json](../inkling-2-mini-vs-qwen-3-8-27b/results/memory-speed.json).
- The answers are raw completions, so Inkling's opens with a few lines of web-page text and Qwen 3.8 27B's with its thinking. Every answer is in [results/speed-24gb.json](results/speed-24gb.json).

The commands (files from Hugging Face: ggml-org/Qwen4-35B-A3B-GGUF, unsloth/Qwen4-35B-A3B-GGUF, unsloth/Qwen3.8-27B-GGUF, AtomicChat/Qwen3.8-27B-GGUF, unsloth/Inkling-2-Mini-GGUF; drafters z-lab/Qwen3.8-27B-DFlash2-GGUF, maternion/Inkling-2-Mini-DFlash2-GGUF):

```
# Qwen 4 35B-A3B, as shipped, 32K
llama-server -m Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf -c 32768 -fa on -np 1 --jinja --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0
# Qwen 4 35B-A3B, tuned, 32K
llama-server -m Qwen4-35B-A3B-Q4_K_M-00001-of-00003.gguf -c 32768 -ngl 999 -fa on -np 1 --jinja --fit off -ot per_layer_token_embd=CPU -md mtp-Qwen4-35B-A3B-Q4_0.gguf --spec-type draft-mtp --spec-draft-n-max 3 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0
# Qwen 3.8 27B, as shipped, 32K
llama-server -m Qwen3.8-27B-UD-Q4_K_M.gguf -c 32768 -fa on -np 1 --jinja --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0
# Qwen 3.8 27B, tuned, 32K
llama-server -m Qwen3.8-27B-AD-Q4_K_M.gguf -c 32768 -ngl 999 -fa on -np 1 --jinja --fit off -md Qwen3.8-27B-DFlash2-Q4_K_M.gguf --spec-type draft-dflash2 --spec-draft-n-max 7 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0
# Inkling 2 Mini, as shipped, 32K
llama-server -m Inkling-2-Mini-UD-Q4_K_M.gguf -c 32768 -fa on -np 1 --jinja --temp 1.0 --top-p 1.0 --top-k 0 --min-p 0.0
# Inkling 2 Mini, tuned, 32K
llama-server -m Inkling-2-Mini-UD-Q4_K_M.gguf -c 32768 -ngl 999 -fa on -np 1 --jinja --fit off -md Inkling-2-Mini-DFlash2-Draft-Q8_0.gguf --spec-type draft-dflash2 --spec-draft-n-max 7 --temp 1.0 --top-p 1.0 --top-k 0 --min-p 0.0
```

Prompts: [prompts/speed-24gb.md](prompts/speed-24gb.md). Every run, failed loads included: [results/speed-24gb.json](results/speed-24gb.json).
