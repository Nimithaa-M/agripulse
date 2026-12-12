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
    t0 = time.time()
    r = requests.get(URL, params=params, headers=HEADERS, timeout=300)
    secs = time.time() - t0
    if r.status_code != 200:
        return r.status_code, {}, secs
    return 200, r.json(), secs


for day in ["19/05/2026", "08/12/2025"]:
    print("\nKerala, all commodities, day", day)
    print("limit   status  fetched  unique  api_total  seconds")
    for limit in (1000, 2000, 5000, 10000):
        status, d, secs = get(limit=limit, **{"filters[State]": "Kerala",
                                              "filters[Arrival_Date]": day})
        df = pd.DataFrame(d.get("records", []))
        uniq = len(df.drop_duplicates()) if len(df) else 0
        print(str(limit).rjust(5), str(status).rjust(8), str(len(df)).rjust(8),
              str(uniq).rjust(7), str(d.get("total")).rjust(10), f"{secs:8.1f}")
        time.sleep(0.5)