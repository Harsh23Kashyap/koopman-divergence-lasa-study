"""Pre-seal baseline on the development slice (Bended Line), upstream loss, seeds from argv."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))

import numpy as np  # noqa: E402
from prt import integrity  # noqa: E402

import koopstudy  # noqa: E402


def main(seeds):
    out_dir = os.path.join(PKG, "results", "baseline")
    shipped = np.load(os.path.join(koopstudy.UPSTREAM, "data", "lasa_bended_line", "train.npy"))
    ours, _ = koopstudy.demo_pairs("bended_line", koopstudy.RESOLUTION)
    check = {"shipped_shape": list(shipped.shape), "ours_shape": list(ours.shape),
             "max_abs_diff": float(np.max(np.abs(shipped - ours))) if shipped.shape == ours.shape else None}
    with integrity.open_new(os.path.join(out_dir, "data-check.json")) as f:
        json.dump(check, f, indent=1)
    print(json.dumps(check))
    for seed in seeds:
        t0 = time.time()
        rec = koopstudy.evaluate("bended_line", "code", seed)
        rec["seconds"] = round(time.time() - t0, 1)
        with integrity.open_new(os.path.join(out_dir, f"bended_line-code-seed{seed}.json")) as f:
            json.dump(rec, f, indent=1)
        integrity.append_progress(os.path.join(out_dir, "progress.jsonl"),
                                  {k: rec[k] for k in ("shape", "variant", "seed", "dtwd_mean", "sea_mean", "mean_div_displacement", "seconds")})
        print(rec["seed"], rec["dtwd_mean"], rec["sea_mean"], rec["mean_div_displacement"], rec["seconds"], flush=True)


if __name__ == "__main__":
    main([int(s) for s in sys.argv[1:]] or [0])
