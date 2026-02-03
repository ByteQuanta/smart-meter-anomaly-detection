from pathlib import Path
import yaml
import pandas as pd
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "00_raw"
CONFIG_PATH = PROJECT_ROOT / "src" / "04_data_contracts" / "contract.yaml"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "03_data_contracts" / "monitoring"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = OUTPUT_DIR / "daily_metrics.parquet"


def collect_contract_metrics(df, contract, validation_result):
    ts_col = contract["time_series"]["timestamp_column"]
    value_col = "Electricity_Consumed"

    metrics = {
        "date": datetime.utcnow().date().isoformat(),
        "contract_status": validation_result["status"],
        "violation_count": len(validation_result["violations"]),
        "row_count": len(df),
        "missing_ratio": df.isna().mean().max(),
        "constant_ratio": (df[value_col].diff() == 0).mean(),
        "timestamp_min": df[ts_col].min(),
        "timestamp_max": df[ts_col].max(),
        "recorded_at": datetime.utcnow()
    }

    return pd.DataFrame([metrics])


if __name__ == "__main__":
    # Load contract
    with open(CONFIG_PATH) as f:
        contract = yaml.safe_load(f)

    # Load raw data
    csv_path = next(DATA_PATH.rglob("*.csv"))
    df = pd.read_csv(csv_path)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])

    # Load latest validation result (SAFE)
    validation_dir = PROJECT_ROOT / "reports" / "03_data_contracts" / "validation"
    validation_files = sorted(validation_dir.glob("*.json"))

    if validation_files:
        latest_validation = validation_files[-1]
        validation_result = pd.read_json(
            latest_validation, typ="series"
        ).to_dict()
    else:
        validation_result = {
            "status": "NOT_RUN",
            "violations": []
        }

    # Collect metrics
    metrics_df = collect_contract_metrics(df, contract, validation_result)

    # Append to history
    if OUTPUT_FILE.exists():
        existing = pd.read_parquet(OUTPUT_FILE)
        metrics_df = pd.concat([existing, metrics_df], ignore_index=True)

    metrics_df.to_parquet(OUTPUT_FILE, index=False)

    print("Contract monitoring metrics appended:", OUTPUT_FILE)

