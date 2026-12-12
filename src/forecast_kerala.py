import pandas as pd
import numpy as np
from sqlalchemy import text
from sklearn.ensemble import GradientBoostingRegressor
from db import get_engine

TARGETS = ["Onion", "Tomato", "Banana"]
HORIZON = 7
TEST_DAYS = 90

engine = get_engine()
q = """SELECT f.date_key AS date, c.commodity, f.modal_price
       FROM fact_price f JOIN dim_commodity c USING (commodity_id)
       WHERE c.commodity IN ('Onion','Tomato','Banana')"""
raw = pd.read_sql(text(q), engine, parse_dates=["date"])
daily = raw.groupby(["date", "commodity"])["modal_price"].median().unstack()

results, preds = [], []
for c in TARGETS:
    s = daily[c].asfreq("D").interpolate(limit=3).dropna()
    d = pd.DataFrame({"y": s})
    for lag in [1, 2, 3, 7, 14, 28]:
        d[f"lag{lag}"] = s.shift(lag)
    d["roll7"] = s.shift(1).rolling(7).mean()
    d["roll28"] = s.shift(1).rolling(28).mean()
    d["month"] = d.index.month
    d["dow"] = d.index.day_of_week
    # target: price HORIZON days ahead of the last known day
    d["target"] = s.shift(-HORIZON)
    d = d.dropna()
    X = d.drop(columns=["target"])
    X = X.rename(columns={"y": "price_today"})
    y = d["target"] - d["y"]                      # the model learns the 7-day change
    split = len(d) - TEST_DAYS
    model = GradientBoostingRegressor(n_estimators=300, max_depth=3, learning_rate=0.05, random_state=1)
    model.fit(X.iloc[:split], y.iloc[:split])
    # add the predicted change back to today's price
    p = model.predict(X.iloc[split:]) + X["price_today"].iloc[split:].values
    actual = d["target"].iloc[split:].values      # real price 7 days later
    naive = X["price_today"].iloc[split:].values  # "no change" baseline
    mae_m = np.mean(np.abs(actual - p))
    mae_n = np.mean(np.abs(actual - naive))
    results.append({"commodity": c, "model_mae": round(mae_m, 1), "naive_mae": round(mae_n, 1),
                    "improvement_pct": round(100 * (1 - mae_m / mae_n), 1)})
    out = pd.DataFrame({"forecast_for": X.index[split:] + pd.Timedelta(days=HORIZON),
                        "made_on": X.index[split:], "commodity": c,
                        "predicted": p.round(0), "actual": actual, "naive": naive})
    preds.append(out)

print(pd.DataFrame(results).to_string(index=False))
allp = pd.concat(preds)
allp.to_sql("forecast_test", engine, if_exists="replace", index=False)
print("Saved", len(allp), "rows to forecast_test")