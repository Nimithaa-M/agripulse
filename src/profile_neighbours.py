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

COMMODITIES = [
    "Banana", "Tomato", "Onion", "Potato", "Tapioca",
    "Ginger(Green)", "Brinjal", "Bhindi(Ladies Finger)",
]
STATES = ["Tamil Nadu", "Karnataka"]
DAYS = ["08/12/2025", "02/11/2026", "08/12/2026"]


def count(state, commodity, day):
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": 1,
        "filters[State]": state,
        "filters[Commodity]": commodity,
        "filters[Arrival_Date]": day,
    }
    try:
        r = requests.get(URL, params=params, headers=HEADERS, timeout=120)
        total = int(r.json().get("total", -1))
    except (requests.RequestException, ValueError, TypeError):
        total = -1
    time.sleep(0.2)
    return total


for state in STATES:
    print("\n" + state, "- rows on", ", ".join(DAYS), "(-1 = call failed)")
    for c in COMMODITIES:
        counts = [count(state, c, d) for d in DAYS]
        print("  ", c.ljust(24), " ".join(str(n).rjust(5) for n in counts))