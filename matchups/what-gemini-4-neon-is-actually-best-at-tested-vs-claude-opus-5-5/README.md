# What Gemini 4 Neon Is Actually Best At (Tested vs Claude Opus 5.5)

The video: https://youtu.be/4TfYQfIOh-w

Every model got the same prompts, one try each, and every result is here as it came. Prices are each maker's list price for the tokens the model used.

## What Gemini 4 Neon Is Actually Best At (Tested vs Claude Opus 5.5)

Settings: Neon: thinking high · Opus 5.5: effort max.

Why the settings differ: Picked by Artificial Analysis's Intelligence Index, read 29 Nov: Neon at high scores 60 and Opus 5.5 at max 59, the closest pair (Neon xhigh is 62, Opus xhigh 58). Neon high in Antigravity, Opus 5.5 max in Claude Code.

### Practical jobs

#### Find the bugs in a small training codebase

Prompts as sent: [prompts/find-the-bugs.md](prompts/find-the-bugs.md). The case, its checklist and the folder the models got: [cases/find-the-bugs.md](cases/find-the-bugs.md).

| Model | Setting | App | Minutes | List price | Checklist | Files |
|---|---|---|---|---|---|---|
| Gemini 4 Neon | high | Antigravity | 6 | $1.35 | 12 of 12 | [BUGS.md](builds/find-the-bugs/neon-high/BUGS.md), [NOTES.md](builds/find-the-bugs/neon-high/NOTES.md) |
| Claude Opus 5.5 | max | Claude Code | 6 | $1.36 | 12 of 12 | [BUGS.md](builds/find-the-bugs/opus/BUGS.md), [NOTES.md](builds/find-the-bugs/opus/NOTES.md) |

Points item by item: [results/find-the-bugs.json](results/find-the-bugs.json).

#### Make my program faster, output bit-identical

Prompts as sent: [prompts/make-it-faster.md](prompts/make-it-faster.md). The case, its checklist and the folder the models got: [cases/make-it-faster.md](cases/make-it-faster.md).

| Model | Setting | App | Minutes | List price | Checklist | Files |
|---|---|---|---|---|---|---|
| Gemini 4 Neon | high | Antigravity | 29 | $6.11 |  | [texgen.py](builds/make-it-faster/neon-high/texgen.py), [NOTES.md](builds/make-it-faster/neon-high/NOTES.md) |
| Claude Opus 5.5 | max | Claude Code | 13 | $2.87 |  | [texgen.py](builds/make-it-faster/opus/texgen.py), [NOTES.md](builds/make-it-faster/opus/NOTES.md) |

Points item by item: [results/make-it-faster.json](results/make-it-faster.json).

#### One photo to a 3D build

Prompts as sent: [prompts/photo-to-3d.md](prompts/photo-to-3d.md). The case, its checklist and the folder the models got: [cases/photo-to-3d.md](cases/photo-to-3d.md).

| Model | Setting | App | Minutes | List price | Checklist | Files |
|---|---|---|---|---|---|---|
| Gemini 4 Neon | high | Antigravity | 19 | $3.25 | 12 of 12 | [dog.html](builds/photo-to-3d/neon-high/dog.html), [NOTES.md](builds/photo-to-3d/neon-high/NOTES.md) |
| Claude Opus 5.5 | max | Claude Code | 18 | $3.91 | 12 of 12 | [dog.html](builds/photo-to-3d/opus/dog.html), [NOTES.md](builds/photo-to-3d/opus/NOTES.md) |

Points item by item: [results/photo-to-3d.json](results/photo-to-3d.json).

#### Build a small review-learning pipeline

Prompts as sent: [prompts/review-pipeline.md](prompts/review-pipeline.md). The case, its checklist and the folder the models got: [cases/review-pipeline.md](cases/review-pipeline.md).

| Model | Setting | App | Minutes | List price | Checklist | Files |
|---|---|---|---|---|---|---|
| Gemini 4 Neon | high | Antigravity | 6 | $1.04 |  | [README.md](builds/review-pipeline/neon-high/README.md), [NOTES.md](builds/review-pipeline/neon-high/NOTES.md) |
| Claude Opus 5.5 | max | Claude Code | 6 | $1.31 |  | [README.md](builds/review-pipeline/opus/README.md), [NOTES.md](builds/review-pipeline/opus/NOTES.md) |

Points item by item: [results/review-pipeline.json](results/review-pipeline.json).

