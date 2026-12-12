SELECT m.state, f.variety, COUNT(*) AS n, ROUND(AVG(f.modal_price)) AS avg_modal
FROM fact_price f
JOIN dim_market m USING (market_id)
JOIN dim_commodity c USING (commodity_id)
WHERE c.commodity = 'Banana' AND f.date_key BETWEEN '2025-01-01' AND '2025-12-31'
GROUP BY m.state, f.variety
ORDER BY m.state, n DESC;