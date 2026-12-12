SELECT 'stg_price' AS tbl, COUNT(*) AS n FROM stg_price
UNION ALL SELECT 'fact_price', COUNT(*) FROM fact_price
UNION ALL SELECT 'dim_market', COUNT(*) FROM dim_market
UNION ALL SELECT 'dim_commodity', COUNT(*) FROM dim_commodity
UNION ALL SELECT 'dim_date', COUNT(*) FROM dim_date;

SELECT MIN(date_key) AS first_day, MAX(date_key) AS last_day FROM fact_price;

SELECT c.commodity, COUNT(*) AS rows_n, ROUND(AVG(f.modal_price)) AS avg_modal
FROM fact_price f
JOIN dim_commodity c ON c.commodity_id = f.commodity_id
GROUP BY c.commodity
ORDER BY rows_n DESC;