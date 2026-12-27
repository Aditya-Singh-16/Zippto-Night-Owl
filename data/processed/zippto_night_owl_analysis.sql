
-- Q1
SELECT
    COUNT(*) AS total_delivered_orders
FROM orders
WHERE status = 'DELIVERED';


-- Q2
SELECT
    o.city_clean AS city,
    SUM(
        o.gmv + COALESCE(r.gmv, 0)
    ) AS net_gmv
FROM orders o
LEFT JOIN orders r
    ON r.order_id = o.order_id || '-R'
    AND r.status = 'REFUNDED'
WHERE o.status = 'DELIVERED'
  AND o.created_at_ist >= '2026-09-28 00:00:00'
GROUP BY o.city_clean
ORDER BY net_gmv DESC;


-- Q3
SELECT
    CASE
        WHEN CAST(strftime('%H', created_at_ist) AS INTEGER)
             BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*)
         FROM orders
         WHERE status = 'DELIVERED'
           AND created_at_ist >= '2026-09-28 00:00:00'),
        2
    ) AS share_percent
FROM orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00'
GROUP BY period
ORDER BY period;


-- Q4
SELECT
    CASE
        WHEN CAST(strftime('%H', created_at_ist) AS INTEGER)
             BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS total_orders,
    ROUND(SUM(gmv), 2) AS total_gmv,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00'
GROUP BY period
ORDER BY period;


-- Q5
SELECT
    CASE
        WHEN CAST(strftime('%H', created_at_ist) AS INTEGER)
             BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS period,

    COUNT(*) AS total_orders,

    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1
            ELSE 0
        END
    ) AS on_time_orders,

    ROUND(
        SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1.0
                ELSE 0
            END
        ) * 100.0 / COUNT(*),
        2
    ) AS on_time_percent

FROM orders
WHERE status = 'DELIVERED'
  AND created_at_ist >= '2026-09-28 00:00:00'
GROUP BY period
ORDER BY period;


-- Q6
WITH delivered AS (
    SELECT
        o.order_id,
        CASE
            WHEN o.order_hour BETWEEN 0 AND 3
            THEN 'Night'
            ELSE 'Day'
        END AS period,

        o.net_revenue
            + COALESCE(r.net_revenue, 0)
            - o.packaging_cost
            - o.rider_cost AS contribution_before_store_cost

    FROM orders o

    LEFT JOIN orders r
        ON r.order_id = o.order_id || '-R'
        AND r.status = 'REFUNDED'

    WHERE o.status = 'DELIVERED'
      AND o.created_at_ist >= '2026-09-28 00:00:00'
),

summary AS (
    SELECT
        period,
        COUNT(*) AS delivered_orders,
        SUM(contribution_before_store_cost)
            AS contribution_before_store_cost
    FROM delivered
    GROUP BY period
)

SELECT
    period,
    delivered_orders,
    ROUND(contribution_before_store_cost, 2)
        AS contribution_before_store_cost,

    CASE
        WHEN period = 'Night'
        THEN (SELECT COUNT(*) * 2300 FROM store_nights)
        ELSE 0
    END AS night_store_cost,

    ROUND(
        contribution_before_store_cost -
        CASE
            WHEN period = 'Night'
            THEN (SELECT COUNT(*) * 2300 FROM store_nights)
            ELSE 0
        END,
        2
    ) AS final_contribution,

    ROUND(
        (
            contribution_before_store_cost -
            CASE
                WHEN period = 'Night'
                THEN (SELECT COUNT(*) * 2300 FROM store_nights)
                ELSE 0
            END
        ) / delivered_orders,
        2
    ) AS contribution_per_order

FROM summary
ORDER BY period;


-- Q7
WITH night_delivered AS (
    SELECT
        o.order_id,
        o.store_id,
        s.city,
        o.net_revenue + COALESCE(r.net_revenue, 0)
            - o.packaging_cost
            - o.rider_cost AS contribution_before_store_cost

    FROM orders o

    JOIN stores s
        ON o.store_id = s.store_id

    LEFT JOIN orders r
        ON r.order_id = o.order_id || '-R'
        AND r.status = 'REFUNDED'

    WHERE o.status = 'DELIVERED'
      AND o.created_at_ist >= '2026-09-28 00:00:00'
      AND o.order_hour BETWEEN 0 AND 3
),

city_contribution AS (
    SELECT
        city,
        COUNT(*) AS delivered_night_orders,
        SUM(contribution_before_store_cost)
            AS contribution_before_store_cost
    FROM night_delivered
    GROUP BY city
),

city_store_cost AS (
    SELECT
        s.city,
        COUNT(*) * 2300 AS night_store_cost
    FROM stores s
    JOIN store_nights sn
        ON s.store_id = sn.store_id
    WHERE s.night_enabled = 1
    GROUP BY s.city
)

SELECT
    c.city,
    c.delivered_night_orders,
    ROUND(c.contribution_before_store_cost, 2)
        AS contribution_before_store_cost,
    COALESCE(sc.night_store_cost, 0) AS night_store_cost,

    ROUND(
        c.contribution_before_store_cost
        - COALESCE(sc.night_store_cost, 0), 2
    ) AS final_contribution,

    ROUND(
        (
            c.contribution_before_store_cost
            - COALESCE(sc.night_store_cost, 0)
        ) / c.delivered_night_orders, 2
    ) AS contribution_per_night_order

FROM city_contribution c
LEFT JOIN city_store_cost sc
    ON c.city = sc.city

ORDER BY contribution_per_night_order ASC;


-- Q8
WITH night_customer_counts AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders
    WHERE status = 'DELIVERED'
      AND created_at_ist >= '2026-09-28 00:00:00'
      AND order_hour BETWEEN 0 AND 3
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS customers_with_night_order,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        AS repeat_customers,
    ROUND(
        SUM(CASE WHEN night_orders >= 2 THEN 1.0 ELSE 0 END)
        * 100.0 / COUNT(*),
        2
    ) AS night_repeat_rate_percent
FROM night_customer_counts;


-- Q9
WITH delivered AS (
    SELECT
        o.order_id,
        CASE
            WHEN o.order_hour BETWEEN 0 AND 3 THEN 'Night'
            ELSE 'Day'
        END AS period,
        o.gmv
    FROM orders o
    WHERE o.status = 'DELIVERED'
      AND o.created_at_ist >= '2026-09-28 00:00:00'
),
refunds AS (
    SELECT
        SUBSTR(order_id, 1, LENGTH(order_id) - 2) AS original_order_id,
        ABS(gmv) AS refunded_gmv
    FROM orders
    WHERE status = 'REFUNDED'
)
SELECT
    d.period,
    ROUND(SUM(d.gmv), 2) AS original_gmv,
    ROUND(SUM(COALESCE(r.refunded_gmv, 0)), 2) AS refunded_gmv,
    ROUND(
        SUM(COALESCE(r.refunded_gmv, 0)) * 100.0 / SUM(d.gmv),
        2
    ) AS refund_rate_percent
FROM delivered d
LEFT JOIN refunds r
    ON d.order_id = r.original_order_id
GROUP BY d.period
ORDER BY d.period;


-- Q10
SELECT
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_order_rows_removed
FROM raw_orders;


-- Q11
SELECT
    COUNT(*) AS utc_timestamp_rows
FROM raw_orders
WHERE created_at LIKE '%Z';


-- Q12
WITH night_orders_per_customer AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders
    WHERE status = 'DELIVERED'
      AND created_at_ist >= '2026-09-28 00:00:00'
      AND order_hour BETWEEN 0 AND 3
    GROUP BY customer_id
)
SELECT
    e.experiment_group,
    COUNT(*) AS assigned_users,
    SUM(COALESCE(n.night_orders, 0)) AS total_night_orders,
    ROUND(AVG(COALESCE(n.night_orders, 0)), 4)
        AS avg_night_orders_per_user
FROM experiment_assignment e
LEFT JOIN night_orders_per_customer n
    ON e.customer_id = n.customer_id
GROUP BY e.experiment_group
ORDER BY e.experiment_group;

