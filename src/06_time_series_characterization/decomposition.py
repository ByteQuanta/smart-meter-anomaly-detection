import pandas as pd
from statsmodels.tsa.seasonal import STL


def run_decomposition(
    df: pd.DataFrame,
    value_col: str = "consumption_kwh",
    period: int | None = None,
) -> dict:
    series = df[value_col]

    if period is None:
        inferred_freq = pd.infer_freq(df["timestamp"])
        if inferred_freq in ("30T", "30min"):
            period = 48
        elif inferred_freq in ("H", "1H"):
            period = 24
        else:
            period = max(7, len(series) // 20)

    stl = STL(series, period=period, robust=True)
    res = stl.fit()

    trend = res.trend
    seasonal = res.seasonal
    resid = res.resid

    total_var = series.var()
    trend_var = trend.var() / total_var if total_var > 0 else 0.0
    seasonal_var = seasonal.var() / total_var if total_var > 0 else 0.0
    resid_var = resid.var() / total_var if total_var > 0 else 0.0

    return {
        "method": "STL",
        "period": int(period),
        "variance_ratio": {
            "trend": float(round(trend_var, 4)),
            "seasonal": float(round(seasonal_var, 4)),
            "residual": float(round(resid_var, 4)),
        },
        "signal_strength": {
            "trend_strength": float(
                round(1 - resid.var() / (trend + resid).var(), 4)
            ),
            "seasonal_strength": float(
                round(1 - resid.var() / (seasonal + resid).var(), 4)
            ),
        },
    }

