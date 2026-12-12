import sys

import pandas as pd
from sqlalchemy.types import Date, Float, String

from db import get_engine

df = pd.read_csv(sys.argv[1], parse_dates=["date"])
print("Rows read:", len(df))
for col in ["state", "district", "market", "commodity", "variety", "grade"]:
    df[col] = df[col].astype(str).str.strip()
key = (df["date"].dt.strftime("%Y-%m-%d") + "|" + df["state"].str.lower() + "|" + df["district"].str.lower()
       + "|" + df["market"].str.lower() + "|" + df["commodity"].str.lower() + "|"
       + df["variety"].str.lower() + "|" + df["grade"].str.lower())
before = len(df)
df = df[~key.duplicated(keep="first")]
print("Case-insensitive duplicates removed:", before - len(df))
for col, n in {"state": 40, "district": 60, "market": 100, "commodity": 60, "variety": 60, "grade": 40}.items():
    assert int(df[col].str.len().max()) <= n, f"{col} too long"
df.to_sql("stg_price", get_engine(), if_exists="replace", index=False, chunksize=5000, method="multi",
          dtype={"date": Date(), "state": String(40), "district": String(60), "market": String(100),
                 "commodity": String(60), "variety": String(60), "grade": String(40),
                 "min_price": Float(), "max_price": Float(), "modal_price": Float()})
print("Loaded into stg_price:", len(df))