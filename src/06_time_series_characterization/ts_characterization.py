from pathlib import Path
import json
from datetime import datetime

import pandas as pd

from .decomposition import run_decomposition
from .seasonality_detection import detect_seasonality
from .stationarity_tests import run_unit_root_tests
from .volatility_regimes import analyze_volatility_regimes

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[2]))

def ensure_json_safe(obj):
    try:
        json.dumps(obj)
        return obj
    except TypeError:
        if isinstance(obj, dict):
            return {k: ensure_json_safe(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [ensure_json_safe(v) for v in obj]
        else:
            return str(obj)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "03_standardized" / "smart_meter_semantic.parquet"
REPORT_DIR = PROJECT_ROOT / "reports" / "06_time_series_characterization"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def characterize_time_series(df: pd.DataFrame) -> dict:
    """
    High-level characterization of the time series.
    This function orchestrates all sub-analyses.
    """

    result = {
        "generated_at": datetime.utcnow().isoformat(),
        "row_count": len(df),
        "time_range": {
            "start": df["timestamp"].min().isoformat(),
            "end": df["timestamp"].max().isoformat(),
        },
    }

    # 1️⃣ Decomposition (trend / seasonality / residual)
    result["decomposition"] = run_decomposition(df)

    # 2️⃣ Seasonality detection
    result["seasonality"] = detect_seasonality(df)

    # 3️⃣ Stationarity tests
    result["stationarity"] = run_unit_root_tests(
    df["consumption_kwh"]
)

    # 4️⃣ Volatility regime analysis
    result["volatility"] = analyze_volatility_regimes(df)

    return result


if __name__ == "__main__":
    # Load standardized data
    df = pd.read_parquet(DATA_PATH)

    # Basic sanity check
    required_cols = {"timestamp", "consumption_kwh"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.sort_values("timestamp")

    # Run characterization
    report = characterize_time_series(df)
    report = ensure_json_safe(report)

    # Persist report
    out_path = REPORT_DIR / f"{datetime.utcnow().date()}.json"
    with open(out_path, "w") as f:
        json.dump(report, f, indent=2)

    print("📈 Time series characterization written to:", out_path)
