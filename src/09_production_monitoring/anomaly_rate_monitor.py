from pathlib import Path
import json
from datetime import datetime

import pandas as pd
import numpy as np

# -----------------------
# Paths
# -----------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

PRED_PATH = (
    PROJECT_ROOT
    / "data"
    / "05_predictions"
    / "final_anomaly_decisions.parquet"
)

REPORT_DIR = (
    PROJECT_ROOT
    / "reports"
    / "09_production_monitoring"
)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

OUT_PATH = REPORT_DIR / "anomaly_rate_report.json"


# -----------------------
# Core logic
# -----------------------
def compute_anomaly_rate(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes daily anomaly rate.
    """
    df = df.copy()
    df["date"] = df["timestamp"].dt.date.astype(str)  # 👈 FIX

    daily = (
        df.groupby("date")["final_anomaly"]
        .mean()
        .reset_index(name="anomaly_rate")
    )

    return daily


def detect_rate_shift(
    rates: pd.Series,
    z_threshold: float = 3.0
) -> dict:
    """
    Detects anomaly rate spikes using z-score.
    """
    mean = rates.mean()
    std = rates.std(ddof=0)

    if std == 0 or np.isnan(std):
        return {
            "mean_rate": float(mean),
            "std_rate": float(std),
            "z_score": 0.0,
            "alert": False,
            "severity": "none",
        }

    latest = rates.iloc[-1]
    z = (latest - mean) / std

    if z > z_threshold:
        severity = "critical"
    elif z > z_threshold * 0.66:
        severity = "warning"
    else:
        severity = "none"

    alert_flag = bool(z > z_threshold * 0.66)   # 👈 FIX

    return {
        "mean_rate": round(float(mean), 4),
        "std_rate": round(float(std), 4),
        "latest_rate": round(float(latest), 4),
        "z_score": round(float(z), 2),
        "alert": alert_flag,                     # 👈 FIX
        "severity": severity,
    }


# -----------------------
# Orchestrator
# -----------------------
def run_anomaly_rate_monitor(df: pd.DataFrame) -> dict:
    daily_rates = compute_anomaly_rate(df)
    shift = detect_rate_shift(daily_rates["anomaly_rate"])

    return {
        "generated_at": datetime.utcnow().isoformat(),
        "window_days": len(daily_rates),
        "daily_rates": daily_rates.tail(14).to_dict(orient="records"),
        "rate_shift_analysis": shift,
    }


# -----------------------
# CLI
# -----------------------
if __name__ == "__main__":
    df = pd.read_parquet(PRED_PATH)

    required_cols = {"timestamp", "final_anomaly"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.sort_values("timestamp")

    report = run_anomaly_rate_monitor(df)

    with open(OUT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("📈 Anomaly rate report written to:", OUT_PATH)

    shift = report["rate_shift_analysis"]
    if shift["severity"] != "none":
        print(
            f"🚨 ALERT [{shift['severity'].upper()}] | "
            f"z={shift['z_score']} | "
            f"rate={shift.get('latest_rate')}"
        )
