import glob, os
import pandas as pd

files = sorted(glob.glob(os.path.join("data", "raw", "daily_commodity", "Tamil_Nadu", "*", "*.csv")))
df = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in files], ignore_index=True)
df["date"] = pd.to_datetime(df["Arrival_Date"], format="%d/%m/%Y")
df["Modal_Price"] = pd.to_numeric(df["Modal_Price"], errors="coerce")
df["uzhavar"] = df["Market"].str.contains("Uzhavar", case=False)
df["month"] = df["date"].dt.to_period("M")

print("Share of rows from Uzhavar Sandhai markets, by month:")
print(df.groupby("month")["uzhavar"].mean().round(2).to_string())

for c in ["Tomato", "Onion", "Banana"]:
    t = df[df["Commodity"] == c].pivot_table(index="month", columns="uzhavar", values="Modal_Price", aggfunc="mean").round(0)
    print(f"\nAverage modal price, {c} (False = other markets, True = Uzhavar Sandhai):")
    print(t.to_string())