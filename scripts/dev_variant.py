"""Pre-seal discriminating-power check: one variant on the development slice (Bended Line)."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

import koopstudy  # noqa: E402

if __name__ == "__main__":
    variant, seed = sys.argv[1], int(sys.argv[2])
    rec = koopstudy.evaluate("bended_line", variant, seed)
    with integrity.open_new(os.path.join(PKG, "results", "dev", f"bended_line-{variant}-seed{seed}.json")) as f:
        json.dump(rec, f, indent=1)
    print(rec["dtwd_mean"], rec["sea_mean"], rec["mean_div_displacement"], flush=True)
