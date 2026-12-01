"""Clean rerun of every cohort run (12 shapes by 2 variants, seed 0) into results/rerun/.

Uses the locked venv as is (no new build), with bytecode writing and reading off (-B,
PYTHONDONTWRITEBYTECODE, PYTHONPYCACHEPREFIX to a fresh empty dir) and torch/matplotlib
caches pointed at a fresh temp dir. Runs scripts/run_one.py as a subprocess; imports no
producer module. Never overwrites an existing output.
"""
import concurrent.futures as cf
import gzip
import json
import os
import subprocess
import sys
import tempfile
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
OUT = os.path.join(PKG, "results", "rerun")
COHORT = ("double_bended_line", "leaf1", "leaf2", "angle", "c", "g", "heee", "j", "j2", "khamesh", "line", "l")
VARIANTS = ("code", "paper")


def run(job, env):
    shape, variant = job
    name = f"{shape}-{variant}-seed0"
    res = os.path.join(OUT, name + ".json")
    rcp = os.path.join(OUT, "receipts", name + ".json.gz")
    if os.path.exists(res) or os.path.exists(rcp):
        return {"job": name, "skipped": True}
    cmd = [PY, "-B", os.path.join(PKG, "scripts", "run_one.py"), shape, variant, "0"]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=PKG, env=env, capture_output=True, text=True, timeout=1800)
    secs = round(time.time() - t0, 3)
    with gzip.open(rcp, "xt") as f:
        json.dump({"cmd": cmd, "returncode": p.returncode, "seconds": secs, "stdout": p.stdout, "stderr": p.stderr}, f)
    if p.returncode == 0:
        with open(res, "x") as f:
            f.write(p.stdout.strip().splitlines()[-1] + "\n")
    return {"job": name, "returncode": p.returncode, "seconds": secs}


def main():
    os.makedirs(os.path.join(OUT, "receipts"), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="study015-rerun-")
    env = dict(os.environ)
    env.update({"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": os.path.join(tmp, "pycache"),
                "PYTHONNOUSERSITE": "1", "TORCH_HOME": os.path.join(tmp, "torch"),
                "XDG_CACHE_HOME": os.path.join(tmp, "cache"), "MPLCONFIGDIR": os.path.join(tmp, "mpl")})
    jobs = [(s, v) for s in COHORT for v in VARIANTS]
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    with cf.ThreadPoolExecutor(workers) as ex, open(os.path.join(OUT, "progress.jsonl"), "a") as prog:
        for status in ex.map(lambda j: run(j, env), jobs):
            prog.write(json.dumps(status) + "\n")
            prog.flush()
            print(json.dumps(status), flush=True)


if __name__ == "__main__":
    main()
