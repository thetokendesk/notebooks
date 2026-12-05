"""MiniMax H3 singing takes on Colab (ComfyUI, FastH3 Omni 8-step INT8, Kitchen attention, VSA 10%): each take starts on
its own picture and sings its line(s) in the voice of that window of the isolated vocal (<Audio 1>); silent shots act
without words. Reads /content/job/takes.json and inputs/, writes /content/out/clips/ and result.json.
"""
import json, re, shutil, subprocess, sys, time, urllib.error, uuid
from pathlib import Path

sys.path.insert(0, "/content/job")
import h3worker as W  # noqa: E402  (reads /content/job/config.json)

JOB = Path("/content/job"); OUT = Path("/content/out"); CLIPS = OUT / "clips"; CLIPS.mkdir(parents=True, exist_ok=True)
T0 = time.time()
TAKES = json.loads((JOB / "takes.json").read_text())["takes"]
TEMPLATE = json.loads((JOB / "graph.json").read_text())
RESULT = {"takes": [], "started": T0}


def save():
    RESULT["elapsed_s"] = round(time.time() - T0, 1)
    W.write_json(OUT / "result.json", RESULT)


WHO = {
    "A": "the singer: a woman in her early twenties with a short silver-white bob with one teal streak on the right, small silver hoop earrings and a thin black headset microphone",
    "B": "the player: a young man with dark curly hair and round amber-tinted glasses in a cream varsity jacket with circuit-pattern sleeves",
    "G": "nobody: a video-game scene",
}


def last_frame(take):
    """The frame an end picture (`last` in takes.json) is pinned on: the last multiple of 17 before the take ends
    `lastFrame` in the take overrides it, for a take the cut leaves before its end."""
    return take.get("lastFrame") or (take["frames"] - 1) // 17 * 17


def prompt_for(take):
    T = take["frames"] / 24
    shot = take["shot"] + " The video begins exactly on Picture 1 and keeps its people, wardrobe, room and light. " + take["move"]
    subject = f"<Subject 1> (S1) is {take.get('whoText') or WHO[take['who']]}, {take.get('wear', '')}. Appearance reference <Picture 1>."
    end = ""
    if take.get("last"):
        shot += f" The camera move ends exactly on Picture 2 at {last_frame(take) / 24:.2f}s, one continuous shot with no cut."
        end = f"\nFrame {last_frame(take)}: enforce <Picture 2> as the composition anchor."
    if take["kind"] != "sing":
        return f"""subject_definitions:
{subject}
<Picture 1> is the first frame of the take.{chr(10) + '<Picture 2> is where the camera move ends: the same room and person from another angle.' if take.get('last') else ''}
summary:
[reference generation{' + keyframe completion' if take.get('last') else ''}] Generate the new directed shot using the assigned references.
{shot}
retention_analysis:
Preserve the identity, wardrobe and setting of Picture 1. Frame 0: enforce <Picture 1> as the composition anchor.{end}
detailed_description:
[Shot 1] {shot}
0.000–{T:.3f}s: {take['action']} Nobody speaks or sings.
overall_soundscape:
No dialogue and no singing. Quiet ambience only.
non_diegetic_music:
None; the song is added later as a separate stem."""
    a, b = take["speech"]
    # Who the voice is: "her" the singer (default), "his" one man shouting, "their" a crowd of men, "him" a man singing,
    # "rap" a man rapping, "family" men and women shouting together, "says" a man speaking, "she_says" the singer speaking.
    v = take.get("sings", "her")
    voice = {"her": "her singing voice, its pitch, melody and rhythm", "his": "his voice, its pitch and rhythm",
             "their": "a crowd of men shouting together, its pitch and rhythm",
             "him": "his singing voice, its pitch, melody and rhythm", "rap": "his rapping voice, its pitch, flow and rhythm",
             "family": "a family of men and women shouting together, its pitch and rhythm",
             "says": "his speaking voice, its pitch and rhythm", "she_says": "her speaking voice, its pitch and rhythm"}[v]
    # What to keep comes from the take ("keep" in the shot list).
    keep = take.get("keep") or ("the teal streak on the right of her hair, the headset microphone, wardrobe and setting" if v == "her"
            else "his curly hair and round amber-tinted glasses, wardrobe and setting")
    does = {"her": "sings to the camera on the same melody and rhythm as <Audio 1>",
            "his": "shouts to the camera on the same rhythm as <Audio 1>",
            "their": "and the men behind him shout together to the camera on the same rhythm as <Audio 1>",
            "him": "sings to the camera on the same melody and rhythm as <Audio 1>",
            "rap": "raps to the camera on the same flow and rhythm as <Audio 1>, with rapper hand gestures",
            "family": "all shout together toward the camera on the same rhythm as <Audio 1>, every mouth open on the words",
            "says": "speaks on the same rhythm as <Audio 1>", "she_says": "speaks to the camera on the same rhythm as <Audio 1>"}[v]
    sound = {"her": "Her sung vocal only, a cappella, in the timbre and melody of <Audio 1>.",
             "his": "His shouted voice only, in the timbre of <Audio 1>.",
             "their": "The men's shouted voices only, together, in the timbre of <Audio 1>.",
             "him": "His sung vocal only, a cappella, in the timbre and melody of <Audio 1>.",
             "rap": "His rapped vocal only, a cappella, in the timbre and rhythm of <Audio 1>.",
             "family": "The family's shouted voices only, together, in the timbre of <Audio 1>.",
             "says": "His spoken voice only, in the timbre of <Audio 1>.",
             "she_says": "Her spoken voice only, in the timbre of <Audio 1>."}[v]
    return f"""subject_definitions:
{subject}
<Picture 1> is the first frame of the take.

<Audio 1> is the voice-timbre reference for <Subject 1> (S1): {voice}. Generate only this character's intended words, not the reference transcript.
summary:
[reference generation + keyframe completion] Generate the new directed shot using the assigned references and timeline guides.
{shot}
Start: {{}}
End: {{}}
retention_analysis:
Preserve the referenced identity, {keep}. Voice samples provide timbre and melody only; do not copy their words.
Frame 0: enforce <Picture 1> as the composition anchor.
detailed_description:
[Shot 1] {shot}
{a:.3f}–{b:.3f}s: <Subject 1> (S1), in the voice referenced from <Audio 1>, {does}, {take['action']} <d>[English] {take["line"]}</d>
{b:.3f}–{T:.3f}s: <Subject 1> holds the last expression.
Visible singers articulate their own assigned words, lips clearly shaping every word.
overall_soundscape:
{sound} No instruments.
non_diegetic_music:
None; the backing track is added later as a separate stem."""


def graph_for(take):
    g = json.loads(json.dumps(TEMPLATE))
    g["20"]["inputs"]["image"] = take["first"]
    g["30"]["inputs"]["audio"] = take["voice"]
    n = g["5"]["inputs"]
    n.update(prompt=prompt_for(take), width=1344, height=768, length=take["frames"])
    g["7"]["inputs"]["noise_seed"] = take["seed"]
    g["14"]["inputs"]["filename_prefix"] = "full/" + take["id"]
    if take.get("last"):  # end picture: a second reference, guided onto the take's last multiple of 17
        g["21"] = {"class_type": "LoadImage", "inputs": {"image": take["last"]}}
        n["ref_images.ref_image_1"] = ["21", 0]
        g["51"] = {"class_type": "MiniMaxH3AddGuide", "inputs": {"positive": ["50", 0], "vae": ["3", 0], "latent": ["5", 1],
                                                                 "image": ["21", 0], "frame_idx": last_frame(take)}}
        g["6"]["inputs"]["conditioning"] = ["51", 0]
    return g


def sampler_seconds(lines):
    """The sampler's own elapsed time from its last tqdm update ('8/8 [01:02<00:00, ...]')."""
    best = None
    for line in lines:
        for m in re.finditer(r"(\d+)/(\d+) \[(\d+):(\d+)<", line):
            if m.group(1) == m.group(2):
                best = int(m.group(3)) * 60 + int(m.group(4))
    return best


def render(take):
    g = graph_for(take)
    # the handoff frame was written after ComfyUI listed its input folder: read LoadImage's file list again
    W.OBJ["LoadImage"] = W.http("GET", "/object_info/LoadImage", timeout=60)["LoadImage"]
    problems = W.check_graph(g)
    if problems:
        raise RuntimeError("graph check: " + "; ".join(problems))
    (OUT / f"{take['id']}-executed-workflow.json").write_text(json.dumps(g, indent=2))
    W.http("POST", "/h3_trial_audit/reset", {})
    with W.LOG_LOCK:
        start_line = len(W.LOG_LINES)
    t = time.time()
    with W.PeakGPU() as peak:
        try:
            resp = W.http("POST", "/prompt", {"prompt": g, "client_id": str(uuid.uuid4())})
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"/prompt rejected the graph ({e.code}): {e.read().decode(errors='replace')[:3000]}")
        if resp.get("node_errors"):
            raise RuntimeError("node_errors: " + json.dumps(resp["node_errors"])[:3000])
        pid = resp["prompt_id"]
        while True:
            if W.COMFY_PROC.poll() is not None:
                raise RuntimeError(f"ComfyUI exited (code {W.COMFY_PROC.returncode})")
            try:
                h = W.http("GET", f"/history/{pid}", timeout=30)
            except Exception:
                h = {}
            st = h.get(pid, {}).get("status", {})
            if st.get("completed") or st.get("status_str") in ("success", "error"):
                entry = h[pid]; break
            if time.time() - t > 600:
                W.http("POST", "/interrupt", {})
                raise TimeoutError("still rendering after 10 min; interrupted")
            time.sleep(2)
    secs = time.time() - t
    with W.LOG_LOCK:
        lines = W.LOG_LINES[start_line:]
    if st.get("status_str") == "error":
        msgs = [m for m in st.get("messages", []) if m and m[0] == "execution_error"]
        raise RuntimeError("ComfyUI: " + json.dumps(msgs[-1][1] if msgs else st, default=str)[:3000])
    ts = {m[0]: m[1].get("timestamp") for m in st.get("messages", []) if m and isinstance(m[1], dict)}
    comfy_s = (ts["execution_success"] - ts["execution_start"]) / 1000 if ts.get("execution_start") and ts.get("execution_success") else None
    files = []
    for node_out in (entry.get("outputs") or {}).values():
        for v in node_out.values():
            if isinstance(v, list):
                files += [W.COMFY_OUT / x.get("subfolder", "") / x["filename"] for x in v if isinstance(x, dict) and "filename" in x]
    files = [f for f in dict.fromkeys(files) if f.suffix.lower() in (".mp4", ".webm", ".mov", ".mkv")]
    if len(files) != 1:
        raise RuntimeError(f"expected one video, got {len(files)}")
    dst = CLIPS / (take["id"] + ".mp4"); W.finish_clip(files[0], dst)
    audit = W.http("GET", "/h3_trial_audit"); counts = audit.get("counts", {})
    sparse = sum(counts.get(k, {}).get("success", 0) for k in ("sol_attn", "sol_attn_chunked"))
    errors = sum(v.get("errors", 0) for v in counts.values())
    return dst, {"renderSeconds": round(secs, 1), "comfySeconds": comfy_s, "samplerSeconds": sampler_seconds(lines),
                 "peakGpuGB": peak.peak, "vsaKernelCalls": sparse, "kernelErrors": errors, "kernelAudit": counts}


def main():
    W.status()
    W.setup()
    RESULT["setup"] = W.STATUS.get("setup"); RESULT["setupInstallSeconds"] = round(time.time() - T0, 1); save()
    inp = W.COMFY / "input"; inp.mkdir(exist_ok=True)
    for f in (JOB / "inputs").iterdir():
        shutil.copy2(f, inp / f.name)
    dest = W.COMFY / "custom_nodes" / "h3_trial_audit"; dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(JOB / "audit.py", dest / "__init__.py")
    W.start_comfy()
    RESULT["readySeconds"] = round(time.time() - T0, 1); save()
    W.say("ComfyUI ready")
    for take in TAKES:
        W.say(f"TAKE {take['id']} start ({take['frames']} frames, first frame {take['first']})")
        rec = {"id": take["id"], "kind": take["kind"], "seed": take["seed"], "frames": take["frames"], "first": take["first"], "last": take.get("last"), "line": take["line"]}
        try:
            dst, r = render(take)
            rec.update(r, status="ok")
            if not r["vsaKernelCalls"] or r["kernelErrors"]:
                rec["warning"] = "VSA kernels did not run cleanly"
            W.say(f"TAKE {take['id']} DONE: {r['renderSeconds']} s wall, sampler {r['samplerSeconds']} s, peak {r['peakGpuGB']} GB")
        except Exception as e:
            rec.update(status="failed", error=str(e)[:4000]); W.say(f"TAKE {take['id']} FAILED: {e}")
        RESULT["takes"].append(rec); save()
    RESULT["status"] = "complete" if all(t["status"] == "ok" for t in RESULT["takes"]) and len(RESULT["takes"]) == len(TAKES) else "partial"
    save()
    W.say("ALL DONE")


if __name__ == "__main__":
    try:
        main()
    finally:
        try:
            if W.COMFY_PROC and W.COMFY_PROC.poll() is None:
                W.COMFY_PROC.terminate()
        except Exception:
            pass
        save()
