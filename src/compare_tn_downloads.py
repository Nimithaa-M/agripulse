import os

import pandas as pd

COMMODITIES = ["Banana", "Tomato", "Onion", "Potato", "Tapioca",
               "Ginger(Green)", "Brinjal", "Bhindi(Ladies Finger)"]
DAYS = [f"2026-12-0{d}" for d in range(1, 8)]
PRICE = ["Max_Price", "Min_Price", "Modal_Price"]
KEY = ["Arrival_Date", "Commodity", "Market", "Variety", "Grade"]


def load(folder):
    frames = []
    for d in DAYS:
        path = os.path.join("data", "raw", folder, "Tamil_Nadu", "2026", f"{d}.csv")
        frames.append(pd.read_csv(path, dtype=str, keep_default_na=False))
    df = pd.concat(frames, ignore_index=True)
    for c in PRICE:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


full = load("daily")
full = full[full["Commodity"].isin(COMMODITIES)].reset_index(drop=True)
small = load("daily_commodity")

print("Rows, full-day files (8 commodities):", len(full))
print("Rows, per-commodity files:           ", len(small))

cols = list(small.columns)
a = full[cols].sort_values(cols).reset_index(drop=True)
b = small[cols].sort_values(cols).reset_index(drop=True)
print("Identical after sorting, prices as numbers:", a.equals(b))

print("\nDuplicates on the key (date, commodity, market, variety, grade):")
print("  full =", full.duplicated(subset=KEY).sum(), "| per-commodity =", small.duplicated(subset=KEY).sum())

m = full.merge(small, on=KEY, how="outer", suffixes=("_full", "_small"), indicator=True)
print("\nMatching on the key:")
print(m["_merge"].value_counts().to_string())

both = m[m["_merge"] == "both"]
print("\nRows matched on the key whose prices differ:")
for c in PRICE:
    n = (both[c + "_full"].fillna(-1) != both[c + "_small"].fillna(-1)).sum()
    print(" ", c, n)

for c in ["District", "Commodity_Code", "State"]:
    n = (both[c + "_full"] != both[c + "_small"]).sum()
    print(" ", c, "differs in", n, "rows")