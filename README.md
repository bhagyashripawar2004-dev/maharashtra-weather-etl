# Maharashtra Weather Incremental ETL Pipeline

Automated Python + MySQL ETL pipeline that pulls daily weather observations for 5 Maharashtra cities (Mumbai, Pune, Nashik, Nagpur, Jalgaon) from the Open-Meteo REST API, validates and enriches records with `pandas`, and upserts them into MySQL without duplicates.

## Why I Built This
While practicing SQL window functions on real time-series data, I wanted an automated local warehouse that updates itself daily using idempotent `ON DUPLICATE KEY UPDATE` upserts and logs every batch run for auditability.

## Project Structure
- `sql/01_create_tables.sql` — Fact table with composite `(city, obs_date)` primary key and `pipeline_audit_log` table.
- `sql/02_kpi_queries.sql` — Window-function queries (`AVG() OVER` 3-day rolling average and `LAG()` day-over-day temperature diff).
- `src/pipeline.py` — API extraction, null handling, diurnal spread calculation, and batch upsert with file logging.
- `tests/test_transform.py` — Pytest unit tests covering null imputation and weather condition tagging.
- `.github/workflows/daily_etl.yml` — Scheduled CI workflow running unit tests automatically every day.

## Quick Start
1. Copy `.env.example` to `.env` and add your local MySQL credentials.
2. Create database and tables: `mysql -u root -p < sql/01_create_tables.sql`
3. Install dependencies: `pip install -r requirements.txt`
4. Run unit tests: `pytest`
5. Run ETL pipeline: `python -m src.pipeline`

## Sample Execution Output
```text
2026-12-26 09:14:02 [INFO] Starting Maharashtra weather ETL batch...
2026-12-26 09:14:05 [INFO] Batch finished: 30 rows upserted.
