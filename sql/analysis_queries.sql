-- 1. Total number of historical orders

SELECT
    COUNT(*) AS total_orders
FROM deliveries;


-- 2. Orders by city

SELECT
    City,
    COUNT(*) AS total_orders
FROM deliveries
GROUP BY City
ORDER BY total_orders DESC;


-- 3. City-wise order percentage

SELECT
    City,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 /
        (SELECT COUNT(*) FROM deliveries),
        2
    ) AS order_percentage
FROM deliveries
GROUP BY City
ORDER BY total_orders DESC;
-- 4. Vehicle-wise delivery performance

SELECT
    Type_of_vehicle,
    COUNT(*) AS total_orders,
    ROUND(AVG("Time_taken (min)"), 2) AS avg_delivery_time,
    ROUND(AVG(distance_km), 2) AS avg_distance_km
FROM deliveries
GROUP BY Type_of_vehicle
ORDER BY avg_delivery_time ASC;


-- 5. Weather-wise delivery performance

SELECT
    Weather_conditions,
    COUNT(*) AS total_orders,
    ROUND(AVG("Time_taken (min)"), 2) AS avg_delivery_time,
    ROUND(AVG(distance_km), 2) AS avg_distance_km
FROM deliveries
GROUP BY Weather_conditions
ORDER BY avg_delivery_time DESC;


-- 6. Traffic-wise delivery performance

SELECT
    Road_traffic_density,
    COUNT(*) AS total_orders,
    ROUND(AVG("Time_taken (min)"), 2) AS avg_delivery_time,
    ROUND(AVG(distance_km), 2) AS avg_distance_km
FROM deliveries
GROUP BY Road_traffic_density
ORDER BY avg_delivery_time DESC;


-- 7. City-wise delivery performance

SELECT
    City,
    COUNT(*) AS total_orders,
    ROUND(AVG("Time_taken (min)"), 2) AS avg_delivery_time,
    ROUND(AVG(distance_km), 2) AS avg_distance_km
FROM deliveries
GROUP BY City
ORDER BY avg_delivery_time DESC;
-- 8. Midnight-hour orders by city (12 AM to before 4 AM)

WITH parsed AS (
    SELECT
        *,
        CASE
            WHEN TRY_CAST(TRIM(Time_Orderd) AS DOUBLE)
                 BETWEEN 0 AND 1
            THEN CAST(
                ROUND(
                    TRY_CAST(TRIM(Time_Orderd) AS DOUBLE) * 1440
                ) AS INTEGER
            ) % 1440

            ELSE
                EXTRACT(
                    HOUR FROM TRY_STRPTIME(
                        TRIM(Time_Orderd), '%H:%M'
                    )
                ) * 60
                +
                EXTRACT(
                    MINUTE FROM TRY_STRPTIME(
                        TRIM(Time_Orderd), '%H:%M'
                    )
                )
        END AS order_minutes
    FROM deliveries
)

SELECT
    City,
    COUNT(*) AS midnight_orders,
    ROUND(AVG("Time_taken (min)"), 2) AS avg_delivery_time
FROM parsed
WHERE order_minutes >= 0
  AND order_minutes < 240
GROUP BY City
ORDER BY midnight_orders DESC;