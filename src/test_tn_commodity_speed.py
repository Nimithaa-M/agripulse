import os
import time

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
COMMODITIES = ["Banana", "Tomato", "Onion", "Potato", "Tapioca",
               "Ginger(Green)", "Brinjal", "Bhindi(Ladies Finger)"]


def fetch(day, commodity):
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": 2000,
        "filters[State]": "Tamil Nadu",
        "filters[Commodity]": commodity,
        "filters[Arrival_Date]": day,
    }
    t0 = time.time()
    try:
        r = requests.get(URL, params=params, headers=HEADERS, timeout=180)
        if r.status_code != 200:
            return f"HTTP {r.status_code}", None, time.time() - t0
        d = r.json()
        return len(d.get("records", [])), d.get("total"), time.time() - t0
    except (requests.RequestException, ValueError) as e:
        return type(e).__name__, None, time.time() - t0


for day in ["01/12/2026", "02/12/2026"]:
    print("\nTamil Nadu", day)
    print("Commodity                fetched  api_total  seconds")
    t_all = time.time()
    for c in COMMODITIES:
        n, total, secs = fetch(day, c)
        print(c.ljust(24), str(n).rjust(7), str(total).rjust(10), f"{secs:8.1f}")
        time.sleep(0.3)
    print(f"All 8 commodities for the day: {time.time() - t_all:.1f} seconds")