-- One row per supplier. OTIF = delivered on time and in full.
SELECT s.supplier_id, s.category, s.audit_status,
       SUM(p.qty * p.unit_price)                                      AS spend,
       AVG(p.otif)                                                    AS otif,
       1.0 * SUM(p.defect_qty) / SUM(p.qty)                           AS defect_rate,
       SUM(p.on_contract * p.qty * p.unit_price) / SUM(p.qty * p.unit_price) AS contract_share,
       SUM(p.qty * p.unit_price) / SUM(SUM(p.qty * p.unit_price)) OVER (PARTITION BY s.category) AS category_share
FROM purchase_orders p
JOIN suppliers s ON s.supplier_id = p.supplier_id
GROUP BY s.supplier_id, s.category, s.audit_status;
