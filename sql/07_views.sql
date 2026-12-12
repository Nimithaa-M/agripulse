CREATE OR REPLACE VIEW v_daily_state_price AS
SELECT f.date_key AS date, m.state, c.commodity,
       ROUND(AVG(f.modal_price), 0) AS avg_modal,
       MIN(f.modal_price) AS min_modal,
       MAX(f.modal_price) AS max_modal,
       COUNT(*) AS n_quotes,
       COUNT(DISTINCT f.market_id) AS n_markets
FROM fact_price f
JOIN dim_market m ON m.market_id = f.market_id
JOIN dim_commodity c ON c.commodity_id = f.commodity_id
GROUP BY f.date_key, m.state, c.commodity;

CREATE OR REPLACE VIEW v_state_gap AS
SELECT k.date, k.commodity,
       k.avg_modal AS kerala_avg,
       t.avg_modal AS tn_avg,
       t.avg_modal - k.avg_modal AS gap,
       ROUND(100 * (k.avg_modal - t.avg_modal) / t.avg_modal, 1) AS kerala_premium_pct
FROM v_daily_state_price k
JOIN v_daily_state_price t ON t.date = k.date AND t.commodity = k.commodity
WHERE k.state = 'Kerala' AND t.state = 'Tamil Nadu';

SELECT commodity, COUNT(*) AS days, ROUND(AVG(kerala_premium_pct), 1) AS avg_kerala_premium_pct
FROM v_state_gap
WHERE date BETWEEN '2025-01-01' AND '2025-12-31'
GROUP BY commodity ORDER BY avg_kerala_premium_pct DESC;