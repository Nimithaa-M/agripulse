SELECT m.market, YEAR(f.date_key) AS yr, MONTH(f.date_key) AS mon, COUNT(*) AS n, ROUND(AVG(f.modal_price)) AS avg_modal, MAX(f.modal_price) AS max_modal
FROM fact_price f JOIN dim_market m USING (market_id) JOIN dim_commodity c USING (commodity_id)
WHERE c.commodity = 'Ginger(Green)' AND m.market IN ('Pothencode', 'Kottarakkara')
AND f.date_key BETWEEN '2023-04-01' AND '2024-09-30'
GROUP BY m.market, YEAR(f.date_key), MONTH(f.date_key)
ORDER BY m.market, yr, mon;

SELECT YEAR(f.date_key) AS yr, MONTH(f.date_key) AS mon, ROUND(AVG(f.modal_price)) AS kerala_avg, COUNT(*) AS n
FROM fact_price f JOIN dim_commodity c USING (commodity_id)
WHERE c.commodity = 'Ginger(Green)' AND f.date_key BETWEEN '2023-04-01' AND '2024-09-30'
GROUP BY YEAR(f.date_key), MONTH(f.date_key) ORDER BY yr, mon;