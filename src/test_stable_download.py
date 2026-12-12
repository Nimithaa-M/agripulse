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


def get(**extra):
    params = {"api-key": os.getenv("DATA_GOV_API_KEY"), "format": "json"}
    params.update(extra)
    r = requests.get(URL, params=params, headers=HEADERS, timeout=180)
    r.raise_for_status()
    return r.json()


base = {"filters[State]": "Kerala", "filters[Commodity]": "Tomato"}

print("A) One request per day (limit 1000)")
print("Date         fetched  unique  api_total")
for day in ["04/11/2025", "03/11/2025", "12/08/2024", "21/10/2024",
            "29/09/2023", "19/06/2023", "09/08/2024", "21/11/2025"]:
    d = get(limit=1000, **base, **{"filters[Arrival_Date]": day})
    df = pd.DataFrame(d.get("records", []))
    uniq = len(df.drop_duplicates()) if len(df) else 0
    print(day.ljust(12), str(len(df)).rjust(7), str(uniq).rjust(7), str(d.get("total")).rjust(10))
    time.sleep(0.3)

print("\nB) Same page requested twice (offset 56000, limit 1000)")
first = get(limit=1000, offset=56000, **base).get("records", [])
time.sleep(1)
second = get(limit=1000, offset=56000, **base).get("records", [])
a = [tuple(sorted(r.items())) for r in first]
b = [tuple(sorted(r.items())) for r in second]
print("Same rows in same order:", a == b)
print("Same rows in any order: ", sorted(a) == sorted(b))
print("Rows in common:", len(set(a) & set(b)), "of", len(set(a)))