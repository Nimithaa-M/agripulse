import os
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

DAY = "08/12/2025"
rows = []
offset = 0
while True:
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": 1000,
        "offset": offset,
        "filters[State]": "Kerala",
        "filters[Arrival_Date]": DAY,
    }
    r = requests.get(URL, params=params, headers=HEADERS, timeout=120)
    r.raise_for_status()
    batch = r.json().get("records", [])
    rows.extend(batch)
    print("fetched", len(rows))
    if len(batch) < 1000:
        break
    offset += 1000

df = pd.DataFrame(rows)
os.makedirs("data/raw", exist_ok=True)
df.to_csv("data/raw/kerala_2025-12-08.csv", index=False)

print("\nRows:", len(df))
print("Columns:", list(df.columns))
print("\nMarkets:", df["Market"].nunique())
print(df["Market"].value_counts().head(15))
print("\nCommodities:", df["Commodity"].nunique())
print(df["Commodity"].value_counts().head(25))
print("\nSample rows:")
print(df.head(5).to_string())