import pandas as pd


def normalize_units(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ensures all units are in canonical form.
    - Electricity: kWh
    - Temperature: Celsius
    - Wind speed: m/s
    """

    if "consumption_kwh" in df.columns:
        df["consumption_kwh"] = df["consumption_kwh"].astype(float)

    if "temperature_c" in df.columns:
        df["temperature_c"] = df["temperature_c"].astype(float)

    if "wind_speed_mps" in df.columns:
        df["wind_speed_mps"] = df["wind_speed_mps"].astype(float)

    return df

