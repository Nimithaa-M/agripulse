import glob
import os
import sys

import pandas as pd

commodity = sys.argv[1] if len(sys.argv) > 1 else "Tomato"
safe_name = commodity.replace("(", "").replace(")", "").replace(" ", "_")
folder = os.path.join("data", "raw", "kerala", safe_name)

files = sorted(glob.glob(os.path.join(folder, "*.csv")))
df = pd.concat((pd.read_csv(f) for f in files), ignore_index=True)
print("Files:", len(files), "| Rows:", len(df))

df["date"] = pd.to_datetime(df["Arrival_Date"], format="%d/%m/%Y", errors="coerce")
print("Unparseable dates:", df["date"].isna().sum())
print("Date range:", df["date"].min().date(), "to", df["date"].max().date())
print("Distinct days with data:", df["date"].nunique())
print("Markets:", df["Market"].nunique(), "| Districts:", df["District"].nunique())

print("\nRows per year:")
print(df.groupby(df["date"].dt.year).size().to_string())

print("\nMissing values per column:")
print(df.isna().sum().to_string())

for c in ["Min_Price", "Max_Price", "Modal_Price"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
print("\nPrice summary (Rs per quintal):")
print(df[["Min_Price", "Max_Price", "Modal_Price"]].describe().round(0).to_string())

key = ["Arrival_Date", "Market", "Variety", "Grade"]
print("\nExact duplicate rows:", df.duplicated().sum())
print("Duplicates on date+market+variety+grade:", df.duplicated(subset=key).sum())

print("\nVarieties:")
print(df["Variety"].value_counts().head(8).to_string())
print("\nGrades:")
print(df["Grade"].value_counts().head(8).to_string())

bad = df[(df["Min_Price"] > df["Max_Price"]) | (df["Modal_Price"] > df["Max_Price"]) | (df["Modal_Price"] < df["Min_Price"])]
print("\nRows where min, modal and max prices are inconsistent:", len(bad))