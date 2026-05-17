WITH order_payment AS (
    SELECT
        order_id,
        SUM(payment_value) AS payment_value
    FROM olist_order_payments
    GROUP BY order_id
)
SELECT
    t.product_category_name_english AS Category,
    COUNT(DISTINCT o.order_id) AS Num_order,
    SUM(p.payment_value) AS Revenue
FROM olist_orders AS o
INNER JOIN olist_order_items AS oi
    ON o.order_id = oi.order_id
INNER JOIN olist_products AS pr
    ON oi.product_id = pr.product_id
INNER JOIN product_category_name_translation AS t
    ON pr.product_category_name = t.product_category_name
INNER JOIN order_payment AS p
    ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
    AND o.order_delivered_customer_date IS NOT NULL
    AND t.product_category_name_english IS NOT NULL
GROUP BY t.product_category_name_english
ORDER BY Revenue DESC
LIMIT 10;
