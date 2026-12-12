import os

import pandas as pd
from sqlalchemy.types import Date, Float, String

from db import get_engine

df = pd.read_csv(os.path.join("data", "processed", "kerala_clean.csv"), parse_dates=["date"])
print("Rows read:", len(df))

for col in ["state", "district", "market", "commodity", "variety", "grade"]:
    df[col] = df[col].astype(str).str.strip()

key = (df["date"].dt.strftime("%Y-%m-%d") + "|" + df["state"].str.lower() + "|" +
       df["district"].str.lower() + "|" + df["market"].str.lower() + "|" +
       df["commodity"].str.lower() + "|" + df["variety"].str.lower() + "|" +
       df["grade"].str.lower())
before = len(df)
df = df[~key.duplicated(keep="first")]
print("Rows removed as case-insensitive duplicates:", before - len(df))

limits = {"state": 40, "district": 60, "market": 100, "commodity": 60, "variety": 60, "grade": 40}
for col, n in limits.items():
    longest = int(df[col].str.len().max())
    print(f"Longest {col}: {longest} (limit {n})")
    assert longest <= n, f"{col} is too long for its column"

engine = get_engine()
df.to_sql(
    "stg_price", engine, if_exists="replace", index=False, chunksize=5000, method="multi",
    dtype={"date": Date(), "state": String(40), "district": String(60), "market": String(100),
           "commodity": String(60), "variety": String(60), "grade": String(40),
           "min_price": Float(), "max_price": Float(), "modal_price": Float()},
)
print("Loaded into stg_price:", len(df))

days = pd.date_range("2016-01-01", "2027-12-31", freq="D")
dim = pd.DataFrame({
    "date_key": days.date,
    "year": days.year,
    "month": days.month,
    "month_name": days.month_name(),
    "iso_week": days.isocalendar().week.astype(int).values,
    "weekday_num": days.weekday,
    "day_name": days.day_name(),
    "is_sunday": (days.weekday == 6).astype(int),
})
dim.to_sql("dim_date", engine, if_exists="append", index=False)
print("Loaded into dim_date:", len(dim))