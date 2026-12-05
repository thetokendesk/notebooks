# Notebooks from The Token Desk

Ready-to-run notebooks for the tests on [The Token Desk](https://www.youtube.com/@thetokendesk). Each one opens in Google Colab with one click, runs on a Colab GPU, and comes with the numbers we measured.

| Folder | What it does |
|---|---|
| [upscale-video](upscale-video/) | Makes a low-resolution video sharp with FlashVSR+, SeedVR2 or RelayVSR |

## Video tutorials

The files behind our step-by-step videos: prompts, scripts and what each step cost us.

| Folder | What it does |
|---|---|
| [tutorials/flow-animated-episode](tutorials/flow-animated-episode/) | A short animated episode in Google Flow with the same character in every shot |
| [tutorials/flow-music-song-and-video](tutorials/flow-music-song-and-video/) | A full song and its music video in Google Flow Music |
| [tutorials/ai-music-video-colab](tutorials/ai-music-video-colab/) | Lip-syncing your own song with MiniMax H3 on a Colab GPU, driven by an agent |

## Running a notebook

1. Open the notebook's folder and click **Open in Colab**.
2. In Colab: **Runtime → Change runtime type**, pick the GPU the notebook names, **Save**.
3. **Runtime → Run all**.
4. When it's done, download your result, then **Runtime → Disconnect and delete runtime** so the GPU stops using your compute units.

Each notebook pins the version of the model's code we tested, and says the date.
