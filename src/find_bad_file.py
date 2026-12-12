import glob
import os

import pandas as pd

folder = os.path.join("data", "raw", "kerala", "Tomato")
files = sorted(glob.glob(os.path.join(folder, "*.csv")))
print("Files:", len(files))

bad = []
for f in files:
    try:
        pd.read_csv(f)
    except Exception as e:
        bad.append(f)
        print("\nFAILED:", f)
        print("  ", type(e).__name__, str(e)[:150])
        with open(f, "r", encoding="utf-8", errors="replace", newline="") as fh:
            lines = fh.read().split("\n")
        print("   header:", lines[0][:200])
        for i in range(max(0, 528), min(len(lines), 533)):
            print(f"   line {i + 1}:", repr(lines[i][:300]))

print("\nBad files:", len(bad))