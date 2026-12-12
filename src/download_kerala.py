import os
import sys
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

STATE = "Kerala"
COMMODITY = sys.argv[1] if len(sys.argv) > 1 else "Tomato"
PAGE = 1000

safe_name = COMMODITY.replace("(", "").replace(")", "").replace(" ", "_")
folder = os.path.join("data", "raw", "kerala", safe_name)
os.makedirs(folder, exist_ok=True)


def fetch_page(offset):
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": PAGE,
        "offset": offset,
        "filters[State]": STATE,
        "filters[Commodity]": COMMODITY,
    }
    for attempt in range(1, 6):
        try:
            r = requests.get(URL, params=params, headers=HEADERS, timeout=180)
            if r.status_code == 200:
                return r.json().get("records", [])
            print(f"  offset {offset}: HTTP {r.status_code}, retry {attempt}")
        except (requests.RequestException, ValueError) as e:
            print(f"  offset {offset}: {type(e).__name__}, retry {attempt}")
        time.sleep(5 * attempt)
    return None


start = time.time()
offset = 0
total = 0
print(f"Downloading {STATE} / {COMMODITY} into {folder}")

while True:
    path = os.path.join(folder, f"{offset:08d}.csv")
    if os.path.exists(path):
        n = len(pd.read_csv(path))
    else:
        records = fetch_page(offset)
        if records is None:
            print(f"Giving up at offset {offset}. Run the same command again to resume.")
            sys.exit(1)
        if len(records) == 0:
            break
        pd.DataFrame(records).to_csv(path, index=False)
        n = len(records)
        time.sleep(0.3)
    total += n
    mins = (time.time() - start) / 60
    print(f"offset {offset}: {n} rows | total {total} | {mins:.1f} min")
    if n < PAGE:
        break
    offset += PAGE

print(f"\nDone. {total} rows saved in {folder}")