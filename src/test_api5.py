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


print("--- Kerala, every 3 days from 05 Dec 2025 to 31 Jan 2026 ---")
d = date(2025, 12, 5)
while d <= date(2026, 1, 31):
    print(d, count(d, "Kerala"))
    d += timedelta(days=3)

print("--- Kerala, 1st and 15th of each month, Feb to Nov 2026 ---")
for month in range(2, 12):
    for dd in (1, 15):
        day = date(2026, month, dd)
        print(day, count(day, "Kerala"))

print("--- All of India, a few recent days (no state filter) ---")
for day in [date(2026, 6, 1), date(2026, 11, 1), date(2026, 12, 1), date(2026, 12, 8)]:
    print(day, count(day))