import pandas as pd

SEMANTIC_MAP = {
    "Timestamp": "timestamp",
    "Electricity_Consumed": "consumption_kwh",
    "Temperature": "temperature_c",
    "Humidity": "humidity_pct",
    "Wind_Speed": "wind_speed_mps",
    "Avg_Past_Consumption": "avg_past_consumption_kwh",
    "Anomaly_Label": "label",
}


def apply_semantic_mapping(df: pd.DataFrame) -> pd.DataFrame:
    missing = set(SEMANTIC_MAP.keys()) - set(df.columns)
    if missing:
        raise ValueError(f"Missing expected columns: {missing}")

    return df.rename(columns=SEMANTIC_MAP)


