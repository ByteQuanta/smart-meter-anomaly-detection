from pathlib import Path
import yaml
import json
import pandas as pd
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "00_raw"
REPORT_DIR = PROJECT_ROOT / "reports" / "03_data_contracts" / "validation"
CONFIG_PATH = PROJECT_ROOT / "src" / "04_data_contracts" / "contract.yaml"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


def validate_contract(df, contract):
    violations = []

    # 1️⃣ Schema
    for col, rules in contract["schema"]["columns"].items():
        if rules.get("required", False) and col not in df.columns:
            violations.append(f"Missing required column: {col}")

        if col in df.columns:
            if rules["type"] == "numeric" and not pd.api.types.is_numeric_dtype(df[col]):
                violations.append(f"Column {col} must be numeric")

            if rules["type"] == "datetime" and not pd.api.types.is_datetime64_any_dtype(df[col]):
                violations.append(f"Column {col} must be datetime")

            if "min" in rules and (df[col] < rules["min"]).any():
                violations.append(f"Column {col} has values below {rules['min']}")

            if "allowed_values" in rules:
                invalid = ~df[col].isin(rules["allowed_values"])
                if invalid.any():
                    violations.append(f"Column {col} has invalid categorical values")

    # 2️⃣ Time series guarantees
    ts_col = contract["time_series"]["timestamp_column"]
    df = df.sort_values(ts_col)

    if not df[ts_col].is_monotonic_increasing:
        violations.append("Timestamp is not monotonic")

    # 3️⃣ Quality guards
    missing_ratio = df.isna().mean().max()
    if missing_ratio > contract["quality_guards"]["max_missing_ratio"]:
        violations.append("Missing ratio exceeded contract")

    constant_ratio = (df["Electricity_Consumed"].diff() == 0).mean()
    if constant_ratio > contract["quality_guards"]["max_constant_ratio"]:
        violations.append("Constant series ratio exceeded")

    status = "PASS" if not violations else "FAIL"

    return {
        "status": status,
        "violations": violations,
        "checked_at": datetime.utcnow().isoformat()
    }


if __name__ == "__main__":
    csv_path = next(DATA_PATH.rglob("*.csv"))
    df = pd.read_csv(csv_path)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])

    with open(CONFIG_PATH) as f:
        contract = yaml.safe_load(f)

    report = validate_contract(df, contract)

    output_path = REPORT_DIR / f"{datetime.utcnow().date()}.json"
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)

    print("CONTRACT STATUS:", report["status"])
