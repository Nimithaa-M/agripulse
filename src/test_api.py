import os
import requests
from dotenv import load_dotenv

load_dotenv()

RESOURCE_ID = "35985678-0d79-46b4-9ed6-6f13308a1d24"
url = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
params = {
    "api-key": os.getenv("DATA_GOV_API_KEY"),
    "format": "json",
    "limit": 5,
}
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json",
}

try:
    r = requests.get(url, params=params, headers=headers, timeout=120)
except requests.RequestException as e:
    print("Request failed:", type(e).__name__)
    raise SystemExit(1)

print("HTTP status:", r.status_code)
if r.status_code != 200:
    print("Response text:", r.text[:300])
    raise SystemExit(1)

data = r.json()
print("Total records available:", data.get("total"))
print("Last updated:", data.get("updated_date"))
print("Fields:", [f["id"] for f in data.get("field", [])])
for rec in data.get("records", []):
    print(rec)