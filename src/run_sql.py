import sys

import pandas as pd
from sqlalchemy import text

from db import get_engine

path = sys.argv[1]
with open(path, encoding="utf-8") as f:
    lines = [ln for ln in f.read().splitlines() if not ln.strip().startswith("--")]
statements = [s.strip() for s in "\n".join(lines).split(";") if s.strip()]

engine = get_engine()
with engine.begin() as conn:
    for s in statements:
        res = conn.execute(text(s))
        if res.returns_rows:
            print(pd.DataFrame(res.fetchall(), columns=list(res.keys())).to_string(index=False))
            print()
        else:
            print(f"OK ({res.rowcount} rows): {' '.join(s.split())[:70]}")