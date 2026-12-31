-- Business questions answered with SQL.
-- Run against the "sales" table that src/analyze.py loads into SQLite.

-- name: kpis
-- Headline numbers for the year.
SELECT
    ROUND(SUM(revenue), 2)                         AS total_revenue,
    COUNT(*)                                       AS total_orders,
    COUNT(DISTINCT customer_id)                    AS unique_customers,
    ROUND(SUM(revenue) * 1.0 / COUNT(*), 2)        AS avg_order_value
FROM sales;

-- name: revenue_by_month
SELECT month, ROUND(SUM(revenue), 2) AS revenue, COUNT(*) AS orders
FROM sales
GROUP BY month
ORDER BY month;

-- name: revenue_by_category
SELECT category,
       ROUND(SUM(revenue), 2) AS revenue,
       ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM sales), 1) AS pct_of_total
FROM sales
GROUP BY category
ORDER BY revenue DESC;

-- name: top_products
SELECT product, category, SUM(quantity) AS units_sold, ROUND(SUM(revenue), 2) AS revenue
FROM sales
GROUP BY product, category
ORDER BY revenue DESC
LIMIT 5;

-- name: revenue_by_region_channel
SELECT region,
       ROUND(SUM(CASE WHEN channel = 'Online'   THEN revenue ELSE 0 END), 2) AS online,
       ROUND(SUM(CASE WHEN channel = 'In-Store' THEN revenue ELSE 0 END), 2) AS in_store,
       ROUND(SUM(revenue), 2) AS total
FROM sales
GROUP BY region
ORDER BY total DESC;

-- name: discount_impact
-- Do discounted orders sell more units?
SELECT CAST(discount * 100 AS INTEGER) || '%' AS discount,
       COUNT(*)                         AS orders,
       ROUND(AVG(quantity), 2)          AS avg_units,
       ROUND(AVG(revenue), 2)           AS avg_order_value
FROM sales
GROUP BY discount
ORDER BY discount;
