from pathlib import Path
import json
import yaml
from datetime import datetime
import pandas as pd

from .schema_checks import run_schema_checks
from .completeness_checks import run_completeness_checks
from .time_series_checks import run_time_series_checks

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "00_raw"
REPORT_DIR = PROJECT_ROOT / "reports" / "02_quality_audit"
CONFIG_PATH = PROJECT_ROOT / "configs" / "quality_rules.yaml"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


def evaluate_quality(df, rules):
    checks = {}
    error_checks = []
    warning_checks = []

    checks.update(run_schema_checks(df, rules))
    checks.update(run_completeness_checks(df, rules))
    checks.update(run_time_series_checks(df, rules))

    def get_severity(check_name):
        for section in rules.values():
            if not isinstance(section, dict):
                continue
            rule = section.get(check_name)
            if isinstance(rule, dict):
                return rule.get("severity", "error")
        return "error"

    for check, status in checks.items():
        if status == "FAIL":
            severity = get_severity(check)
            if severity == "error":
                error_checks.append(check)
            else:
                warning_checks.append(check)

    if error_checks:
        overall = "FAIL"
    elif warning_checks:
        overall = "PASS_WITH_WARNINGS"
    else:
        overall = "PASS"

    return {
        "overall_status": overall,
        "checks": checks,
        "error_checks": error_checks,
        "warning_checks": warning_checks,
        "generated_at": datetime.utcnow().isoformat()
    }


if __name__ == "__main__":
    # 1️⃣ Load rules
    with open(CONFIG_PATH) as f:
        rules = yaml.safe_load(f)

    # 2️⃣ Load raw data
    csv_path = next(DATA_PATH.rglob("*.csv"))
    df = pd.read_csv(csv_path)

    raw_ts = rules["dataset"]["timestamp_column"]
    raw_val = rules["dataset"]["value_column"]

    df[raw_ts] = pd.to_datetime(df[raw_ts])

    # 🔑 CANONICAL COLUMNS
    df = df.rename(columns={
        raw_ts: "timestamp",
        raw_val: "value"
    })

    # 3️⃣ Run checks
    report = evaluate_quality(df, rules)

    # 4️⃣ Save report
    output_path = REPORT_DIR / f"{datetime.utcnow().date()}.json"
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)

    print("Quality report written to:", output_path)
    print("OVERALL STATUS:", report["overall_status"])




