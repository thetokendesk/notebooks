# Step 3 on a small Colab GPU (T4 or L4): pull the singer's voice out of the song, then time every word of the lyrics.
#
#   upload: /content/job/in/song.wav (or .mp3) and /content/job/in/lyrics.txt (the lyrics, one sung line per row,
#           section tags like [Chorus] allowed; they are skipped)
#   writes: /content/out/vocals.wav, /content/out/lines.json ([{line, start, end}] in seconds), /content/out/log.txt
#
# Demucs v4 htdemucs_ft (MIT) splits voice from music; stable-ts (MIT) lines the known lyrics up with the voice, which
# is more reliable on singing than transcribing it.
import glob, json, os, re, shutil, subprocess, time

OUT = "/content/out"; os.makedirs(OUT, exist_ok=True)
def log(m): open(f"{OUT}/log.txt", "a").write(f"[{time.strftime('%H:%M:%S')}] {m}\n")
def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    log(f"$ {cmd[:160]} -> {r.returncode}\n{(r.stdout + r.stderr).strip()[-800:]}"); return r.returncode

t0 = time.time()
log("GPU " + subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.strip())
sh("pip install -q demucs soundfile stable-ts")
log(f"SETUP DONE {round((time.time() - t0) / 60, 2)} min")

song = sorted(glob.glob("/content/job/in/song.*"))[0]
t = time.time()
sh(f'python -m demucs --two-stems=vocals -n htdemucs_ft -o /content/sep "{song}"')
stem = glob.glob("/content/sep/htdemucs_ft/*/vocals.wav")
if not stem: log("FAILED: no vocals.wav"); raise SystemExit(2)
shutil.copy(stem[0], f"{OUT}/vocals.wav"); log(f"SPLIT DONE {round(time.time() - t, 1)} s")

lines = [l.strip() for l in open("/content/job/in/lyrics.txt") if l.strip() and not l.strip().startswith("[")]
import stable_whisper
model = stable_whisper.load_model("medium")
t = time.time()
res = model.align(f"{OUT}/vocals.wav", "\n".join(lines), language="en")
words = [(w.word.strip(), w.start, w.end) for seg in res.segments for w in seg.words if w.word.strip()]
# Walk the words back onto the lyric lines by word count, so every line gets its first word's start and last word's end.
out, k = [], 0
for line in lines:
    n = len(re.findall(r"[\w']+", line))
    chunk = words[k:k + n]; k += n
    if chunk: out.append({"line": line, "start": round(chunk[0][1], 2), "end": round(chunk[-1][2], 2)})
json.dump(out, open(f"{OUT}/lines.json", "w"), indent=1)
log(f"TIMING DONE {round(time.time() - t, 1)} s, {len(out)} lines")
log("ALL DONE")
