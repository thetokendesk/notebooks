# A lip-synced AI music video, with a coding agent driving Google Colab

One song, one made-up singer, every line sung on camera with the lips in time. Everything here runs on what a Google AI
Pro plan includes: Flow Music for the song, Nano Banana for the pictures, Colab's GPUs for the singing, and Antigravity
as the agent that drives Colab for you. No sign-up, no paid API.

## The map

| Step | What | Where it runs | What it cost on our run |
|---|---|---|---|
| 1 | The song | Flow Music (browser) | 10 Flow Music credits for two takes |
| 2 | The singer and her pictures | Flow, Nano Banana (browser) | 0 credits |
| 3 | The voice pulled out of the song, every line timed | Colab, a T4 or L4 | 0.03 units, 3 min 20 s |
| 4 | Each shot's start picture and voice slice | your computer | free, 4 s |
| 5 | The singing takes, MiniMax H3 | Colab, a G4 or an 80 GB A100 | 5.2 units, 31 min on an A100 (8 takes, 68 s of video) |
| 6 | The cut, with the song as the sound | your computer | free, seconds |

The agent does steps 3 to 6 from one message: `AGENT.md`. Our agent (Antigravity, Gemini 4 Neon High) used about
438,000 input and 57,000 output tokens over the whole run, most of it waiting for Colab to have a free GPU.

## What you need first

- Google AI Pro (Flow, Flow Music, Colab compute units and Antigravity are all in it).
- The `colab` command line tool, signed in once: `uv tool install google-colab-cli`, then `colab sessions` and follow
  the link it prints.
- Antigravity (or any coding agent that can run commands), opened on this folder.
- ffmpeg and Python 3 on your computer.

## Step by step

1. **Song.** In Flow Music, open Compose or ask the Producer: paste your lyrics (one sung line per row, sections in
   brackets) and a sound description. Make two takes and keep the one that sings every line clearly. Download it as WAV
   into `song/song.wav`, and put the lyrics in `song/lyrics.txt`. Prompt: `prompts/song.md`.
2. **Singer.** In Flow, create a character for your singer (Characters, describe her), then make one picture per shot
   with her referenced (type `@` and pick her). Download each into `pictures/`. Prompts: `prompts/pictures.md`.
3. **Shots.** Copy `shots.example.json` to `shots.json`: one row per shot, the picture, which lyric lines it sings
   (by line number in `lyrics.txt`), the camera move and what she does.
4. **Run the agent.** Paste the block from `AGENT.md`. It splits the voice out (step 3), builds the takes (step 4),
   runs H3 on Colab (step 5) and cuts the video (step 6), and tells you the units it used.
5. **Check every take.** Watch each one with the sound on. Redo a take whose lips drift with a new seed (change its
   `seed` in `job/takes.json` and run step 5 for that take only).

## When Colab says no

- **"Service Unavailable"** on `colab new` means no free card of that kind right now. Nothing is charged. Ask again every
  few minutes; on our night G4s and 80 GB A100s were unavailable from about 3 to 7 AM ET, with two brief openings.
- **A plain `--gpu A100` can be the 40 GB card.** H3 needs 80 GB: ask with `--gpu A100 --high-mem`, check `nvidia-smi`,
  and stop a 40 GB card at once.
- **The agent's own quota** can run out if it polls every minute for a long time. Poll every 3 minutes.

## Rules worth keeping

- Stop every Colab session the moment its job ends, and check `colab sessions` is empty. Units are charged while a
  machine is up, working or not.
- Use original songs and made-up singers. Never a real artist's name, voice or face.
- Label it as AI where you post it. If you sell this as a service, say it is made with AI.
- MiniMax H3's licence excludes some regions; read it before using its output commercially.

## Files

- `AGENT.md`: the message for your agent.
- `colab/split/job.py`: step 3 (Demucs for the voice, stable-ts for the timings).
- `colab/h3/`: step 5, the MiniMax H3 job (ComfyUI, the FastH3 8-step setup).
- `tools/build_takes.py`, `tools/assemble_cut.py`: steps 4 and 6.
- `prompts/`: every prompt used for our video.
- `RESULTS.md`: what our run took, step by step.
