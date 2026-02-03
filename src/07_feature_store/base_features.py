# src/07_feature_store/base_features.py

import pandas as pd
import numpy as np


def build_base_features(
    df: pd.DataFrame,
    value_col: str = "consumption_kwh"
) -> pd.DataFrame:
    df = df.copy()

    # Raw value
    df["consumption"] = df[value_col]

    # First difference
    df["diff_1"] = df[value_col].diff()

    # Percentage change
    df["pct_change"] = df[value_col].pct_change()

    # Log transform (safe)
    df["log_consumption"] = np.log1p(df[value_col])

    # Time-based features
    df["hour"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.dayofweek
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

    return df
