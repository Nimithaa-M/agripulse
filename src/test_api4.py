import os
from datetime import datetime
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


def fetch(**extra):
    params = {"api-key": os.getenv("DATA_GOV_API_KEY"), "format": "json"}
    params.update(extra)
    r = requests.get(URL, params=params, headers=HEADERS, timeout=120)
    try:
        data = r.json()
    except ValueError:
        data = {}
    return r.status_code, data


# 1) The last rows of Kerala Banana (rows come back oldest-first)
f = {"filters[State]": "Kerala", "filters[Commodity]": "Banana"}
status, d = fetch(limit=1, **f)
total = int(d.get("total", 0))
print("Kerala Banana total:", total)

status, d = fetch(limit=5, offset=max(total - 5, 0), **f)
print("Last Kerala Banana rows (status", status, "):")
for x in d.get("records", []):
    print("  ", x["Arrival_Date"], x["Market"], x["Variety"], x["Modal_Price"])

# 2) Row counts for recent single days across Kerala
for day in ["08/12/2026", "05/12/2026", "01/12/2026", "25/11/2026", "01/11/2026", "01/12/2025"]:
    status, d = fetch(limit=1, **{"filters[State]": "Kerala", "filters[Arrival_Date]": day})
    print(day, "-> status", status, "| Kerala rows:", d.get("total"))