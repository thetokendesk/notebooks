"""Checks that texgen.py still makes exactly the same files: python3 check.py"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ref = json.load(open(os.path.join(HERE, "reference.json")))
with tempfile.TemporaryDirectory() as out:
    run = subprocess.run([sys.executable, os.path.join(HERE, "texgen.py"), "--seed", str(ref["seed"]), "--out", out], capture_output=True, text=True)
    if run.returncode != 0:
        print(run.stderr.strip()[-2000:])
        print("FAIL: texgen.py exited with", run.returncode)
        sys.exit(1)
    bad = []
    for name, digest in ref["sha256"].items():
        path = os.path.join(out, name)
        got = hashlib.sha256(open(path, "rb").read()).hexdigest() if os.path.exists(path) else "missing"
        if got != digest:
            bad.append(name)
    if bad:
        print("FAIL: not bit-identical:", ", ".join(bad))
        sys.exit(1)
    print("PASS: tiles.png and fields.bin are bit-identical")
