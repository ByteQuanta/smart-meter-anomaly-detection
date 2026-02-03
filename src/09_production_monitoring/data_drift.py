from pathlib import Path
import json
from datetime import datetime

import pandas as pd
import numpy as np

# -----------------------
# Paths
# -----------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

FEATURE_PATH = (
    PROJECT_ROOT
    / "data"
    / "04_features"
    / "features.parquet"
)

REPORT_DIR = (
    PROJECT_ROOT
    / "reports"
    / "09_production_monitoring"
)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

OUT_PATH = REPORT_DIR / "data_drift_report.json"


# -----------------------
# PSI logic
# -----------------------
def compute_psi(
    ref: pd.Series,
    cur: pd.Series,
    bins: int = 10,
    eps: float = 1e-6,
) -> float:
    """
    Population Stability Index (robust)
    """
    # Drop inf / nan
    ref = ref.replace([np.inf, -np.inf], np.nan).dropna()
    cur = cur.replace([np.inf, -np.inf], np.nan).dropna()

    if ref.nunique() < 2 or cur.nunique() < 2:
        return 0.0

    quantiles = np.linspace(0, 1, bins + 1)
    cut_points = ref.quantile(quantiles).values

    # 🔑 REMOVE DUPLICATES
    cut_points = np.unique(cut_points)

    if len(cut_points) < 3:
        return 0.0

    cut_points[0] = -np.inf
    cut_points[-1] = np.inf

    ref_counts = (
        pd.cut(ref, cut_points, duplicates="drop")
        .value_counts(normalize=True)
        .sort_index()
    )

    cur_counts = (
        pd.cut(cur, cut_points, duplicates="drop")
        .value_counts(normalize=True)
        .sort_index()
    )

    ref_counts += eps
    cur_counts += eps

    psi = np.sum((cur_counts - ref_counts) * np.log(cur_counts / ref_counts))
    return float(psi)


def psi_severity(psi: float) -> str:
    if psi < 0.1:
        return "none"
    elif psi < 0.25:
        return "warning"
    else:
        return "critical"


# -----------------------
# Orchestrator
# -----------------------
def run_data_drift(
    df: pd.DataFrame,
    window_days: int = 14,
) -> dict:
    df = df.sort_values("timestamp")
    df["date"] = df["timestamp"].dt.date

    split_date = df["date"].max() - pd.Timedelta(days=window_days)

    ref_df = df[df["date"] < split_date]
    cur_df = df[df["date"] >= split_date]

    feature_cols = [
        c for c in df.columns
        if c not in {"timestamp", "label", "date"}
    ]

    drift_results = []

    for col in feature_cols:
        ref = ref_df[col].dropna()
        cur = cur_df[col].dropna()

        if ref.empty or cur.empty:
            continue

        psi = compute_psi(ref, cur)
        severity = psi_severity(psi)

        drift_results.append({
            "feature": col,
            "psi": round(psi, 4),
            "severity": severity,
        })

    overall_severity = (
        "critical"
        if any(r["severity"] == "critical" for r in drift_results)
        else "warning"
        if any(r["severity"] == "warning" for r in drift_results)
        else "none"
    )

    return {
        "generated_at": datetime.utcnow().isoformat(),
        "reference_window_days": int(
            (df["date"].max() - split_date).days
        ),
        "current_window_days": int(window_days),
        "feature_count": len(drift_results),
        "overall_severity": overall_severity,
        "feature_drift": drift_results,
    }


# -----------------------
# CLI
# -----------------------
if __name__ == "__main__":
    df = pd.read_parquet(FEATURE_PATH)

    if "timestamp" not in df.columns:
        raise ValueError("Missing required column: timestamp")

    report = run_data_drift(df)

    with open(OUT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("📊 Data drift report written to:", OUT_PATH)

    if report["overall_severity"] != "none":
        print(
            f"🚨 DATA DRIFT ALERT | "
            f"severity={report['overall_severity']} | "
            f"features={report['feature_count']}"
        )

