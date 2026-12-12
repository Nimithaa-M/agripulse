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
    return r.status_code, data, r.text[:200]


def date_range(recs):
    ds = [datetime.strptime(x["Arrival_Date"], "%d/%m/%Y") for x in recs]
    return min(ds).date(), max(ds).date()


# A) Kerala + one commodity, large page
status, d, txt = fetch(limit=1000, **{"filters[State]": "Kerala", "filters[Commodity]": "Banana"})
print("A) status", status, "| total for Kerala Banana:", d.get("total"), "| rows returned:", len(d.get("records", [])))
if d.get("records"):
    print("   dates in this page:", date_range(d["records"]))

# B) A specific recent date
status, d, txt = fetch(limit=10, **{"filters[State]": "Kerala", "filters[Arrival_Date]": "09/12/2026"})
print("B) status", status, "| Kerala rows on 09/12/2026:", d.get("total"))
if not d.get("records"):
    print("   no records, response starts:", txt)

# C) How far does offset work?
for off in (10000, 100000, 1000000):
    status, d, txt = fetch(limit=3, offset=off, **{"filters[State]": "Kerala"})
    print("C) offset", off, "-> status", status, "| rows:", len(d.get("records", [])))
    if not d.get("records"):
        print("   response starts:", txt)