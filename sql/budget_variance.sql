-- Spend against budget, split into a price effect and a volume effect.
-- price effect  = (actual price - budget price) * actual quantity
-- volume effect = (actual quantity - budget quantity) * budget price
WITH actual AS (
    SELECT site, item_id, SUM(qty) AS qty, SUM(qty * unit_price) AS spend
    FROM purchase_orders GROUP BY site, item_id
)
SELECT i.category,
       SUM(b.budget_qty * b.budget_price)                               AS budget,
       SUM(COALESCE(a.spend, 0))                                        AS actual,
       SUM(COALESCE(a.spend, 0) - COALESCE(a.qty, 0) * b.budget_price)  AS price_effect,
       SUM((COALESCE(a.qty, 0) - b.budget_qty) * b.budget_price)        AS volume_effect
FROM budget b
JOIN items i ON i.item_id = b.item_id
LEFT JOIN actual a ON a.site = b.site AND a.item_id = b.item_id
GROUP BY i.category
ORDER BY price_effect DESC;
