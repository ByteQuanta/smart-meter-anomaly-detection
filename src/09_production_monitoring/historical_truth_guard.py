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

OUT_PATH = REPORT_DIR / "historical_truth_guard_report.json"


# -----------------------
# Core logic
# -----------------------
def compute_daily_rate(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = df["timestamp"].dt.date.astype(str)
    df["dow"] = pd.to_datetime(df["date"]).dt.dayofweek

    daily = (
        df.groupby(["date", "dow"])["final_anomaly"]
        .mean()
        .reset_index(name="anomaly_rate")
    )
    return daily


def evaluate_against_history(
    daily: pd.DataFrame,
    lookback_days: int = 60,
    z_threshold: float = 3.0,
) -> dict:
    latest = daily.iloc[-1]
    hist = daily.iloc[:-1].tail(lookback_days)

    if hist.empty:
        return {
            "verdict": "insufficient_history",
            "reason": "not enough historical data",
        }

    # same day-of-week baseline
    same_dow = hist[hist["dow"] == latest["dow"]]

    baseline = same_dow if len(same_dow) >= 5 else hist

    mean = baseline["anomaly_rate"].mean()
    std = baseline["anomaly_rate"].std(ddof=0)

    if std == 0 or np.isnan(std):
        z = 0.0
    else:
        z = (latest["anomaly_rate"] - mean) / std

    verdict = (
        "confirmed_anomaly"
        if z > z_threshold
        else "historically_normal"
    )

    return {
        "latest_date": latest["date"],
        "latest_rate": round(float(latest["anomaly_rate"]), 4),
        "baseline_mean": round(float(mean), 4),
        "baseline_std": round(float(std), 4),
        "z_score": round(float(z), 2),
        "verdict": verdict,
        "baseline_scope": (
            "same_day_of_week"
            if len(same_dow) >= 5
            else "all_history"
        ),
    }


# -----------------------
# Orchestrator
# -----------------------
def run_historical_truth_guard(df: pd.DataFrame) -> dict:
    daily = compute_daily_rate(df)
    result = evaluate_against_history(daily)

    return {
        "generated_at": datetime.utcnow().isoformat(),
        "history_days": len(daily),
        "evaluation": result,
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

    report = run_historical_truth_guard(df)

    with open(OUT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("🛡️ Historical truth guard report written to:", OUT_PATH)

    verdict = report["evaluation"].get("verdict")
    if verdict == "confirmed_anomaly":
        print("🚨 CONFIRMED ANOMALY | historically abnormal behavior detected")
    elif verdict == "historically_normal":
        print("✅ FALSE ALARM | pattern matches historical behavior")
