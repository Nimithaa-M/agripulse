import glob
import os
import sys

import pandas as pd

STATE, FOLDER = sys.argv[1], sys.argv[2]
Y0, Y1 = int(sys.argv[3]), int(sys.argv[4])
state_dir = STATE.replace(" ", "_")
PRICE = ["Max_Price", "Min_Price", "Modal_Price"]
KEY = ["Arrival_Date", "Commodity", "Market", "Variety", "Grade"]

files = []
for y in range(Y0, Y1 + 1):
    files += sorted(glob.glob(os.path.join("data", "raw", FOLDER, state_dir, str(y), "*.csv")))
print("Day files:", len(files))
df = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in files], ignore_index=True)
print("Rows read:", len(df))

df["date"] = pd.to_datetime(df["Arrival_Date"], format="%d/%m/%Y", errors="coerce")
print("Unreadable dates removed:", int(df["date"].isna().sum()))
df = df.dropna(subset=["date"])
df["Market"] = (df["Market"].str.strip().str.replace(r"\s+", " ", regex=True)
                .str.replace(r"\s*APMC$", "", regex=True, case=False).str.strip().str.title())
df["District"] = df["District"].str.strip().str.title()
for c in PRICE:
    df[c] = pd.to_numeric(df[c], errors="coerce")

n = len(df)
df = df.drop_duplicates()
print("Exact duplicates removed:", n - len(df))
n = len(df)
df = df.drop_duplicates(subset=KEY, keep="first")
print("Same date/market/variety/grade removed:", n - len(df))
n = len(df)
df = df[(df["Modal_Price"] > 0) & (df["Min_Price"] > 0) & (df["Max_Price"] > 0)]
print("Zero or missing prices removed:", n - len(df))
n = len(df)
df = df[(df["Min_Price"] <= df["Max_Price"]) & (df["Modal_Price"] >= df["Min_Price"])
        & (df["Modal_Price"] <= df["Max_Price"])]
print("Inconsistent min/modal/max removed:", n - len(df))

med = df.groupby("Commodity")["Modal_Price"].transform("median")
r = df["Modal_Price"] / med
bad = (r > 10) | (r < 0.1)
print("Extreme prices removed (10x rule):", int(bad.sum()))
df = df[~bad]
df = df.sort_values(["District", "Market", "Commodity", "Variety", "date"])
lm = df.groupby(["District", "Market", "Commodity", "Variety"])["Modal_Price"].transform(
    lambda s: s.rolling(15, center=True, min_periods=5).median())
hi = df["Modal_Price"] / lm > 3
print("Too high vs market's own median:", int(hi.sum()))
df = df[~hi]
month = df["date"].dt.to_period("M")
sm = df.groupby(["Commodity", month])["Modal_Price"].transform("median")
hs = df["Modal_Price"] / sm > 4
print("Too high vs state-wide monthly median:", int(hs.sum()))
df = df[~hs]

out = df.rename(columns={"Commodity": "commodity", "District": "district", "Market": "market",
                         "Variety": "variety", "Grade": "grade", "Min_Price": "min_price",
                         "Max_Price": "max_price", "Modal_Price": "modal_price"})
out["state"] = STATE
out = out[["date", "state", "district", "market", "commodity", "variety", "grade",
           "min_price", "max_price", "modal_price"]].sort_values(["date", "commodity", "market"])
os.makedirs(os.path.join("data", "processed"), exist_ok=True)
path = os.path.join("data", "processed", f"{state_dir.lower()}_{Y0}_{Y1}_clean.csv")
out.to_csv(path, index=False)

print("\nFinal rows:", len(out), "->", path)
print("Date range:", out["date"].min().date(), "to", out["date"].max().date())
print("\nRows per commodity:")
print(out["commodity"].value_counts().to_string())
print("\nDistricts:")
print(out["district"].value_counts().to_string())
print("\nMarkets:", out["market"].nunique())
print("\nModal price per commodity:")
print(out.groupby("commodity")["modal_price"].describe().round(0).to_string())