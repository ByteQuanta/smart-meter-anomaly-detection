from pathlib import Path
import pandas as pd
import numpy as np
from statsmodels.tsa.seasonal import STL

# -----------------------
# Paths
# -----------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "03_standardized" / "smart_meter_semantic.parquet"
OUT_DIR = PROJECT_ROOT / "data" / "05_predictions"
OUT_DIR.mkdir(parents=True, exist_ok=True)

OUT_PATH = OUT_DIR / "stl_residual_predictions.parquet"


def run_stl_residual_detector(
    df: pd.DataFrame,
    value_col: str = "consumption_kwh",
    period: int = 48,
    z_threshold: float = 3.0,
) -> pd.DataFrame:
    """
    STL-based anomaly detection using residual z-scores.
    """

    df = df.sort_values("timestamp").copy()

    stl = STL(df[value_col], period=period, robust=True)
    res = stl.fit()

    resid = res.resid
    z_scores = (resid - resid.mean()) / resid.std()

    anomaly_label = (np.abs(z_scores) > z_threshold).astype(int)

    return pd.DataFrame({
        "timestamp": df["timestamp"],
        "stl_residual": resid,
        "stl_zscore": z_scores,
        "anomaly_label": anomaly_label,
    })


if __name__ == "__main__":
    df = pd.read_parquet(DATA_PATH)

    preds = run_stl_residual_detector(df)

    preds.to_parquet(OUT_PATH, index=False)

    print("📉 STL residual predictions written to:", OUT_PATH)
    print("📊 Anomaly ratio:", preds["anomaly_label"].mean().round(4))
