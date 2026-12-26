-- Profitability by order cohort. Each fact row represents one completed line.
-- Event timestamps are constrained when ingesting; returns are attributed to original purchase.
-- Fees and outbound fulfillment are modeled as non-refundable.
CREATE VIEW return_by_line AS 
SELECT line_id, SUM(quantity) AS returned_units,
    SUM(quantity * resalable) AS resalable_units,
    SUM(quantity * handling_unit_paise) AS return_handling_paise
FROM returns GROUP BY line_id;

CREATE VIEW sales_fact AS
WITH base AS (
SELECT l.line_id, o.order_id, o.order_date, substr(o.order_date,1,7) AS month,
  o.region, o.channel, p.category, p.sku, p.product_name,
  l.quantity AS units, COALESCE(r.returned_units,0) AS returned_units,
  l.quantity * l.unit_price_paise AS gross_sales_paise,
  l.quantity * l.unit_discount_paise AS discount_paise,
  COALESCE(r.returned_units,0) * (l.unit_price_paise-l.unit_discount_paise) AS refund_paise,
  (l.quantity - COALESCE(r.resalable_units,0)) * l.unit_cost_paise AS cogs_paise,
  l.quantity * l.fee_unit_paise AS fees_paise,
  l.quantity * l.fulfillment_unit_paise AS fulfillment_paise,
  COALESCE(r.return_handling_paise,0) AS return_handling_paise
FROM order_lines l
JOIN orders o ON o.order_id=l.order_id
JOIN products p ON p.sku=l.sku
LEFT JOIN return_by_line r ON r.line_id=l.line_id
WHERE o.status='Completed'
), net AS (
SELECT *, gross_sales_paise-discount_paise-refund_paise AS net_sales_paise
FROM base
)
SELECT *, net_sales_paise-cogs_paise AS gross_profit_paise,
   net_sales_paise-cogs_paise-fees_paise-fulfillment_paise-return_handling_paise
   AS contribution_paise
FROM net;

CREATE VIEW monthly_kpis AS
SELECT month, count(DISTINCT order_id) AS orders, sum(units) AS units,
       sum(returned_units) AS returned_units,
       sum(gross_sales_paise) AS gross_sales_paise,
       sum(discount_paise) AS discount_paise, sum(refund_paise) AS refund_paise,
       sum(net_sales_paise) AS net_sales_paise, sum(gross_profit_paise) AS gross_profit_paise,
       sum(contribution_paise) AS contribution_paise,
       100.0 * sum(contribution_paise)/NULLIF(sum(net_sales_paise),0) AS margin_pct
FROM sales_fact GROUP BY month ORDER BY month;

CREATE VIEW channel_kpis AS
SELECT channel,count(DISTINCT order_id) AS orders, sum(units) AS units,
       sum(returned_units) AS returned_units, sum(net_sales_paise) AS net_sales_paise,
       sum(contribution_paise) AS contribution_paise,
       100.0*sum(contribution_paise)/NULLIF(sum(net_sales_paise),0) AS margin_pct
FROM sales_fact GROUP BY channel;
