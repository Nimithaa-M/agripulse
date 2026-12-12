# AgriPulse, Crop Price Forecasting & Market Arbitrage System

Daily wholesale prices for 8 vegetables and fruits across Kerala and Tamil Nadu, cleaned in Python, stored in a MySQL star schema, and reported in Power BI. It compares prices between the two states and tests a 7-day-ahead forecast against a simple baseline.

Built by <Nimitha M>.

## What the data covers

- Source: Agmarknet daily mandi prices via the data.gov.in API.
- Commodities: Banana, Tomato, Onion, Potato, Tapioca, Ginger (Green), Brinjal, Bhindi.
- Kerala: 1,505,735 cleaned rows, 1 Jan 2016 to 22 May 2026 (303 markets). The API has no Kerala data after that date.
- Tamil Nadu: 774,669 cleaned rows, 1 Jan 2025 to 11 Dec 2026.
- Prices are modal prices in Rs per quintal at market level.

## Dashboard

![Price trends](reports/page1_prices.png)
![Kerala vs Tamil Nadu](reports/page2_state_gap.png)
![Forecast](reports/page3_forecast.png)

## Findings

Kerala premium over Tamil Nadu, average of daily state averages, Jan 2025 to May 2026:

| Commodity | Kerala premium |
|---|---|
| Tomato | +37.7% |
| Bhindi | +14.8% |
| Onion | +10.7% |
| Ginger | +2.4% |
| Tapioca | -2.0% |
| Brinjal | -7.5% |
| Potato | -10.5% |
| Banana | -21.4% (not like-for-like, see limits) |

Tamil Nadu Onion prices rose from about 2,500 Rs/quintal in April 2026 to about 6,000 in November 2026.

## Forecast result

Gradient boosting on lagged prices predicted the price 7 days ahead, tested on the last 90 days (about 22 Feb to 22 May 2026) against a "price stays the same" baseline.

| Commodity | Model MAE | Naive MAE | Model vs naive |
|---|---|---|---|
| Onion | 120.5 | 122.2 | +1.4% |
| Banana | 172.1 | 175.6 | +2.0% |
| Tomato | 313.8 | 288.3 | -8.8% |

The model did not meaningfully beat the baseline. I tested one 90-day window and tried the model once more after changing it to predict the price change, then stopped. I report it as found.

## How it works

1. `src/download_daily_commodities.py` downloads one CSV per day and resumes if it stops.
2. `src/clean_kerala.py` and `src/clean_state.py` clean the data (rules below).
3. `src/load_staging.py` and `src/load_state.py` load into MySQL; `sql/` builds a star schema (`fact_price`, `dim_market`, `dim_commodity`, `dim_date`) and the views `v_daily_state_price` and `v_state_gap`.
4. `src/forecast_kerala.py` trains and tests the forecast and saves it to `forecast_test`.
5. `src/update_tn.py` fetches new Tamil Nadu days and appends them.
6. Power BI reads the views over MySQL.

## Cleaning rules

- Exact duplicates and rows sharing date, market, variety and grade removed.
- Rows with zero prices, or min/modal/max out of order, removed.
- Prices over 10x or under 0.1x the commodity median removed.
- Prices over 3x the same market's rolling median for the same variety removed.
- Prices over 4x the state-wide median for that commodity and month removed.
- Unusually low prices are not removed, because many were real cheap varieties.
- Kerala renamed all its markets on 1 Nov 2025 (an " APMC" suffix was added). I normalised the names, which cut 595 apparent markets to 303.

## Limits

- Kerala data ends in May 2026, so the state comparison covers Jan 2025 to May 2026 only.
- Tamil Nadu reports all Banana as one variety ("Besrai"), while Kerala reports 16 varieties at very different prices. The Banana gap is not like-for-like.
- Kerala added many small VFPCK collection centres from 2024, so market counts and averages shift for that reason, not only because of price moves.
- Some Ginger prices in a few Kerala markets (for example Pothencode, 2023) look high. Most match a genuine statewide Ginger spike, so I kept them.
- Prices are market quotes, not profit. They ignore transport, fees and quality.
- The outlier thresholds are judgement calls, not a tested standard.
- The daily update covers Tamil Nadu only and is run by hand.

## Run it

Needs Python 3.11, MySQL 8, and a data.gov.in API key in `.env` (not included). Install packages with `pip install -r requirements.txt`.