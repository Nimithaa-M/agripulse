import os
from datetime import date, timedelta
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


def count(day, state=None):
    params = {
        "api-key": os.getenv("DATA_GOV_API_KEY"),
        "format": "json",
        "limit": 1,
        "filters[Arrival_Date]": day.strftime("%d/%m/%Y"),
    }
    if state:
        params["filters[State]"] = state
    r = requests.get(URL, params=params, headers=HEADERS, timeout=120)
    try:
        return int(r.json().get("total", -1))
    except (ValueError, TypeError):
        return -1


print("--- Kerala, daily, 16 to 31 May 2026 ---")
d = date(2026, 5, 16)
while d <= date(2026, 5, 31):
    print(d, count(d, "Kerala"))
    d += timedelta(days=1)

print("--- Other spellings of Kerala on 8 Dec 2025 and 8 Dec 2026 ---")
for name in ["Kerala", "kerala", "KERALA", "Kerala "]:
    print(repr(name), count(date(2025, 12, 8), name), count(date(2026, 12, 8), name))

print("--- States on 8 Dec 2026 and 1 Nov 2026 ---")
states = ["Kerala", "Tamil Nadu", "Karnataka", "Andhra Pradesh", "Telangana",
          "Maharashtra", "Punjab", "Uttar Pradesh", "Gujarat", "West Bengal"]
for s in states:
    print(s, "| 08 Dec 2026:", count(date(2026, 12, 8), s), "| 01 Nov 2026:", count(date(2026, 11, 1), s))

print("--- Tamil Nadu and Karnataka on the 1st of each month in 2026 ---")
for month in range(1, 13):
    day = date(2026, month, 1)
    print(day, "TN:", count(day, "Tamil Nadu"), "| KA:", count(day, "Karnataka"))