SELECT district, COUNT(*) AS markets FROM dim_market GROUP BY district ORDER BY markets DESC;

SELECT YEAR(date_key) AS yr, COUNT(DISTINCT market_id) AS active_markets FROM fact_price GROUP BY YEAR(date_key) ORDER BY yr;

SELECT COUNT(*) AS markets_under_100_rows FROM (SELECT market_id, COUNT(*) AS n FROM fact_price GROUP BY market_id HAVING n < 100) t;

SELECT market, COUNT(DISTINCT district) AS districts FROM dim_market GROUP BY market HAVING COUNT(DISTINCT district) > 1;

SELECT m.market, COUNT(*) AS rows_n, MIN(f.date_key) AS first_day, MAX(f.date_key) AS last_day
FROM fact_price f JOIN dim_market m ON m.market_id = f.market_id
WHERE m.district = 'Ernakulam'
GROUP BY m.market ORDER BY m.market;