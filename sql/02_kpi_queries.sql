USE weather_warehouse;

-- City-wise 3-day moving average max temperature
SELECT
    city,
    obs_date,
    max_temp_c,
    ROUND(AVG(max_temp_c) OVER (
        PARTITION BY city ORDER BY obs_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2) AS moving_avg_3d
FROM fact_daily_weather;

-- Day-over-day temperature swing
SELECT
    city,
    obs_date,
    max_temp_c,
    max_temp_c - LAG(max_temp_c) OVER (PARTITION BY city ORDER BY obs_date) AS delta_temp
FROM fact_daily_weather;
