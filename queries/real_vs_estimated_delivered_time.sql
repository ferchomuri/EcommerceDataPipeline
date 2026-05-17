WITH delivered_orders AS (
    SELECT DISTINCT
        order_id,
        order_purchase_timestamp,
        order_delivered_customer_date,
        order_estimated_delivery_date
    FROM olist_orders
    WHERE order_status = 'delivered'
        AND order_delivered_customer_date IS NOT NULL
)
SELECT
    STRFTIME('%m', order_purchase_timestamp) AS month_no,
    CASE STRFTIME('%m', order_purchase_timestamp)
        WHEN '01' THEN 'Jan'
        WHEN '02' THEN 'Feb'
        WHEN '03' THEN 'Mar'
        WHEN '04' THEN 'Apr'
        WHEN '05' THEN 'May'
        WHEN '06' THEN 'Jun'
        WHEN '07' THEN 'Jul'
        WHEN '08' THEN 'Aug'
        WHEN '09' THEN 'Sep'
        WHEN '10' THEN 'Oct'
        WHEN '11' THEN 'Nov'
        WHEN '12' THEN 'Dec'
    END AS month,
    AVG(CASE
        WHEN STRFTIME('%Y', order_purchase_timestamp) = '2016'
        THEN julianday(order_delivered_customer_date) - julianday(order_purchase_timestamp)
    END) AS Year2016_real_time,
    AVG(CASE
        WHEN STRFTIME('%Y', order_purchase_timestamp) = '2017'
        THEN julianday(order_delivered_customer_date) - julianday(order_purchase_timestamp)
    END) AS Year2017_real_time,
    AVG(CASE
        WHEN STRFTIME('%Y', order_purchase_timestamp) = '2018'
        THEN julianday(order_delivered_customer_date) - julianday(order_purchase_timestamp)
    END) AS Year2018_real_time,
    AVG(CASE
        WHEN STRFTIME('%Y', order_purchase_timestamp) = '2016'
        THEN julianday(order_estimated_delivery_date) - julianday(order_purchase_timestamp)
    END) AS Year2016_estimated_time,
    AVG(CASE
        WHEN STRFTIME('%Y', order_purchase_timestamp) = '2017'
        THEN julianday(order_estimated_delivery_date) - julianday(order_purchase_timestamp)
    END) AS Year2017_estimated_time,
    AVG(CASE
        WHEN STRFTIME('%Y', order_purchase_timestamp) = '2018'
        THEN julianday(order_estimated_delivery_date) - julianday(order_purchase_timestamp)
    END) AS Year2018_estimated_time
FROM delivered_orders
GROUP BY month_no
ORDER BY month_no ASC;
