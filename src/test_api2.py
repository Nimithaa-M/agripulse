import os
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
    print("HTTP status:", r.status_code)
    r.raise_for_status()
    return r.json()


def show(label, recs):
    print(label)
    for x in recs:
        print("  ", x["Arrival_Date"], x["State"], x["Market"], x["Commodity"], x["Modal_Price"])


# 1) Overall size and last update
d = fetch(limit=1)
print("Total records:", d.get("total"), "| Last updated:", d.get("updated_date"))
total = int(d["total"])

# 2) Kerala records only
k = fetch(limit=5, **{"filters[State]": "Kerala"})
print("Kerala records:", k.get("total"))
show("First Kerala records:", k["records"])

# 3) Newest records (the end of the dataset)
last = fetch(limit=3, offset=max(total - 3, 0))
show("Last records in dataset:", last["records"])