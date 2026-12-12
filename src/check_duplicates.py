import glob
import os
import time

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

RESOURCE_ID = "35985678-0d79-46b4-9ed6-6f13308a1d24"
URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json",
}

folder = os.path.join("data", "raw", "kerala", "Tomato")
files = sorted(glob.glob(os.path.join(folder, "*.csv")))
df = pd.concat((pd.read_csv(f) for f in files), ignore_index=True)

print("Districts:")
print(df["District"].value_counts().to_string())

df["is_dup"] = df.duplicated(keep="first")
by_date = df.groupby("Arrival_Date").agg(
    ours_total=("Commodity", "size"),
    ours_unique=("is_dup", lambda s: int((~s).sum())),
)

dups = by_date[by_date["ours_total"] > by_date["ours_unique"]]
sample = list(dups.sort_values("ours_total", ascending=False).head(4).index)
recent = by_date[by_date.index.str[-4:].isin(["2022", "2023", "2024", "2025"])]
sample += list(recent.sample(4, random_state=1).index)


def api_total(day):
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": 1,
        "filters[State]": "Kerala",
        "filters[Commodity]": "Tomato",
        "filters[Arrival_Date]": day,
    }
    try:
        r = requests.get(URL, params=params, headers=HEADERS, timeout=120)
        return int(r.json().get("total", -1))
    except (requests.RequestException, ValueError, TypeError):
        return -1


print("\nDate         ours_total  ours_unique  api_total")
for day in sample:
    row = by_date.loc[day]
    print(day.ljust(12), str(row["ours_total"]).rjust(10), str(row["ours_unique"]).rjust(12),
          str(api_total(day)).rjust(10))
    time.sleep(0.3)