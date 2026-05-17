WITH order_payment AS (
    SELECT
        order_id,
        SUM(payment_value) AS payment_value
    FROM olist_order_payments
    GROUP BY order_id
)
SELECT
    c.customer_state,
    SUM(p.payment_value) AS Revenue
FROM olist_orders AS o
INNER JOIN olist_customers AS c
    ON o.customer_id = c.customer_id
INNER JOIN order_payment AS p
    ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
    AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
ORDER BY Revenue DESC
LIMIT 10;
