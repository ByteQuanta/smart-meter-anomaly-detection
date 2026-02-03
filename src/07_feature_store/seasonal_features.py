# src/07_feature_store/seasonal_features.py

import pandas as pd
import numpy as np


def build_seasonal_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    hour = df["timestamp"].dt.hour

    # Cyclic encoding
    df["hour_sin"] = np.sin(2 * np.pi * hour / 24)
    df["hour_cos"] = np.cos(2 * np.pi * hour / 24)

    return df
