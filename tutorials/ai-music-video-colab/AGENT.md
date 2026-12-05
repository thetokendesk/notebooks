# Instructions for your coding agent (Antigravity, Claude Code, Codex...)

Paste the block below as your first message, from inside this folder. It makes a lip-synced music video from one song
and one made-up singer, using Google Colab's GPUs through the `colab` command line tool. You stay in charge of money:
the agent tells you each step's cost in Colab compute units before it starts the GPU.

```
You are making a lip-synced AI music video in this folder. Read README.md first; it has the six steps.
What is here: song/song.wav (the finished song), song/lyrics.txt (the lyrics, one sung line per row),
pictures/ (the singer's pictures, one per shot), shots.json (which line each shot sings and how the camera moves),
colab/split/job.py (step 3), colab/h3/ (step 5, the MiniMax H3 job), tools/ (step 4 and step 6 helpers).

Rules:
- Use the `colab` command line tool for every GPU job. Name every session, and always run `colab stop -s <name>`
  when a job ends, then check `colab sessions` shows nothing left running. An idle GPU still costs units.
- Before each GPU step, print the card you will ask for and the units you expect it to cost, from `colab usage`.
  Stop and ask me if one step would cost more than <BUDGET> units.
- Never print or read any token or key file.
- Long jobs: start them detached inside the session (`cd /content/job && nohup python3 job.py > /content/out/log.txt 2>&1 &`),
  then poll /content/out/log.txt for its ALL DONE line every minute; that poll also keeps the session from being
  reclaimed as idle.

Steps:
1. Check `colab usage` and tell me the balance.
2. Step 3: on a T4 (or an L4 if no T4 is free), upload song/song.wav and song/lyrics.txt to /content/job/in/, upload
   colab/split/job.py, run it, download /content/out/vocals.wav and /content/out/lines.json into song/, stop the session.
3. Step 4: run `python3 tools/build_takes.py song shots.json job` to cut each shot's start picture and voice slice.
4. Step 5: on a G4 (or an A100 80 GB if no G4 is free: ask with `--gpu A100 --high-mem`, check `nvidia-smi`, and stop
   a 40 GB one at once, H3 needs 80), upload job/ and colab/h3/ to /content/job/, run job.py detached, download
   /content/out/clips/ into clips/ as takes finish, stop the session when every take is done. If Colab answers
   "Service Unavailable", it has no free card of that kind: ask again every few minutes.
5. Step 6: run `python3 tools/assemble_cut.py job/takes.json clips song/song.wav music-video.mp4`. If the shots cover
   only part of the song, give it a copy of the song cut 3 s after the last take's `songTo` instead, so the video ends there.
6. Tell me the total units used, the time each step took, and anything that failed.
```

Replace `<BUDGET>` with the most you want one step to spend (10 is plenty for a one-minute song section on a G4).
