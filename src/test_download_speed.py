import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

RESOURCE_ID = "35985678-0d79-46b4-9ed6-6f13308a1d24"
URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json",
}


def page(offset):
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": 1000,
        "offset": offset,
        "filters[State]": "Kerala",
        "filters[Commodity]": "Tomato",
    }
    t0 = time.time()
    r = requests.get(URL, params=params, headers=HEADERS, timeout=180)
    r.raise_for_status()
    secs = time.time() - t0
    recs = r.json().get("records", [])
    return pd.DataFrame(recs), secs


for off in (0, 1000, 100000):
    df, secs = page(off)
    df["d"] = pd.to_datetime(df["Arrival_Date"], format="%d/%m/%Y")
    print(f"offset {off}: {len(df)} rows in {secs:.1f}s | dates {df['d'].min().date()} to {df['d'].max().date()}")
    print("   sorted by date within page?", df["d"].is_monotonic_increasing)

key = ["Arrival_Date", "Market", "Variety", "Grade"]
df0, _ = page(0)
print("\nDuplicate rows in first page (same date, market, variety, grade):", df0.duplicated(subset=key).sum())