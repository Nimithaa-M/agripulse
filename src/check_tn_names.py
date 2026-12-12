import pandas as pd
a = pd.read_csv(r"data\raw\daily_commodity\Tamil_Nadu\2026\2026-02-25.csv", dtype=str, keep_default_na=False)
b = pd.read_csv(r"data\raw\daily_commodity\Tamil_Nadu\2026\2026-03-03.csv", dtype=str, keep_default_na=False)
ka = set(zip(a["District"], a["Market"]))
kb = set(zip(b["District"], b["Market"]))
print("Feb 25 markets:", len(ka), "| Mar 3 markets:", len(kb), "| in both:", len(ka & kb))
print("\nOnly on Mar 3 (first 15):")
for x in sorted(kb - ka)[:15]:
    print(" ", x)
print("\nOnly on Feb 25 (first 15):")
for x in sorted(ka - kb)[:15]:
    print(" ", x)