from pathlib import Path
import json
from datetime import datetime

# -----------------------
# Paths
# -----------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

REPORT_DIR = (
    PROJECT_ROOT
    / "reports"
    / "09_production_monitoring"
)

ANOMALY_RATE_PATH = REPORT_DIR / "anomaly_rate_report.json"
DRIFT_PATH = REPORT_DIR / "data_drift_report.json"
HISTORICAL_PATH = REPORT_DIR / "historical_truth_guard_report.json"

OUT_PATH = REPORT_DIR / "alerting_decision.json"


# -----------------------
# Helpers
# -----------------------
def load_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing report: {path.name}")
    with open(path, "r") as f:
        return json.load(f)


# -----------------------
# Core logic
# -----------------------
def decide_alert(
    anomaly_rate: dict,
    drift: dict,
    historical: dict,
) -> dict:
    drift_severity = drift["overall_severity"]
    rate_alert = anomaly_rate["rate_shift_analysis"]["alert"]

    # 👇 FIX: historical guard uyum katmanı
    if "confirmed_anomaly" in historical:
        confirmed_anomaly = bool(historical["confirmed_anomaly"])
    elif historical.get("verdict") == "true_anomaly":
        confirmed_anomaly = True
    else:
        confirmed_anomaly = False

    if drift_severity == "critical" and confirmed_anomaly:
        decision = "critical"
        reason = "Critical data drift confirmed by historical patterns"

    elif drift_severity == "critical" and not confirmed_anomaly:
        decision = "suppressed"
        reason = "Drift detected but matches historical behavior"

    elif drift_severity == "warning" and rate_alert:
        decision = "warning"
        reason = "Anomaly rate increase with warning-level drift"

    else:
        decision = "none"
        reason = "No actionable anomaly detected"

    return {
        "generated_at": datetime.utcnow().isoformat(),
        "decision": decision,
        "reason": reason,
        "signals": {
            "drift_severity": drift_severity,
            "rate_alert": bool(rate_alert),
            "confirmed_anomaly": confirmed_anomaly,
        },
    }


# -----------------------
# CLI
# -----------------------
if __name__ == "__main__":
    anomaly_rate = load_json(ANOMALY_RATE_PATH)
    drift = load_json(DRIFT_PATH)
    historical = load_json(HISTORICAL_PATH)

    decision = decide_alert(
        anomaly_rate=anomaly_rate,
        drift=drift,
        historical=historical,
    )

    with open(OUT_PATH, "w") as f:
        json.dump(decision, f, indent=2)

    print("🔔 Alerting decision written to:", OUT_PATH)

    if decision["decision"] == "critical":
        print("🚨 CRITICAL ALERT |", decision["reason"])
    elif decision["decision"] == "warning":
        print("⚠️ WARNING |", decision["reason"])
    elif decision["decision"] == "suppressed":
        print("🛑 ALERT SUPPRESSED |", decision["reason"])
    else:
        print("✅ NO ALERT")
