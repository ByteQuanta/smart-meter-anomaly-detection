import pandas as pd
from statsmodels.tsa.stattools import acf


def detect_seasonality(
    df: pd.DataFrame,
    value_col: str = "consumption_kwh",
    max_lag: int = 96
) -> dict:
    series = df[value_col].dropna()

    acf_vals = acf(series, nlags=max_lag, fft=True)

    # strongest non-zero lag
    lag_strength = {
        lag: abs(acf_vals[lag])
        for lag in range(1, len(acf_vals))
    }

    best_lag = max(lag_strength, key=lag_strength.get)

    return {
        "method": "acf",
        "dominant_lag": int(best_lag),
        "strength": round(lag_strength[best_lag], 4),
        "seasonal": lag_strength[best_lag] > 0.3,
    }
