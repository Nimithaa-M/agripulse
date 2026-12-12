import glob
import os

import pandas as pd

COMMODITIES = ["Banana", "Tomato", "Onion", "Potato", "Tapioca",
               "Ginger(Green)", "Brinjal", "Bhindi(Ladies Finger)"]
PRICE = ["Max_Price", "Min_Price", "Modal_Price"]
KEY = ["Arrival_Date", "Commodity", "Market", "Variety", "Grade"]
DISTRICT_FIX = {
    "Alleppey": "Alappuzha",
    "Palakad": "Palakkad",
    "Thirssur": "Thrissur",
    "Kasargod": "Kasaragod",
    "Kozhikode(Calicut)": "Kozhikode",
}

files = sorted(glob.glob(os.path.join("data", "raw", "daily", "Kerala", "*", "*.csv")))
print("Day files:", len(files))

parts = []
for f in files:
    d = pd.read_csv(f, dtype=str, keep_default_na=False)
    if len(d):
        parts.append(d[d["Commodity"].isin(COMMODITIES)])
df = pd.concat(parts, ignore_index=True)
print("Rows kept (8 commodities):", len(df))

df["date"] = pd.to_datetime(df["Arrival_Date"], format="%d/%m/%Y", errors="coerce")
print("Rows with unreadable dates (removed):", df["date"].isna().sum())
df = df.dropna(subset=["date"])
df["Market"] = (df["Market"].str.strip()
                .str.replace(r"\s+", " ", regex=True)
                .str.replace(r"\s*APMC$", "", regex=True, case=False)
                .str.strip().str.title())
df["District"] = df["District"].str.strip().replace(DISTRICT_FIX)
print("Distinct markets after name cleaning:", df.groupby(["District", "Market"]).ngroups)

for c in PRICE:
    df[c] = pd.to_numeric(df[c], errors="coerce")

n = len(df)
df = df.drop_duplicates()
print("Exact duplicate rows removed:", n - len(df))
n = len(df)
df = df.drop_duplicates(subset=KEY, keep="first")
print("Rows sharing the same date, market, variety and grade removed:", n - len(df))

n = len(df)
df = df[(df["Modal_Price"] > 0) & (df["Min_Price"] > 0) & (df["Max_Price"] > 0)]
print("Rows with zero or missing prices removed:", n - len(df))
n = len(df)
df = df[(df["Min_Price"] <= df["Max_Price"]) &
        (df["Modal_Price"] >= df["Min_Price"]) &
        (df["Modal_Price"] <= df["Max_Price"])]
print("Rows with inconsistent min/modal/max removed:", n - len(df))

median = df.groupby("Commodity")["Modal_Price"].transform("median")
ratio = df["Modal_Price"] / median
outlier = (ratio > 10) | (ratio < 0.1)
print("Rows with extreme prices removed (over 10x or under 0.1x the commodity median):", int(outlier.sum()))
df = df[~outlier]
# --- Outlier rules ---
df = df.sort_values(["District", "Market", "Commodity", "Variety", "date"])
local_med = df.groupby(["District", "Market", "Commodity", "Variety"])["Modal_Price"].transform(
    lambda s: s.rolling(15, center=True, min_periods=5).median())
high_local = df["Modal_Price"] / local_med > 3
print("Too high vs the market's own median for the same variety:", int(high_local.sum()))
df = df[~high_local]

month = df["date"].dt.to_period("M")
state_med = df.groupby(["Commodity", month])["Modal_Price"].transform("median")
high_state = df["Modal_Price"] / state_med > 4
print("Too high vs the Kerala-wide median for that commodity and month:", int(high_state.sum()))
df = df[~high_state]

print("\nHighest remaining prices:")
print(df.nlargest(10, "Modal_Price")[["date", "Market", "Commodity", "Variety", "Modal_Price"]].to_string())
print("\nMax modal price per commodity after cleaning:")
print(df.groupby("Commodity")["Modal_Price"].max().to_string())

out = df.rename(columns={
    "Commodity": "commodity", "District": "district", "Market": "market",
    "Variety": "variety", "Grade": "grade", "Min_Price": "min_price",
    "Max_Price": "max_price", "Modal_Price": "modal_price"})
out["state"] = "Kerala"
out = out[["date", "state", "district", "market", "commodity", "variety",
           "grade", "min_price", "max_price", "modal_price"]].sort_values(
    ["date", "commodity", "market"]).reset_index(drop=True)

os.makedirs(os.path.join("data", "processed"), exist_ok=True)
out.to_csv(os.path.join("data", "processed", "kerala_clean.csv"), index=False)

print("\nFinal rows:", len(out))
print("Date range:", out["date"].min().date(), "to", out["date"].max().date())
print("\nRows per commodity:")
print(out["commodity"].value_counts().to_string())
print("\nRows per year:")
print(out.groupby(out["date"].dt.year).size().to_string())
print("\nModal price per commodity (Rs per quintal):")
print(out.groupby("commodity")["modal_price"].describe().round(0).to_string())