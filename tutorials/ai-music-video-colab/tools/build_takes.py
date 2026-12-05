"""Build the H3 job's take list from your shot list.

    python3 tools/build_takes.py <song folder> <shots.json> <job folder>

shots.json (see shots.example.json) names the song, its isolated vocal, its line timings (lines.json from step 3) and
the pictures folder, describes each character once
("characters": {"A": "...", "B": "...", "G": "nobody: a video-game scene"}), and lists the shots in order:
{"id", "kind": "sing" | "play", "who", "picture" (under the pictures folder), "wear", "shot" (place and framing),
"move" (a key of MOVE below), "action", and either "lines": [first, last] (line indexes, sung) or "window": [from, to]
(song seconds, nobody sings)}. Each shot's start picture is cut to H3's 1344x768, and its <Audio 1> is that window of
the isolated vocal (sung shots) or of the song (others), 2-15 s. Frames are on H3's 17k+5 grid at 24 fps.
The camera-move sentences below are ones that MiniMax H3 follows well.
"""
import json, math, subprocess, sys
M, SHOTS, J = sys.argv[1], sys.argv[2], sys.argv[3]
S = json.load(open(SHOTS)); L = json.load(open(f"{M}/{S['lines']}")); P = f"{M}/{S['pictures']}"
subprocess.run(["mkdir", "-p", f"{J}/inputs"], check=True)
MOVE = {
  "static": "The camera holds a static shot.",
  "push": "From the first frame, the camera pushes in with large amplitude at slow speed toward her, ending waist up.",
  "push_close": "From the first frame, the camera pushes in with large amplitude at slow speed toward her face, ending on a close-up of her face.",
  "push_tv": "From the first frame, the camera pushes in with large amplitude at slow speed toward the TV screen.",
  "arc": "From the first frame, the camera arcs around her with large amplitude at slow speed, a quarter turn to her side.",
  "crane": "From the first frame, the camera pedestals up with large amplitude at slow speed, rising above her until it looks down on the city.",
  "crash": "The camera holds still for a moment, then zooms in with large amplitude at fast speed onto her face and holds there.",
  "pan": "The camera pans right with large amplitude at slow speed across the scene.",
  "push_him": "From the first frame, the camera pushes in with large amplitude at slow speed toward him, ending waist up.",
  "push_crowd": "From the first frame, the camera pushes in with large amplitude at slow speed toward the man at the front of the crowd.",
  "push_obj": "From the first frame, the camera pushes in with large amplitude at slow speed toward the object in the middle of the frame.",
  "push_close_him": "From the first frame, the camera pushes in with large amplitude at slow speed toward his face, ending on a close-up of his face.",
  "arc_him": "From the first frame, the camera arcs around him with large amplitude at slow speed, a quarter turn to his side.",
  "crash_him": "The camera holds still for a moment, then zooms in with large amplitude at fast speed onto his face and holds there.",
  "push_them": "From the first frame, the camera pushes in with large amplitude at slow speed toward the two of them, ending waist up.",
  "crane_up": "From the first frame, the camera pedestals up with large amplitude at slow speed, rising to look down on the whole scene.",
  "push_group": "From the first frame, the camera pushes in with large amplitude at slow speed toward the people at the table.",
}
takes = []
for sh in S["shots"]:
    if "lines" in sh:
        # "lead"/"tail" (seconds, optional) widen a sung take before its first word and after its last, so it can cover a
        # stretch around the line.
        i, k = sh["lines"]; a, b = L[i]["start"] - sh.get("lead", 0.25), L[k]["end"] + sh.get("tail", 0.35)
        line = sh.get("words") or " ".join(L[n]["line"] for n in range(i, k + 1))
    else:
        a, b = sh["window"]; line = ""
    a = max(0.0, a); dur = b - a
    frames = 17 * math.ceil((dur * 24 + 6 - 5) / 17) + 5
    first = sh["picture"].split("/")[-1].replace(".png", "-1344.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{P}/{sh['picture']}", "-vf",
                    "scale=1344:768:force_original_aspect_ratio=increase,crop=1344:768:(iw-1344)/2:(ih-768)*0.05", f"{J}/inputs/{first}"], check=True)
    voice = f"ref-{sh['id']}.wav"; src = f"{M}/{S['vocal']}" if sh["kind"] == "sing" else f"{M}/{S['song']}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-t", f"{min(max(dur, 2.0), 15.0):.2f}", "-i", src,
                    "-ac", "2", "-ar", "32000", f"{J}/inputs/{voice}"], check=True)
    takes.append({"id": sh["id"], "kind": sh["kind"], "who": sh["who"], "whoText": S["characters"][sh["who"]], "wear": sh.get("wear", ""),
                  "seed": 6100 + len(takes), "frames": frames, "songFrom": round(a, 3), "songTo": round(b, 3), "speech": [0.0, round(dur, 3)],
                  "line": line, "first": first, "voice": voice, "shot": sh["shot"], "move": MOVE[sh["move"]], "action": sh["action"]})
    if sh.get("sings"):  # who the voice is: "her" (default), "his" (shouts), "their" (a crowd of men), "him" (sings), "rap",
        # "family" (men and women shouting together), "says" (a man speaking), "she_says" (the singer speaking)
        takes[-1]["sings"] = sh["sings"]
    if sh.get("keep"):  # what the take must keep of this character ("his mullet, denim vest, wardrobe and setting")
        takes[-1]["keep"] = sh["keep"]
json.dump({"note": f"From {SHOTS}. songFrom/songTo place each take in the song.", "takes": takes}, open(f"{J}/takes.json", "w"), indent=1)
cover = sorted((t["songFrom"], t["songTo"]) for t in takes)
print(len(takes), "takes,", round(sum(t["frames"] for t in takes) / 24, 1), "s of video; uncovered:",
      [(round(cover[i][1], 2), round(cover[i + 1][0], 2)) for i in range(len(cover) - 1) if cover[i + 1][0] - cover[i][1] > 0.05])
