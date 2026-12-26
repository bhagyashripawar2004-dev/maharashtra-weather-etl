import os
import logging
from datetime import datetime
import requests
import pandas as pd
from src.db import get_connection

os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("logs/etl.log"),
        logging.StreamHandler()
    ]
)

LOCATIONS = [
    ("Mumbai", 19.0760, 72.8777),
    ("Pune", 18.5204, 73.8567),
    ("Nashik", 19.9975, 73.7898),
    ("Nagpur", 21.1458, 79.0882),
    ("Jalgaon", 21.0077, 75.5626),
]

ENDPOINT = "https://open-meteo.com"

def pull_weather(city, lat, lon, days_back=5):
    query = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
        "timezone": "Asia/Kolkata",
        "past_days": days_back,
        "forecast_days": 1,
    }
    resp = requests.get(ENDPOINT, params=query, timeout=15)
    resp.raise_for_status()
    data = resp.json().get("daily", {})

    return pd.DataFrame({
        "city": city,
        "obs_date": data.get("time", []),
        "max_temp_c": data.get("temperature_2m_max", []),
        "min_temp_c": data.get("temperature_2m_min", []),
        "rainfall_mm": data.get("precipitation_sum", []),
        "max_wind_kmh": data.get("wind_speed_10m_max", []),
    })

def tag_condition(rain, tmax, tmin):
    if rain >= 5.0:
        return "Rainy"
    if tmax >= 36.0:
        return "Hot"
    if tmin <= 15.0:
        return "Cool"
    return "Normal"

def clean_and_enrich(df):
    out = df.dropna(subset=["city", "obs_date", "max_temp_c", "min_temp_c"]).copy()
    out["rainfall_mm"] = out["rainfall_mm"].fillna(0.0)
    out["max_wind_kmh"] = out["max_wind_kmh"].fillna(0.0)
    out["temp_spread_c"] = (out["max_temp_c"] - out["min_temp_c"]).round(2)
    out["day_condition"] = [
        tag_condition(r, mx, mn)
        for r, mx, mn in zip(out["rainfall_mm"], out["max_temp_c"], out["min_temp_c"])
    ]
    return out

def upsert_records(df, start_ts):
    conn = get_connection()
    cur = conn.cursor()

    sql = """
        INSERT INTO fact_daily_weather (
            city, obs_date, max_temp_c, min_temp_c,
            temp_spread_c, rainfall_mm, max_wind_kmh, day_condition
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            max_temp_c = VALUES(max_temp_c),
            min_temp_c = VALUES(min_temp_c),
            temp_spread_c = VALUES(temp_spread_c),
            rainfall_mm = VALUES(rainfall_mm),
            max_wind_kmh = VALUES(max_wind_kmh),
            day_condition = VALUES(day_condition)
    """

    payload = [
        (
            row.city,
            row.obs_date,
            round(float(row.max_temp_c), 2),
            round(float(row.min_temp_c), 2),
            round(float(row.temp_range_c) if hasattr(row, "temp_range_c") else float(row.temp_spread_c), 2),
            round(float(row.rainfall_mm), 2),
            round(float(row.max_wind_kmh), 2),
            row.day_condition,
        )
        for row in df.itertuples(index=False)
    ]

    cur.executemany(sql, payload)
    cur.execute(
        """
        INSERT INTO pipeline_audit_log (started_at, finished_at, records_processed, batch_status, notes)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (start_ts, datetime.now(), len(payload), "SUCCESS", "Daily sync completed"),
    )
    conn.commit()
    cur.close()
    conn.close()
    return len(payload)

def main():
    start_ts = datetime.now()
    logging.info("Starting Maharashtra weather ETL batch...")
    try:
        batches = [pull_weather(c, lat, lon) for c, lat, lon in LOCATIONS]
        raw_df = pd.concat(batches, ignore_index=True)
        clean_df = clean_and_enrich(raw_df)
        count = upsert_records(clean_df, start_ts)
        logging.info("Batch finished: %d rows upserted.", count)
    except Exception as exc:
        logging.exception("Batch failed: %s", exc)
        raise

if __name__ == "__main__":
    main()
