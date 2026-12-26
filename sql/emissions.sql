-- Spend-based emissions estimate. Factors are illustrative placeholders.
SELECT i.category, SUM(p.qty * p.unit_price) AS spend,
       SUM(p.qty * p.unit_price * f.kgco2e_per_usd) / 1000.0 AS tonnes_co2e
FROM purchase_orders p
JOIN items i ON i.item_id = p.item_id
JOIN emission_factors f ON f.category = i.category
GROUP BY i.category ORDER BY tonnes_co2e DESC;
