SELECT YEAR(f.date_key) AS yr, MONTH(f.date_key) AS mon, COUNT(*) AS n, COUNT(DISTINCT f.market_id) AS markets
FROM fact_price f JOIN dim_market m USING (market_id)
WHERE m.state = 'Tamil Nadu' AND f.date_key >= '2025-10-01'
GROUP BY YEAR(f.date_key), MONTH(f.date_key) ORDER BY yr, mon;

SELECT YEAR(f.date_key) AS yr, MONTH(f.date_key) AS mon, ROUND(AVG(f.modal_price)) AS avg_modal, MAX(f.modal_price) AS max_modal, COUNT(*) AS n
FROM fact_price f JOIN dim_market m USING (market_id) JOIN dim_commodity c USING (commodity_id)
WHERE m.state = 'Tamil Nadu' AND c.commodity = 'Onion' AND f.date_key >= '2025-09-01'
GROUP BY YEAR(f.date_key), MONTH(f.date_key) ORDER BY yr, mon;