INSERT IGNORE INTO dim_market (state, district, market)
SELECT DISTINCT state, district, market FROM stg_price;

INSERT IGNORE INTO dim_commodity (commodity)
SELECT DISTINCT commodity FROM stg_price;

INSERT IGNORE INTO fact_price (date_key, market_id, commodity_id, variety, grade, min_price, max_price, modal_price)
SELECT s.date, m.market_id, c.commodity_id, s.variety, s.grade, s.min_price, s.max_price, s.modal_price
FROM stg_price s
JOIN dim_market m ON m.state = s.state AND m.district = s.district AND m.market = s.market
JOIN dim_commodity c ON c.commodity = s.commodity;

SELECT m.state, COUNT(*) AS rows_n, MIN(f.date_key) AS first_day, MAX(f.date_key) AS last_day
FROM fact_price f JOIN dim_market m USING (market_id)
GROUP BY m.state;