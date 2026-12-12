import datetime as dt
import os
import subprocess
import sys

from sqlalchemy import text

from db import get_engine

STATE = "Tamil Nadu"
PY = sys.executable
FOLDER = "daily_commodity"


def run(*args):
    print(">", " ".join(args))
    subprocess.run([PY, *args], check=True)


with get_engine().connect() as c:
    last = c.execute(text(
        "SELECT MAX(f.date_key) FROM fact_price f "
        "JOIN dim_market m USING (market_id) WHERE m.state = :s"), {"s": STATE}).scalar()

start = last + dt.timedelta(days=1)
end = dt.date.today() - dt.timedelta(days=1)
print(f"{STATE}: database has data to {last}; latest possible day is {end}")
if start > end:
    print("Already up to date. Nothing to do.")
    sys.exit(0)

run(os.path.join("src", "download_daily_commodities.py"), STATE, str(start), str(end))
run(os.path.join("src", "clean_state.py"), STATE, FOLDER, str(start.year), str(end.year))
csv = os.path.join("data", "processed",
                   f"{STATE.replace(' ', '_').lower()}_{start.year}_{end.year}_clean.csv")
run(os.path.join("src", "load_state.py"), csv)
run(os.path.join("src", "run_sql.py"), os.path.join("sql", "06_append_from_staging.sql"))
print("Update finished.")