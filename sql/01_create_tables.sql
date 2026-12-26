CREATE DATABASE IF NOT EXISTS weather_warehouse;
USE weather_warehouse;

CREATE TABLE IF NOT EXISTS fact_daily_weather (
    city VARCHAR(40) NOT NULL,
    obs_date DATE NOT NULL,
    max_temp_c DECIMAL(5,2) NOT NULL,
    min_temp_c DECIMAL(5,2) NOT NULL,
    temp_spread_c DECIMAL(5,2) NOT NULL,
    rainfall_mm DECIMAL(6,2) DEFAULT 0.00,
    max_wind_kmh DECIMAL(6,2) DEFAULT 0.00,
    day_condition VARCHAR(20) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (city, obs_date)
);

CREATE TABLE IF NOT EXISTS pipeline_audit_log (
    batch_id INT AUTO_INCREMENT PRIMARY KEY,
    started_at DATETIME NOT NULL,
    finished_at DATETIME NOT NULL,
    records_processed INT NOT NULL,
    batch_status VARCHAR(15) NOT NULL,
    notes VARCHAR(255)
);
