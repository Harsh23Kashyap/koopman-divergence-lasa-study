"""Worker: train and score one (shape, variant, seed); prints one JSON record."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import koopstudy  # noqa: E402

if __name__ == "__main__":
    shape, variant, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
    t0 = time.time()
    rec = koopstudy.evaluate(shape, variant, seed)
    rec["seconds"] = round(time.time() - t0, 1)
    print(json.dumps(rec))
