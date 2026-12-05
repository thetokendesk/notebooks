"""Cut a music video's picture from its H3 takes, on the song's own times, with the song as the sound.

    python3 tools/assemble_cut.py <takes.json> <clips folder> <song.mp3> <out.mp4> [--switch <switches.json>] [id=path ...]

Takes play in song order; where two overlap, the cut falls halfway through the overlap; a gap is covered by holding the
take before it; the last take's final frame is held to the end of the song, fading to black over the last 2 s.
`id=path` swaps in another clip for a take (a redo). 1344x768, 24 fps, the song's own sound.

--switch adds cuts the song order cannot give: {"switches": [{"at": 55.63, "to": "c1"}, ...]}
plays take `to` from second `at` until the next cut. A take that shares its window with an earlier one (a crowd answering
the singer in the same lines) plays only where a switch names it, so the singer's take runs the window and the switches
cut to the crowd on each answer and back. `"to": "black"` leaves a stretch black for the lyric page to cover fully (a
full-frame chart). Cuts fall on whole frames: a clip starts at its frame for that song time, so a take cut in and out
several times stays in sync. The segments are written beside the cut as <out>.segments.json.
"""
import json, subprocess, sys

FPS, W, H = 24, 1344, 768
args = sys.argv[1:]
switch_file = None
if "--switch" in args:
    i = args.index("--switch"); switch_file = args[i + 1]; del args[i:i + 2]
takes_file, clips, song, out = args[:4]
swap = dict(a.split("=", 1) for a in args[4:])


def probe(p, entries, extra=()):
    return subprocess.run(["ffprobe", "-v", "error", *extra, "-show_entries", entries, "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()


ALL = json.load(open(takes_file))["takes"]
by_id = {t["id"]: t for t in ALL}
# A take that shares its window with an earlier take plays only where a switch names it.
seen, T = set(), []
for t in sorted(ALL, key=lambda t: t["songFrom"]):
    w = (t["songFrom"], t["songTo"])
    if w not in seen: T.append(t)
    seen.add(w)
dur_song = float(probe(song, "format=duration"))
N = round(dur_song * FPS)
cuts = [(0.0, T[0]["id"])]
for a, b in zip(T, T[1:]):
    cuts.append(((a["songTo"] + b["songFrom"]) / 2 if b["songFrom"] < a["songTo"] else b["songFrom"], b["id"]))
switches = json.load(open(switch_file))["switches"] if switch_file else []
for s in switches:
    if s["to"] != "black" and s["to"] not in by_id: sys.exit(f"switch to unknown take {s['to']}")
# Merge in time order; at the same frame a switch wins over the song-order cut.
marks = sorted([(round(t * FPS), 0, i) for t, i in cuts] + [(round(s["at"] * FPS), 1, s["to"]) for s in switches], key=lambda m: (m[0], m[1]))
segs = []
for f, _, i in marks:
    if segs and segs[-1]["from"] == f: segs[-1]["id"] = i
    elif not segs or segs[-1]["id"] != i: segs.append({"id": i, "from": f})
# A switch that wins at a song-order cut's frame can leave two segments of one take back to back. They are contiguous
# frames of the same clip, so they are one segment: kept apart, a one-frame piece lost its frame in the concat and every
# later cut came a frame early ("Thank You Notes", 25 Nov: 6 frames lost, the last cuts 0.25 s early).
segs = [s for k, s in enumerate(segs) if k == 0 or s["id"] != segs[k - 1]["id"]]
for a, b in zip(segs, segs[1:] + [{"from": N}]): a["to"] = b["from"]
segs = [s for s in segs if s["to"] > s["from"]]

frames_cache = {}
def clip_frames(p):
    if p not in frames_cache: frames_cache[p] = int(probe(p, "stream=nb_read_frames", ("-count_frames", "-select_streams", "v:0")))
    return frames_cache[p]

ins, fl = [], []
for k, s in enumerate(segs):
    need = s["to"] - s["from"]
    if s["id"] == "black":
        fl.append(f"color=c=black:s={W}x{H}:r={FPS},trim=end_frame={need},setsar=1[v{k}]")
        print(f"black {s['from'] / FPS:7.2f}-{s['to'] / FPS:7.2f}")
        continue
    t = by_id[s["id"]]; p = swap.get(t["id"], f"{clips}/{t['id']}.mp4"); L = clip_frames(p)
    off = round(s["from"] - t["songFrom"] * FPS)
    if off < 0: print(f"  note: {t['id']} cut in {-off} frames before its song time; its first frame is held"); off = 0
    off = min(off, L - 1)
    take = min(need, L - off); hold = need - take
    s.update(clip=p.split("/")[-1], clipFrom=off, held=hold)
    ins += ["-i", p]
    fl.append(f"[{len(ins) // 2 - 1}:v]fps={FPS},trim=start_frame={off}:end_frame={off + take},setpts=PTS-STARTPTS,scale={W}:{H},setsar=1,"
              f"tpad=stop_mode=clone:stop={hold}[v{k}]")
    print(f"{t['id']:5} {s['from'] / FPS:7.2f}-{s['to'] / FPS:7.2f}  from frame {off:3} of {s['clip']}" + (f"  (held {hold / FPS:.2f} s)" if hold > 1 else ""))
fl.append("".join(f"[v{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0,fade=t=out:st={N / FPS - 2:.3f}:d=2[v]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-i", song, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", f"{len(ins) // 2}:a",
                "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
json.dump({"fps": FPS, "frames": N, "segments": [{**s, "fromS": round(s["from"] / FPS, 3), "toS": round(s["to"] / FPS, 3)} for s in segs]},
          open(out + ".segments.json", "w"), indent=1)
print("->", out)
