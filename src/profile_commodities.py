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

CANDIDATES = [
    "Banana", "Tomato", "Onion", "Potato", "Tapioca",
    "Ginger(Green)", "Brinjal", "Bhindi(Ladies Finger)",
    "Coconut", "Black pepper",
]
YEARS = list(range(2016, 2026))


def count(commodity, day=None):
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": 1,
        "filters[State]": "Kerala",
        "filters[Commodity]": commodity,
    }
    if day:
        params["filters[Arrival_Date]"] = day
    try:
        r = requests.get(URL, params=params, headers=HEADERS, timeout=120)
        total = int(r.json().get("total", -1))
    except (requests.RequestException, ValueError, TypeError):
        total = -1
    time.sleep(0.2)
    return total


print("Rows on 08 Dec of each year (2016 to 2025). -1 means the call failed.")
print("Commodity".ljust(24), "Total".rjust(8), " ", " ".join(str(y)[2:].rjust(4) for y in YEARS))
for c in CANDIDATES:
    total = count(c)
    per_year = [count(c, f"08/12/{y}") for y in YEARS]
    print(c.ljust(24), str(total).rjust(8), " ", " ".join(str(n).rjust(4) for n in per_year))