-- Module 1: Olist Business Analysis Queries

USE olist_db;

-- ============================================================================
-- 1. Sales Trends
-- ============================================================================

-- A. Sales by Category (Top 10 categories by revenue)
SELECT 
    t.product_category_name_english AS category,
    COUNT(oi.order_item_id) AS total_items_sold,
    ROUND(SUM(oi.price), 2) AS total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN product_category_name_translation t ON p.product_category_name = t.product_category_name
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY t.product_category_name_english
ORDER BY total_revenue DESC
LIMIT 10;

-- B. Sales by Region (State)
SELECT 
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(op.payment_value), 2) AS total_revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_payments op ON o.order_id = op.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY total_revenue DESC;

-- C. Sales Trends over Time (Monthly Revenue)
SELECT 
    DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS order_month,
    COUNT(DISTINCT o.order_id) AS total_orders,
    ROUND(SUM(op.payment_value), 2) AS total_revenue
FROM orders o
JOIN order_payments op ON o.order_id = op.order_id
WHERE o.order_status = 'delivered'
GROUP BY order_month
ORDER BY order_month;


-- ============================================================================
-- 2. Customer Segmentation by Order Frequency
-- ============================================================================
-- Note: Olist data shows most customers only order once.
-- We group customers into One-time, Two-time, and Frequent buyers.

WITH customer_orders AS (
    SELECT 
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) as num_orders,
        ROUND(SUM(op.payment_value), 2) as total_spent
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_payments op ON o.order_id = op.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT 
    CASE 
        WHEN num_orders = 1 THEN 'One-time Buyer'
        WHEN num_orders = 2 THEN 'Two-time Buyer'
        ELSE 'Frequent Buyer (3+)'
    END AS customer_segment,
    COUNT(customer_unique_id) AS number_of_customers,
    ROUND(SUM(total_spent), 2) AS total_segment_revenue
FROM customer_orders
GROUP BY customer_segment
ORDER BY number_of_customers DESC;


-- ============================================================================
-- 3. Delivery Delay Analysis
-- ============================================================================

-- A. Overall Late Delivery Percentage
SELECT 
    COUNT(order_id) AS total_delivered_orders,
    SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date THEN 1 ELSE 0 END) AS late_deliveries,
    ROUND((SUM(CASE WHEN order_delivered_customer_date > order_estimated_delivery_date THEN 1 ELSE 0 END) / COUNT(order_id)) * 100, 2) AS late_percentage
FROM orders
WHERE order_status = 'delivered' 
AND order_delivered_customer_date IS NOT NULL
AND order_estimated_delivery_date IS NOT NULL;

-- B. Delivery Delay by State (Where are delays happening the most?)
SELECT 
    c.customer_state,
    COUNT(o.order_id) AS total_orders,
    SUM(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END) AS late_orders,
    ROUND((SUM(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END) / COUNT(o.order_id)) * 100, 2) AS late_percentage,
    ROUND(AVG(DATEDIFF(o.order_delivered_customer_date, o.order_purchase_timestamp)), 2) AS avg_delivery_time_days
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
AND o.order_delivered_customer_date IS NOT NULL
AND o.order_estimated_delivery_date IS NOT NULL
GROUP BY c.customer_state
HAVING total_orders > 100
ORDER BY late_percentage DESC;
