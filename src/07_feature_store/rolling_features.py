# src/07_feature_store/rolling_features.py

import pandas as pd


def build_rolling_features(
    df: pd.DataFrame,
    value_col: str = "consumption_kwh",
    windows: list[int] = [6, 12, 48]
) -> pd.DataFrame:
    df = df.copy()

    for w in windows:
        df[f"roll_mean_{w}"] = df[value_col].rolling(w).mean()
        df[f"roll_std_{w}"] = df[value_col].rolling(w).std()
        df[f"roll_min_{w}"] = df[value_col].rolling(w).min()
        df[f"roll_max_{w}"] = df[value_col].rolling(w).max()

    return df
