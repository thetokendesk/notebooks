"""Times one run of texgen.py: python3 bench.py"""
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
with tempfile.TemporaryDirectory() as out:
    start = time.perf_counter()
    subprocess.run([sys.executable, os.path.join(HERE, "texgen.py"), "--out", out], check=True, capture_output=True)
    seconds = time.perf_counter() - start
print(f"texgen.py took {seconds:.3f} s")
