"""MiniMax H3 helpers for a Colab GPU, used by job.py: setup once (Torch 2.11 for CUDA 13.0, pinned ComfyUI, H3 INT8
weights from Hugging Face), start ComfyUI, check the graph against ComfyUI's own node specs, render one clip at a time.
Tested on a G4 (768x1344, 158 frames in about 71 s). FastH3 Omni 8-step INT8 with Kitchen attention and VSA 10%.
"""
import hashlib, importlib.metadata, importlib.util, json, math, os, re, shutil, subprocess, sys, threading, time, traceback
import urllib.error, urllib.request, uuid
from pathlib import Path

os.environ.update(HF_HUB_DISABLE_PROGRESS_BARS="1", HF_XET_HIGH_PERFORMANCE="1", PYTHONUNBUFFERED="1")
T0 = time.time()
JOB = Path("/content/job"); OUT = Path("/content/out"); CLIPS = OUT / "clips"
COMFY = Path("/content/ComfyUI"); MODELS = COMFY / "models"; COMFY_OUT = Path("/content/comfy_output")
for d in (OUT, CLIPS, COMFY_OUT):
    d.mkdir(parents=True, exist_ok=True)
CFG = json.loads((JOB / "config.json").read_text()); M = CFG["models"]; PINS = CFG["pins"]
BASE = "http://127.0.0.1:8188"
COMFY_PROC = None; OBJ = {}; LOG_LINES = []; LOG_LOCK = threading.Lock()
SHOW = re.compile(r"(?i)(error|exception|traceback|out of memory|total vram|device:|loaded (completely|partially)|missing|invalid|failed|fallback)")
PREFS = {"format": ["mp4", "auto"], "codec": ["h264", "auto"], "encoding": ["auto"]}
WIDGET_TYPES = {"INT", "FLOAT", "STRING", "BOOLEAN", "COMBO", "COMFY_DYNAMICCOMBO_V3"}
STATUS = {"phase": "starting", "started": T0, "heartbeat": T0, "setup": {}, "done": [], "failed": [], "current": None}
STATUS_LOCK = threading.Lock()


def say(msg):
    print(f"[{time.time() - T0:7.1f} s] {msg}", flush=True)


def write_json(path, data):
    tmp = path.with_name(path.name + ".partial")
    tmp.write_text(json.dumps(data, indent=2, default=str))
    os.replace(tmp, path)


def status(**kw):
    with STATUS_LOCK:
        STATUS.update(kw)
        STATUS["heartbeat"] = time.time()
        write_json(OUT / "status.json", STATUS)


def heartbeat():
    while True:
        time.sleep(10)
        try:
            status()
        except Exception:
            pass


def run(cmd, timeout=None):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError(f"command failed ({p.returncode}): {' '.join(map(str, cmd[:5]))}\n{(p.stdout + p.stderr)[-3000:]}")
    return p


def gpu_used_gb():
    p = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits", "-i", "0"],
                       capture_output=True, text=True)
    try:
        return round(float(p.stdout.strip()) * 1.048576 / 1000, 2)
    except Exception:
        return None


class PeakGPU:
    """Samples whole-device GPU memory with nvidia-smi (ComfyUI runs in another process)."""

    def __init__(self):
        self.peak, self._stop = 0.0, threading.Event()

    def _loop(self):
        while not self._stop.is_set():
            used = gpu_used_gb()
            if used is not None:
                self.peak = max(self.peak, used)
            self._stop.wait(1.0)

    def __enter__(self):
        self._t = threading.Thread(target=self._loop, daemon=True); self._t.start(); return self

    def __exit__(self, *a):
        self._stop.set(); self._t.join(timeout=5)


def http(method, path, body=None, timeout=60):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"} if data else {})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    return json.loads(raw) if raw else {}


def _pump(proc):
    with open(OUT / "comfyui.log", "a") as logf:
        for line in proc.stdout:
            line = line.rstrip("\n"); logf.write(line + "\n"); logf.flush()
            with LOG_LOCK:
                LOG_LINES.append(line)
            if SHOW.search(line):
                print(f"    comfy| {line[:300]}", flush=True)


# ---- graph check against /object_info ----

def spec_of(cls, name):
    d = OBJ[cls]["input"]
    for sect in ("required", "optional"):
        if name in d.get(sect, {}):
            return d[sect][name]
    return None


def combo_options(spec):
    t = spec[0]
    if isinstance(t, list):
        return t
    if t == "COMBO" and len(spec) > 1:
        return spec[1].get("options", [])
    return None


def value_ok(spec, v):
    t = spec[0]; opts = combo_options(spec)
    if opts is not None:
        return any(str(v) == str(o) for o in opts)
    o = spec[1] if len(spec) > 1 and isinstance(spec[1], dict) else {}
    if t == "INT":
        if isinstance(v, bool) or not isinstance(v, (int, float)) or int(v) != v:
            return False
    elif t == "FLOAT":
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return False
    elif t == "STRING":
        return isinstance(v, str)
    elif t == "BOOLEAN":
        return isinstance(v, bool)
    else:
        return True
    return not (("min" in o and v < o["min"]) or ("max" in o and v > o["max"]))


def fill_spec(key, spec, inputs, required):
    t = spec[0]; o = spec[1] if len(spec) > 1 and isinstance(spec[1], dict) else {}; short = key.split(".")[-1]
    if t == "COMFY_DYNAMICCOMBO_V3":
        opts = o.get("options", []); keys = [x.get("key") for x in opts]; val = inputs.get(key)
        if val not in keys:
            if not required and key not in inputs:
                return
            val = next((p for p in PREFS.get(short, []) if p in keys), o.get("default", keys[0] if keys else None))
            inputs[key] = val
        sub = next((x for x in opts if x.get("key") == val), {}).get("inputs") or {}
        if "required" not in sub and "optional" not in sub:
            sub = {"required": sub}
        for n, s in (sub.get("required") or {}).items():
            fill_spec(f"{key}.{n}", s, inputs, True)
        for n, s in (sub.get("optional") or {}).items():
            fill_spec(f"{key}.{n}", s, inputs, False)
        return
    if key in inputs or not required:
        return
    opts = combo_options(spec)
    if opts is not None:
        inputs[key] = next((p for p in PREFS.get(short, []) if any(str(p) == str(x) for x in opts)),
                           o.get("default", opts[0] if opts else None))
    elif "default" in o:
        inputs[key] = o["default"]


def check_graph(graph):
    problems = []
    for nid, node in graph.items():
        cls = node["class_type"]
        if cls not in OBJ:
            problems.append(f"node {nid}: unknown class {cls}"); continue
        d = OBJ[cls]["input"]; inputs = node["inputs"]
        for sect in ("required", "optional"):
            for name, spec in (d.get(sect) or {}).items():
                fill_spec(name, spec, inputs, sect == "required")
        known = set(d.get("required") or {}) | set(d.get("optional") or {}) | set(d.get("hidden") or {})
        for name, v in list(inputs.items()):
            if "." in name:
                continue
            if name not in known:
                problems.append(f"node {nid} {cls}: input '{name}' is not in its definition"); continue
            spec = spec_of(cls, name)
            if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0] in graph:
                continue
            t = spec[0]
            if (isinstance(t, list) or t in WIDGET_TYPES) and t != "COMFY_DYNAMICCOMBO_V3" and not value_ok(spec, v):
                problems.append(f"node {nid} {cls}.{name}: value {v!r} not accepted")
        for name, spec in (d.get("required") or {}).items():
            if name not in inputs and spec[0] != "COMFY_DYNAMICCOMBO_V3":
                problems.append(f"node {nid} {cls}: required input '{name}' missing")
    return problems


# ---- the two text-to-video graphs ----

ASPECTS = {"16:9": (16, 9), "9:16": (9, 16), "1:1": (1, 1), "4:3": (4, 3), "3:4": (3, 4)}


def canvas(aspect):
    """H3's canvas: 768 short edge, area capped at 768x1344, each side rounded to 32 (ComfyUI's adapt_canvas)."""
    w, h = ASPECTS[aspect]; r = w / h
    nw, nh = (768 * r, 768) if r >= 1 else (768, 768 / r)
    if nw * nh > 768 * 1344:
        s = math.sqrt(768 * 1344 / (nw * nh)); nw, nh = nw * s, nh * s
    return max(32, round(nw / 32) * 32), max(32, round(nh / 32) * 32)


def frames(seconds):
    """24 fps, snapped up to the model's 17k+5 frame grid (8 s = 192 frames exactly)."""
    n = max(5, round(seconds * 24))
    return n + (5 - n % 17) % 17


def graph_for(item):
    w, h = canvas(item.get("aspect", "16:9")); n = frames(float(item.get("seconds", 8)))
    seed = int(item.get("seed") or int(hashlib.sha256(item["id"].encode()).hexdigest()[:8], 16))
    model = item.get("model", "omni")
    g = {
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": M["te"], "type": "minimax", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": M["vv"]}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": M["av"]}},
        "7": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "6": {"class_type": "BasicGuider", "inputs": {"model": ["42", 0], "conditioning": ["5", 0]}},
        "9": {"class_type": "BasicScheduler", "inputs": {"model": ["42", 0], "scheduler": "simple", "steps": 8, "denoise": 1.0}},
        "10": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["7", 0], "guider": ["6", 0], "sampler": ["8", 0],
                                                                 "sigmas": ["9", 0], "latent_image": ["5", 1]}},
        "11": {"class_type": "VAEDecode", "inputs": {"samples": ["10", 0], "vae": ["3", 0]}},
        "12": {"class_type": "VAEDecodeAudio", "inputs": {"samples": ["10", 0], "vae": ["4", 0]}},
        "13": {"class_type": "CreateVideo", "inputs": {"images": ["11", 0], "audio": ["12", 0], "fps": 24, "bit_depth": 8}},
        "14": {"class_type": "SaveVideo", "inputs": {"video": ["13", 0], "filename_prefix": "h3/" + item["id"],
                                                     "format": "mp4", "format.codec": "h264"}},
    }
    if model == "omni":
        g.update({
            "1": {"class_type": "UNETLoader", "inputs": {"unet_name": M["omni_i8"], "weight_dtype": "default"}},
            "5": {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": {
                "clip": ["2", 0], "vae": ["3", 0], "audio_vae": ["4", 0], "prompt": item["prompt"],
                "width": w, "height": h, "length": n, "ref_image_size": "match"}},
            "8": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
            "40": {"class_type": "MiniMaxH3SigmaShift", "inputs": {"model": ["1", 0], "shift_video": 12.0, "shift_audio": 3.0}},
            "41": {"class_type": "ModelAttentionBackend", "inputs": {"model": ["40", 0], "attention": "comfy kitchen attention"}},
            "42": {"class_type": "BlockSparseAttention", "inputs": {
                "model": ["41", 0], "selection": "vsa", "selection.keep_percent": 10.0, "start_percent": 0.0, "end_percent": 1.0,
                "dense_blocks": "", "min_tokens": 0, "extra_tokens": 0, "sink_conditioning": "exact_kv_and_rows", "verbose": False}},
        })
    elif model == "fl2va":
        g.update({
            "1": {"class_type": "UNETLoader", "inputs": {"unet_name": M["fl2va_i8"], "weight_dtype": "default"}},
            "42": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1", 0], "lora_name": M["fl2va_turbo8"], "strength_model": 1.0}},
            "5": {"class_type": "MiniMaxH3ImageToVideo", "inputs": {
                "clip": ["2", 0], "vae": ["3", 0], "prompt": item["prompt"], "width": w, "height": h, "length": n}},
            "8": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}},
        })
    else:
        raise ValueError(f"unknown model {model!r} (omni or fl2va)")
    return g, {"width": w, "height": h, "frames": n, "seed": seed, "model": model}


def ffprobe(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,codec_name,pix_fmt,width,height,r_frame_rate,sample_rate,channels:format=duration",
                        "-of", "json", str(path)], capture_output=True, text=True)
    try:
        return json.loads(p.stdout)
    except Exception:
        return {}


def finish_clip(src, dst):
    """H.264 yuv420p MP4 with its audio, re-encoded only if ComfyUI wrote something else."""
    info = ffprobe(src)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    if v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p" and src.suffix.lower() == ".mp4":
        shutil.copy2(src, dst); return
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-map", "0:v:0", "-map", "0:a?", "-c:v", "libx264",
         "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(dst)])


def render(item):
    g, shape = graph_for(item)
    problems = check_graph(g)
    if problems:
        raise RuntimeError("graph check: " + "; ".join(problems))
    t = time.time()
    with PeakGPU() as peak:
        try:
            resp = http("POST", "/prompt", {"prompt": g, "client_id": str(uuid.uuid4())})
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"/prompt rejected the graph ({e.code}): {e.read().decode(errors='replace')[:3000]}")
        if resp.get("node_errors"):
            raise RuntimeError("node_errors: " + json.dumps(resp["node_errors"])[:3000])
        pid = resp["prompt_id"]
        while True:
            if COMFY_PROC.poll() is not None:
                raise RuntimeError(f"ComfyUI exited (code {COMFY_PROC.returncode})")
            try:
                h = http("GET", f"/history/{pid}", timeout=30)
            except Exception:
                h = {}
            st = h.get(pid, {}).get("status", {})
            if st.get("completed") or st.get("status_str") in ("success", "error"):
                entry = h[pid]; break
            if time.time() - t > 900:
                try:
                    http("POST", "/interrupt", {})
                except Exception:
                    pass
                raise TimeoutError("still rendering after 15 min; interrupted")
            time.sleep(2)
    secs = time.time() - t
    if st.get("status_str") == "error":
        msgs = [m for m in st.get("messages", []) if m and m[0] == "execution_error"]
        raise RuntimeError("ComfyUI: " + json.dumps(msgs[-1][1] if msgs else st, default=str)[:3000])
    files = []
    for node_out in (entry.get("outputs") or {}).values():
        for v in node_out.values():
            if isinstance(v, list):
                files += [COMFY_OUT / x.get("subfolder", "") / x["filename"] for x in v if isinstance(x, dict) and "filename" in x]
    files = [f for f in dict.fromkeys(files) if f.suffix.lower() in (".mp4", ".webm", ".mov", ".mkv")]
    if len(files) != 1:
        raise RuntimeError(f"expected one video, got {len(files)}")
    dst = CLIPS / (item["id"] + ".mp4"); finish_clip(files[0], dst)
    return {**shape, "renderSeconds": round(secs, 1), "peakGpuGB": peak.peak, "bytes": dst.stat().st_size,
            "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(), "probe": ffprobe(dst)}


# ---- setup ----

def setup():
    if not importlib.metadata.version("torch").startswith(CFG["torch"]):
        # Colab's image moved from Torch 2.11.0 to 2.14.1 by 9 Nov 2026; put the tested stack back first
        say("Installing Torch " + CFG["torch"] + " for CUDA 13.0 over " + importlib.metadata.version("torch"))
        status(phase="installing torch")
        run([sys.executable, "-m", "pip", "install", "-q", f"torch=={CFG['torch']}", "torchvision", f"torchaudio=={CFG['torch']}",
             "--index-url", "https://download.pytorch.org/whl/cu130"], timeout=900)
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError("no CUDA GPU")
    prop = torch.cuda.get_device_properties(0)
    info = {"gpu": prop.name, "gpuGB": round(prop.total_memory / 1e9, 1), "torch": torch.__version__, "cuda": torch.version.cuda}
    say(str(info)); status(phase="setup", setup=info)
    if prop.total_memory < 75e9:
        raise RuntimeError(f"{prop.name} has {info['gpuGB']} GB; H3 at INT8 peaked at 57-66 GB, so this needs an 80 GB card")
    if not torch.__version__.startswith(CFG["torch"]) or torch.version.cuda != "13.0":
        raise RuntimeError("Torch/CUDA differs from the tested stack: " + str(info))
    if shutil.disk_usage("/content").free < 70e9:
        raise RuntimeError("less than 70 GB of free disk")
    status(phase="installing ComfyUI")
    run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", "https://github.com/Comfy-Org/ComfyUI", str(COMFY)], timeout=300)
    run(["git", "-C", str(COMFY), "checkout", "-q", PINS["comfy"]["sha"]], timeout=300)
    req = [x for x in (COMFY / "requirements.txt").read_text().splitlines()
           if x.strip() and not re.match(r"^(torch|torchvision|torchaudio)(?:[<>=!~\s]|$)", x.strip())]
    q = Path("/content/requirements-no-torch.txt")
    q.write_text("\n".join([x for x in req if not x.strip().startswith("comfy-kitchen")] + ["comfy-kitchen==" + CFG["comfyKitchen"]]))
    run([sys.executable, "-m", "pip", "install", "-q", "-r", str(q)], timeout=900)
    for pkg in ("torchvision", "torchaudio"):
        if importlib.util.find_spec(pkg) is None:
            spec = pkg + "==" + torch.__version__.split("+")[0] if pkg == "torchaudio" else pkg
            run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", spec, "--index-url", "https://download.pytorch.org/whl/cu130"], timeout=300)
    status(phase="downloading weights")
    t = time.time()
    download("omni")
    info["weightsSeconds"] = round(time.time() - t, 1); status(setup=info)


DOWNLOADED = set()


def download(model):
    from huggingface_hub import snapshot_download
    if not DOWNLOADED:
        snapshot_download(PINS["base"]["repo"], revision=PINS["base"]["revision"], local_dir=str(MODELS), max_workers=8,
                          allow_patterns=[f"text_encoders/{M['te']}", f"vae/{M['vv']}", f"vae/{M['av']}"])
    if model in DOWNLOADED:
        return
    say(f"Downloading the {model} weights")
    if model == "omni":
        snapshot_download(PINS["omni"]["repo"], revision=PINS["omni"]["revision"], local_dir=str(MODELS), max_workers=8,
                          allow_patterns=[f"diffusion_models/{M['omni_i8']}"])
    else:
        snapshot_download(PINS["base"]["repo"], revision=PINS["base"]["revision"], local_dir=str(MODELS), max_workers=8,
                          allow_patterns=[f"diffusion_models/{M['fl2va_i8']}", f"loras/{M['fl2va_turbo8']}"])
    DOWNLOADED.add(model)


def start_comfy():
    global COMFY_PROC, OBJ
    status(phase="starting ComfyUI")
    COMFY_PROC = subprocess.Popen([sys.executable, "main.py", "--listen", "127.0.0.1", "--port", "8188", "--disable-auto-launch",
                                   "--use-pytorch-cross-attention", "--output-directory", str(COMFY_OUT)],
                                  cwd=COMFY, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    threading.Thread(target=_pump, args=(COMFY_PROC,), daemon=True).start()
    st = time.time()
    while True:
        if COMFY_PROC.poll() is not None:
            raise RuntimeError("ComfyUI exited at startup; see comfyui.log")
        try:
            http("GET", "/system_stats", timeout=3); break
        except Exception:
            if time.time() - st > 240:
                raise RuntimeError("ComfyUI did not start in 4 min")
            time.sleep(2)
    OBJ = http("GET", "/object_info", timeout=120)


def requests_list():
    try:
        return json.loads((JOB / "requests.json").read_text()).get("items", [])
    except Exception:
        return None  # mid-upload or missing: read again on the next pass


def main():
    try:
        fd = os.open("/content/job/started.lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.close(fd)
    except FileExistsError:
        print("A worker already started in this session; not starting a second.", flush=True); return
    status()
    threading.Thread(target=heartbeat, daemon=True).start()
    try:
        setup(); start_comfy()
    except BaseException as e:
        say("SETUP FAILED: " + str(e)); status(phase="failed", error=str(e), traceback=traceback.format_exc()); raise
    status(phase="ready", setupSeconds=round(time.time() - T0, 1)); say("Ready.")
    while True:
        if (JOB / "STOP").exists():
            status(phase="stopped", current=None); time.sleep(5); continue
        items = requests_list()
        done = set(STATUS["done"]) | {f["id"] for f in STATUS["failed"]}
        todo = [x for x in (items or []) if x.get("id") not in done]
        if not todo:
            status(phase="idle", current=None); time.sleep(3); continue
        item = todo[0]; t = time.time()
        status(phase="rendering", current={"id": item["id"], "since": t})
        say(f"Rendering {item['id']} ({item.get('model', 'omni')}, {item.get('seconds', 8)} s, {item.get('aspect', '16:9')})")
        try:
            download(item.get("model", "omni"))
            rec = {"id": item["id"], "status": "ok", **render(item), "prompt": item["prompt"]}
            say(f"Done {item['id']}: {rec['renderSeconds']} s, peak {rec['peakGpuGB']} GB")
            with STATUS_LOCK:
                STATUS["done"].append(item["id"])
        except Exception as e:
            rec = {"id": item["id"], "status": "failed", "error": str(e)[:4000], "prompt": item["prompt"]}
            say(f"FAILED {item['id']}: {e}")
            with STATUS_LOCK:
                STATUS["failed"].append({"id": item["id"], "error": str(e)[:500]})
        rec["wallSeconds"] = round(time.time() - t, 1)
        write_json(CLIPS / (item["id"] + ".json"), rec)
        status(current=None)


if __name__ == "__main__":
    main()
