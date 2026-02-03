from pathlib import Path
import json
from datetime import datetime
import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "01_provenance"
REPORT_DIR = PROJECT_ROOT / "reports" / "01_provenance"
CONFIG_PATH = PROJECT_ROOT / "configs" / "provenance.yaml"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


def evaluate_provenance(profile: dict, lineage: dict, policy: dict) -> dict:
    hard_checks = {}

    hard_checks["timestamp_present"] = (
        "PASS" if profile.get("timestamp_column") else "FAIL"
    )

    hard_checks["entity_present"] = (
        "PASS" if profile.get("entity_count", 0) > 1 else "FAIL"
    )

    hard_checks["measurement_present"] = (
        "PASS"
        if any("float" in t or "int" in t for t in profile["dtypes"].values())
        else "FAIL"
    )

    min_rows_cfg = policy["hard_checks"]["minimum_rows"]
    hard_checks["minimum_rows"] = (
        "PASS" if profile["row_count"] >= min_rows_cfg["threshold"] else "FAIL"
    )

    # 🔥 POLICY-AWARE DECISION LOGIC
    error_fails = []
    warning_fails = []

    for check, status in hard_checks.items():
        if status == "FAIL":
            severity = policy["hard_checks"].get(check, {}).get("severity", "error")
            if severity == "error":
                error_fails.append(check)
            else:
                warning_fails.append(check)

    if error_fails:
        overall_status = "FAIL"
    elif warning_fails:
        overall_status = "PASS_WITH_WARNINGS"
    else:
        overall_status = "PASS"

    return {
        "overall_status": overall_status,
        "hard_checks": hard_checks,
        "error_fails": error_fails,
        "warning_fails": warning_fails,
        "summary": {
            "row_count": profile["row_count"],
            "entity_count": profile.get("entity_count"),
            "estimated_granularity": profile.get("estimated_granularity"),
        },
        "lineage_md5": lineage["file_md5"],
        "generated_at": datetime.utcnow().isoformat(),
    }


if __name__ == "__main__":
    with open(DATA_DIR / "dataset_profile.json") as f:
        profile = json.load(f)

    with open(DATA_DIR / "lineage.json") as f:
        lineage = json.load(f)

    with open(CONFIG_PATH) as f:
        policy = yaml.safe_load(f)

    report = evaluate_provenance(profile, lineage, policy)

    output_path = REPORT_DIR / f"{datetime.utcnow().date()}.json"
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)

    print("Provenance report written to:", output_path)
    print("OVERALL STATUS:", report["overall_status"])
