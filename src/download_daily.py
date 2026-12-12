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

if len(sys.argv) != 4:
    print("Usage: python src\\download_daily.py <State> <start YYYY-MM-DD> <end YYYY-MM-DD>")
    sys.exit(1)

STATE = sys.argv[1]
START = date.fromisoformat(sys.argv[2])
END = date.fromisoformat(sys.argv[3])
state_dir = STATE.replace(" ", "_")
LOG = os.path.join("data", "raw", "download_log.txt")
os.makedirs(os.path.dirname(LOG), exist_ok=True)


def log(msg):
    print(msg)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def request_day(day_str, limit):
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": limit,
        "filters[State]": STATE,
        "filters[Arrival_Date]": day_str,
    }
    for attempt in range(1, 6):
        try:
            r = requests.get(URL, params=params, headers=HEADERS, timeout=300)
            if r.status_code == 200:
                data = r.json()
                return int(data.get("total", 0)), data.get("records", [])
            print(f"  {day_str}: HTTP {r.status_code}, retry {attempt}")
        except (requests.RequestException, ValueError) as e:
            print(f"  {day_str}: {type(e).__name__}, retry {attempt}")
        time.sleep(5 * attempt)
    return None, None


start_time = time.time()
done = skipped = rows_total = 0
day = START
while day <= END:
    path = os.path.join("data", "raw", "daily", state_dir, str(day.year), f"{day.isoformat()}.csv")
    if os.path.exists(path):
        skipped += 1
        day += timedelta(days=1)
        continue

    day_str = day.strftime("%d/%m/%Y")
    total, records = request_day(day_str, 5000)
    if total is None:
        log(f"STOPPED at {day}: API kept failing. Run the same command again to resume.")
        sys.exit(1)
    if total > len(records):
        total, records = request_day(day_str, min(total + 500, 30000))
        if total is None:
            log(f"STOPPED at {day}: API kept failing. Run the same command again to resume.")
            sys.exit(1)
    if total != len(records):
        log(f"WARNING {STATE} {day}: api_total={total} but fetched={len(records)}")

    os.makedirs(os.path.dirname(path), exist_ok=True)
    df = pd.DataFrame(records, columns=COLUMNS) if records else pd.DataFrame(columns=COLUMNS)
    df.to_csv(path, index=False)

    done += 1
    rows_total += len(df)
    mins = (time.time() - start_time) / 60
    print(f"{day} | {len(df):5d} rows | api_total {total:5d} | {done} days | {rows_total} rows | {mins:.1f} min")
    time.sleep(0.3)
    day += timedelta(days=1)

log(f"\nFinished {STATE} {START} to {END}: {done} new days, {skipped} skipped, {rows_total} new rows")