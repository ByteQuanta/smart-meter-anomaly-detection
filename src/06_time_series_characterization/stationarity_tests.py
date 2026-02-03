import pandas as pd
from statsmodels.tsa.stattools import adfuller, kpss


def run_unit_root_tests(
    series: pd.Series,
    alpha: float = 0.05
) -> dict:
    series = series.dropna()

    adf_stat, adf_pvalue, *_ = adfuller(series, autolag="AIC")
    kpss_stat, kpss_pvalue, *_ = kpss(series, nlags="auto")

    return {
        "adf": {
            "statistic": float(adf_stat),
            "p_value": float(adf_pvalue),
            "stationary": bool(adf_pvalue < alpha),
        },
        "kpss": {
            "statistic": float(kpss_stat),
            "p_value": float(kpss_pvalue),
            "stationary": bool(kpss_pvalue > alpha),
        },
        "overall_stationary": bool(
            adf_pvalue < alpha and kpss_pvalue > alpha
        ),
    }


def run_stationarity_tests(df: pd.DataFrame) -> dict:
    return run_unit_root_tests(df["consumption_kwh"])


