-- ShopInsight analytics queries (SQLite). Revenue = quantity*price of orders with status delivered/shipped/processing/approved.
-- Q1 Total revenue: headline KPI for the business.
SELECT ROUND(SUM(oi.quantity*oi.price),2) AS total_revenue FROM order_items oi JOIN orders o ON o.order_id=oi.order_id WHERE o.order_status NOT IN ('canceled','unavailable');
-- Q2 Total orders: demand volume.
SELECT COUNT(*) AS total_orders FROM orders;
-- Q3 Total customers who placed orders.
SELECT COUNT(DISTINCT customer_id) AS total_customers FROM orders;
-- Q4 Average order value: revenue per revenue-generating order.
SELECT ROUND(SUM(oi.quantity*oi.price)/COUNT(DISTINCT oi.order_id),2) AS aov FROM order_items oi JOIN orders o ON o.order_id=oi.order_id WHERE o.order_status NOT IN ('canceled','unavailable');
-- Q5 Top-selling products by units: inventory and marketing focus.
SELECT p.product_id,p.product_name,SUM(oi.quantity) AS units FROM order_items oi JOIN products p ON p.product_id=oi.product_id JOIN orders o ON o.order_id=oi.order_id WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY p.product_id ORDER BY units DESC LIMIT 10;
-- Q6 Monthly revenue: trend and seasonality.
SELECT substr(o.order_purchase_date,1,7) AS month, ROUND(SUM(oi.quantity*oi.price),2) AS revenue FROM orders o JOIN order_items oi ON oi.order_id=o.order_id WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY month ORDER BY month;
-- Q7 Category-wise revenue: which categories drive income.
SELECT p.product_category,ROUND(SUM(oi.quantity*oi.price),2) AS revenue FROM order_items oi JOIN products p ON p.product_id=oi.product_id JOIN orders o ON o.order_id=oi.order_id WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY revenue DESC;
-- Q8 City-wise revenue: regional demand.
SELECT c.customer_city,ROUND(SUM(oi.quantity*oi.price),2) AS revenue FROM order_items oi JOIN orders o ON o.order_id=oi.order_id JOIN customers c ON c.customer_id=o.customer_id WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1 ORDER BY revenue DESC;
-- Q9 Payment method distribution: payment gateway priorities.
SELECT payment_type,COUNT(*) AS payments,ROUND(SUM(payment_value),2) AS value FROM payments GROUP BY payment_type ORDER BY payments DESC;
-- Q10 Cancelled orders and cancellation rate.
SELECT COUNT(*) AS cancelled, ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM orders),2) AS cancel_pct FROM orders WHERE order_status='canceled';
-- Q11 Repeat customers: loyalty.
SELECT COUNT(*) AS repeat_customers FROM (SELECT customer_id FROM orders GROUP BY customer_id HAVING COUNT(*)>1);
-- Q12 Purchase frequency distribution: how many customers ordered N times.
SELECT n_orders,COUNT(*) AS customers FROM (SELECT customer_id,COUNT(*) AS n_orders FROM orders GROUP BY customer_id) GROUP BY n_orders ORDER BY n_orders;
-- Q13 Top 10 customers by spend.
SELECT c.customer_id,c.customer_name,ROUND(SUM(oi.quantity*oi.price),2) AS spend FROM customers c JOIN orders o ON o.customer_id=c.customer_id JOIN order_items oi ON oi.order_id=o.order_id WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY c.customer_id ORDER BY spend DESC LIMIT 10;
-- Q14 Average delivery time (days) of delivered orders.
SELECT ROUND(AVG(delivery_days),2) AS avg_days, ROUND(100.0*SUM(is_late)/COUNT(*),2) AS late_pct FROM orders WHERE order_status='delivered';
-- Q15 CTE: revenue per order then average per month.
WITH order_rev AS (SELECT o.order_id,substr(o.order_purchase_date,1,7) AS month,SUM(oi.quantity*oi.price) AS rev FROM orders o JOIN order_items oi ON oi.order_id=o.order_id WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY o.order_id)
SELECT month,COUNT(*) AS orders,ROUND(SUM(rev),2) AS revenue,ROUND(AVG(rev),2) AS aov FROM order_rev GROUP BY month ORDER BY month;
-- Q16 Window function: running (cumulative) revenue by month.
WITH m AS (SELECT substr(o.order_purchase_date,1,7) AS month,SUM(oi.quantity*oi.price) AS revenue FROM orders o JOIN order_items oi ON oi.order_id=o.order_id WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY month)
SELECT month,ROUND(revenue,2) AS revenue,ROUND(SUM(revenue) OVER (ORDER BY month),2) AS cumulative_revenue FROM m;
-- Q17 Rank products within each category by revenue (top 3 each).
WITH pr AS (SELECT p.product_category,p.product_name,SUM(oi.quantity*oi.price) AS rev FROM order_items oi JOIN products p ON p.product_id=oi.product_id JOIN orders o ON o.order_id=oi.order_id WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY p.product_id),
rk AS (SELECT *,RANK() OVER (PARTITION BY product_category ORDER BY rev DESC) AS rnk FROM pr)
SELECT product_category,product_name,ROUND(rev,2) AS revenue,rnk FROM rk WHERE rnk<=3 ORDER BY product_category,rnk;
-- Q18 Month-over-month growth using LAG.
WITH m AS (SELECT substr(o.order_purchase_date,1,7) AS month,SUM(oi.quantity*oi.price) AS revenue FROM orders o JOIN order_items oi ON oi.order_id=o.order_id WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY month)
SELECT month,ROUND(revenue,2) AS revenue,ROUND(100.0*(revenue-LAG(revenue) OVER (ORDER BY month))/LAG(revenue) OVER (ORDER BY month),2) AS mom_growth_pct FROM m;
-- Q19 Customer segmentation by spend (Gold>1000, Silver>200, Bronze>0).
WITH s AS (SELECT c.customer_id,COALESCE(SUM(CASE WHEN o.order_status NOT IN ('canceled','unavailable') THEN oi.quantity*oi.price END),0) AS spend FROM customers c LEFT JOIN orders o ON o.customer_id=c.customer_id LEFT JOIN order_items oi ON oi.order_id=o.order_id GROUP BY c.customer_id)
SELECT CASE WHEN spend>1000 THEN 'Gold' WHEN spend>200 THEN 'Silver' WHEN spend>0 THEN 'Bronze' ELSE 'Inactive' END AS segment,COUNT(*) AS customers,ROUND(SUM(spend),2) AS revenue FROM s GROUP BY segment ORDER BY revenue DESC;
-- Q20 Revenue contribution % per category (window over total).
WITH c AS (SELECT p.product_category,SUM(oi.quantity*oi.price) AS rev FROM order_items oi JOIN products p ON p.product_id=oi.product_id JOIN orders o ON o.order_id=oi.order_id WHERE o.order_status NOT IN ('canceled','unavailable') GROUP BY 1)
SELECT product_category,ROUND(rev,2) AS revenue,ROUND(100.0*rev/SUM(rev) OVER (),2) AS contribution_pct FROM c ORDER BY rev DESC;
-- Q21 Average review score by category.
SELECT p.product_category,ROUND(AVG(r.review_score),2) AS avg_score FROM reviews r JOIN order_items oi ON oi.order_id=r.order_id JOIN products p ON p.product_id=oi.product_id GROUP BY 1 ORDER BY avg_score DESC;
