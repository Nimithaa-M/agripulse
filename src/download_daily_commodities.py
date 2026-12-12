import os
import sys
import time
from datetime import date, timedelta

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
COLUMNS = ["Arrival_Date", "Commodity", "Commodity_Code", "District", "Grade",
           "Market", "Max_Price", "Min_Price", "Modal_Price", "State", "Variety"]
DEFAULT_COMMODITIES = ["Banana", "Tomato", "Onion", "Potato", "Tapioca",
                       "Ginger(Green)", "Brinjal", "Bhindi(Ladies Finger)"]

if len(sys.argv) < 4:
    print("Usage: python src\\download_daily_commodities.py <State> <start YYYY-MM-DD> <end YYYY-MM-DD>")
    sys.exit(1)

STATE = sys.argv[1]
START = date.fromisoformat(sys.argv[2])
END = date.fromisoformat(sys.argv[3])
COMMODITIES = DEFAULT_COMMODITIES
state_dir = STATE.replace(" ", "_")
LOG = os.path.join("data", "raw", "download_log.txt")
os.makedirs(os.path.dirname(LOG), exist_ok=True)


def log(msg):
    print(msg)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def request_one(day_str, commodity, limit):
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": limit,
        "filters[State]": STATE,
        "filters[Commodity]": commodity,
        "filters[Arrival_Date]": day_str,
    }
    for attempt in range(1, 6):
        try:
            r = requests.get(URL, params=params, headers=HEADERS, timeout=300)
            if r.status_code == 200:
                data = r.json()
                return int(data.get("total", 0)), data.get("records", [])
            print(f"  {day_str} {commodity}: HTTP {r.status_code}, retry {attempt}")
        except (requests.RequestException, ValueError) as e:
            print(f"  {day_str} {commodity}: {type(e).__name__}, retry {attempt}")
        time.sleep(5 * attempt)
    return None, None


start_time = time.time()
done = skipped = rows_total = 0
day = START
while day <= END:
    path = os.path.join("data", "raw", "daily_commodity", state_dir,
                        str(day.year), f"{day.isoformat()}.csv")
    if os.path.exists(path):
        skipped += 1
        day += timedelta(days=1)
        continue

    day_str = day.strftime("%d/%m/%Y")
    rows = []
    for commodity in COMMODITIES:
        total, records = request_one(day_str, commodity, 2000)
        if total is not None and total > len(records):
            total, records = request_one(day_str, commodity, total + 200)
        if total is None:
            log(f"STOPPED at {day} ({commodity}): API kept failing. Run the same command again to resume.")
            sys.exit(1)
        if total != len(records):
            log(f"WARNING {STATE} {day} {commodity}: api_total={total} but fetched={len(records)}")
        rows.extend(records)
        time.sleep(0.3)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    pd.DataFrame(rows, columns=COLUMNS).to_csv(path, index=False)

    done += 1
    rows_total += len(rows)
    mins = (time.time() - start_time) / 60
    print(f"{day} | {len(rows):5d} rows | {done} days | {rows_total} rows | {mins:.1f} min")
    day += timedelta(days=1)

log(f"\nFinished {STATE} {START} to {END} (8 commodities): {done} new days, {skipped} skipped, {rows_total} new rows")