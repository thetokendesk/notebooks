# GPT-6.3 Astra vs 6.2 vs Claude Fable: Same Tests, Big Jump

The video: https://youtu.be/J7H39wN6_TQ

Every model got the same prompts, one try each, and every result is here as it came. Prices are each maker's list price for the tokens the model used.

## GPT-6.3 Astra vs 6.2 vs Claude Fable: Same Tests, Big Jump

Settings: Astra 6.3: reasoning high · Astra 6.2: reasoning high · Fable 5.2: effort high · Astra 6.3: reasoning max · Astra 6.2: reasoning max.

Why the settings differ: Each test runs 6.3 at the level 6.2 had on it: the 17 Nov builds (desktop OS, 3D game) at high, beside Fable 5.2 at high (Artificial Analysis then: Astra 6.2 high 60, Fable 5.2 high 62); the 23 Nov jobs (Excel model, landing page) at max, Astra's top level, as 6.2 ran them against Neon xhigh.

- GPT-6.3 Astra (OpenAI): reasoning high, through Codex on a ChatGPT plan, read-only, no web.
- GPT-6.2 Astra (OpenAI): reasoning high, through Codex on a ChatGPT plan, read-only, no web.
- Claude Fable 5.2 (Anthropic): effort high, through Claude Code on a Claude plan, tools off.
- GPT-6.3 Astra (OpenAI): reasoning max, through Codex on a ChatGPT plan, read-only, no web.
- GPT-6.2 Astra (OpenAI): reasoning max, through Codex on a ChatGPT plan, read-only, no web.

### 3D browser game

GPT-6.2 Astra and Claude Fable 5.2 ran this test in an earlier matchup (astra-fable-carbon-20261117); the others got the same prompts.

| Model | Setting | Turns | Minutes | List price |
|---|---|---|---|---|
| GPT-6.2 Astra | reasoning high | 3 | 21.1 | $2.01 |
| GPT-6.3 Astra | reasoning high | 3 | 35.7 | $5.03 |
| Claude Fable 5.2 | effort high | 3 | 35.4 | $11.67 |

Prompts: [prompts/game3d.md](prompts/game3d.md). Builds: [builds/game3d/](builds/game3d/).

### Mini desktop OS

GPT-6.2 Astra and Claude Fable 5.2 ran this test in an earlier matchup (astra-fable-carbon-20261117); the others got the same prompts.

| Model | Setting | Turns | Minutes | List price |
|---|---|---|---|---|
| GPT-6.2 Astra | reasoning high | 3 | 34.0 | $3.38 |
| GPT-6.3 Astra | reasoning high | 3 | 42.0 | $5.83 |
| Claude Fable 5.2 | effort high | 3 | 38.8 | $13.11 |

Prompts: [prompts/os.md](prompts/os.md). Builds: [builds/os/](builds/os/).

### Practical jobs

Three-year launch model in Excel, Product launch landing page: jobs for [Kestrine](https://github.com/thetokendesk/kestrine/tree/72f474d185372f08c1f0916e32b3e7362a4e1240), a company we made up for these tests (its brand guide, logos, photos and numbers are in its own repo).  Each model worked alone in its maker's own coding app with the same folder, the same ask and the same time limit, and nobody answered questions.

#### Three-year launch model in Excel

Prompts as sent: [prompts/forecast-model.md](prompts/forecast-model.md). The case, its checklist and the folder the models got: [kestrine/cases/forecast-model](https://github.com/thetokendesk/kestrine/tree/72f474d185372f08c1f0916e32b3e7362a4e1240/cases/forecast-model).

| Model | Setting | App | Minutes | List price | Checklist | Files |
|---|---|---|---|---|---|---|
| GPT-6.3 Astra | max | Codex | 22 | $4.37 | 12 of 12 | [cold-brew-model.xlsx](builds/forecast-model/astra63-max/cold-brew-model.xlsx), [NOTES.md](builds/forecast-model/astra63-max/NOTES.md) |
| GPT-6.2 Astra | max | Codex | 32 | $5.78 | 12 of 12 | [cold-brew-model.xlsx](builds/forecast-model/astra-max/cold-brew-model.xlsx), [NOTES.md](builds/forecast-model/astra-max/NOTES.md) |

Points item by item: [results/forecast-model.json](results/forecast-model.json).

#### Product launch landing page

Prompts as sent: [prompts/landing-page.md](prompts/landing-page.md). The case, its checklist and the folder the models got: [kestrine/cases/landing-page](https://github.com/thetokendesk/kestrine/tree/72f474d185372f08c1f0916e32b3e7362a4e1240/cases/landing-page).

| Model | Setting | App | Minutes | List price | Checklist | Files |
|---|---|---|---|---|---|---|
| GPT-6.3 Astra | max | Codex | 21 | $5.07 | 12 of 12 | [site/](builds/landing-page/astra63-max/site/), [NOTES.md](builds/landing-page/astra63-max/NOTES.md) |
| GPT-6.2 Astra | max | Codex | 26 | $4.14 | 12 of 12 | [site/](builds/landing-page/astra-max/site/), [NOTES.md](builds/landing-page/astra-max/NOTES.md) |

Points item by item: [results/landing-page.json](results/landing-page.json).

