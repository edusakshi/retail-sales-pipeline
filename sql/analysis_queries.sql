-- 1. Total orders, units and revenue
SELECT COUNT(*) AS orders, SUM(quantity) AS units, SUM(sales_amount) AS revenue FROM fact_sales;

-- 2. Revenue by month
SELECT d.year, d.month, SUM(f.sales_amount) AS revenue
FROM fact_sales f JOIN dim_date d ON f.date_key = d.date_key
GROUP BY d.year, d.month ORDER BY d.year, d.month;

-- 3. Revenue by city
SELECT c.city, SUM(f.sales_amount) AS revenue
FROM fact_sales f JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.city ORDER BY revenue DESC;

-- 4. Top 3 products in each category (CTE + window function)
WITH product_sales AS (
  SELECT p.category, p.product_name, SUM(f.sales_amount) AS revenue
  FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
  GROUP BY p.category, p.product_name
), ranked AS (
  SELECT *, DENSE_RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rnk FROM product_sales
)
SELECT category, product_name, revenue, rnk FROM ranked WHERE rnk <= 3 ORDER BY category, rnk;

-- 5. Month-on-month revenue growth (LAG)
WITH monthly AS (
  SELECT d.year, d.month, SUM(f.sales_amount) AS revenue
  FROM fact_sales f JOIN dim_date d ON f.date_key = d.date_key
  GROUP BY d.year, d.month
)
SELECT year, month, revenue,
  ROUND(100 * (revenue - LAG(revenue) OVER (ORDER BY year, month))
        / LAG(revenue) OVER (ORDER BY year, month), 2) AS growth_pct
FROM monthly ORDER BY year, month;

-- 6. Running total of revenue
WITH daily AS (
  SELECT d.full_date, SUM(f.sales_amount) AS revenue
  FROM fact_sales f JOIN dim_date d ON f.date_key = d.date_key
  GROUP BY d.full_date
)
SELECT full_date, revenue, SUM(revenue) OVER (ORDER BY full_date) AS running_total
FROM daily ORDER BY full_date;

-- 7. Top 10 customers
SELECT c.customer_name, c.city, SUM(f.sales_amount) AS revenue
FROM fact_sales f JOIN dim_customer c ON f.customer_id = c.customer_id
GROUP BY c.customer_name, c.city ORDER BY revenue DESC LIMIT 10;

-- 8. Customers who bought in 3 or more categories
SELECT f.customer_id, COUNT(DISTINCT p.category) AS categories
FROM fact_sales f JOIN dim_product p ON f.product_id = p.product_id
GROUP BY f.customer_id HAVING COUNT(DISTINCT p.category) >= 3 ORDER BY f.customer_id;

-- 9. Weekend vs weekday sales
SELECT CASE WHEN d.day_name IN ('Saturday', 'Sunday') THEN 'Weekend' ELSE 'Weekday' END AS day_type,
  COUNT(*) AS orders, ROUND(AVG(f.sales_amount), 2) AS avg_order_value
FROM fact_sales f JOIN dim_date d ON f.date_key = d.date_key
GROUP BY 1;

-- 10. Products selling below the average product revenue (subquery)
WITH product_sales AS (
  SELECT product_id, SUM(sales_amount) AS revenue FROM fact_sales GROUP BY product_id
)
SELECT p.product_name, s.revenue
FROM product_sales s JOIN dim_product p ON s.product_id = p.product_id
WHERE s.revenue < (SELECT AVG(revenue) FROM product_sales)
ORDER BY s.revenue;
