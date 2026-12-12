import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sqlalchemy import text
from db import get_engine

os.makedirs("reports", exist_ok=True)
q = """SELECT f.date_key AS date, m.market, c.commodity, f.modal_price
       FROM fact_price f JOIN dim_market m USING (market_id)
       JOIN dim_commodity c USING (commodity_id)"""
df = pd.read_sql(text(q), get_engine(), parse_dates=["date"])
print("Rows:", len(df))

# outliers: compare each price with its own market+commodity rolling median
df = df.sort_values(["market", "commodity", "date"])
med = df.groupby(["market", "commodity"])["modal_price"].transform(
    lambda s: s.rolling(15, center=True, min_periods=5).median())
ratio = df["modal_price"] / med
bad = (ratio > 3) | (ratio < 0.33)
print("Prices more than 3x or under 1/3 of local median:", int(bad.sum()))
print(df[bad].sort_values("modal_price", ascending=False).head(10).to_string())
df = df[~bad]

# state-wide daily median per commodity
daily = df.groupby(["date", "commodity"])["modal_price"].median().reset_index()
fig, axes = plt.subplots(4, 2, figsize=(14, 12), sharex=True)
for ax, (c, g) in zip(axes.flat, daily.groupby("commodity")):
    g = g.set_index("date")["modal_price"]
    ax.plot(g.rolling(7, min_periods=1).mean(), lw=0.8)
    ax.set_title(c)
plt.tight_layout()
plt.savefig("reports/price_trends.png", dpi=110)

# seasonality: average monthly price relative to yearly average
daily["year"] = daily["date"].dt.year
daily["month"] = daily["date"].dt.month
daily["rel"] = daily["modal_price"] / daily.groupby(["commodity", "year"])["modal_price"].transform("mean")
season = daily[daily["year"] < 2026].pivot_table(index="month", columns="commodity", values="rel").round(2)
print("\nSeasonality (1.00 = yearly average):")
print(season.to_string())

# coverage: how many days each commodity is reported per year
cov = daily[daily["year"] < 2026].groupby(["year", "commodity"]).size().unstack()
print("\nDays with a price per year:")
print(cov.to_string())