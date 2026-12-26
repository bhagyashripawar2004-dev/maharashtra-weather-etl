import pandas as pd
from src.pipeline import clean_and_enrich

def test_clean_and_enrich_handles_nulls_and_tags():
    sample = pd.DataFrame({
        "city": ["Mumbai", "Pune"],
        "obs_date": ["2026-12-25", "2026-12-25"],
        "max_temp_c": [31.5, 29.0],
        "min_temp_c": [22.0, 14.0],
        "rainfall_mm": [None, 0.0],
        "max_wind_kmh": [14.2, None],
    })

    result = clean_and_enrich(sample)

    assert len(result) == 2
    assert result.loc[0, "rainfall_mm"] == 0.0
    assert result.loc[0, "temp_spread_c"] == 9.5
    assert result.loc[0, "day_condition"] == "Normal"
    assert result.loc[1, "day_condition"] == "Cool"
