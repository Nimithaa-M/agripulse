import glob, os
import pandas as pd

files = sorted(glob.glob(os.path.join("data", "raw", "daily_commodity", "Tamil_Nadu", "2026", "*.csv")))
print("Files so far:", len(files))
for f in files[-25:]:
    d = pd.read_csv(f, dtype=str, keep_default_na=False)
    print(os.path.basename(f), "| rows", len(d), "| exact dups", int(d.duplicated().sum()),
          "| markets", d["Market"].nunique(), "| commodities", d["Commodity"].nunique())