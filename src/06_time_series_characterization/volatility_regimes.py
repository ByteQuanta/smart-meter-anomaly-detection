import pandas as pd


def analyze_volatility_regimes(
    df: pd.DataFrame,
    value_col: str = "consumption_kwh",
    window: int = 48
) -> dict:
    series = df[value_col].dropna()

    rolling_std = series.rolling(window).std()

    high_vol_ratio = (rolling_std > rolling_std.median()).mean()

    return {
        "method": "rolling_std",
        "window": window,
        "high_volatility_ratio": round(high_vol_ratio, 4),
        "volatile": high_vol_ratio > 0.3,
    }
