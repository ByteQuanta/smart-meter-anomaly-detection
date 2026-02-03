from pathlib import Path
import pandas as pd
from sklearn.ensemble import IsolationForest
from datetime import datetime

# -----------------------
# Paths
# -----------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

FEATURE_PATH = PROJECT_ROOT / "data" / "04_features" / "features.parquet"
OUT_DIR = PROJECT_ROOT / "data" / "05_predictions"
OUT_DIR.mkdir(parents=True, exist_ok=True)

OUT_PATH = OUT_DIR / "isolation_forest_predictions.parquet"


# -----------------------
# Main logic
# -----------------------
def run_isolation_forest(df: pd.DataFrame) -> pd.DataFrame:
    """
    Trains Isolation Forest and returns anomaly scores + labels.
    """

    # Timestamp ayrı tutulur
    ts = df["timestamp"]

    # Model inputu: timestamp ve label dışındaki her şey
    feature_cols = [
        c for c in df.columns
        if c not in {"timestamp", "label"}
    ]

    X = df[feature_cols]

    model = IsolationForest(
        n_estimators=300,
        max_samples="auto",
        contamination="auto",
        random_state=42,
        n_jobs=-1,
    )

    model.fit(X)

    # sklearn: -1 = anomaly, 1 = normal
    raw_pred = model.predict(X)
    anomaly_label = (raw_pred == -1).astype(int)

    # score_samples: higher = more normal
    anomaly_score = -model.score_samples(X)

    result = pd.DataFrame({
        "timestamp": ts,
        "anomaly_score": anomaly_score,
        "anomaly_label": anomaly_label,
    })

    return result


# -----------------------
# Entry point
# -----------------------
if __name__ == "__main__":
    df = pd.read_parquet(FEATURE_PATH)

    required_cols = {"timestamp"}
    if not required_cols.issubset(df.columns):
        raise ValueError(f"Missing required columns: {required_cols}")

    df = df.sort_values("timestamp")

    preds = run_isolation_forest(df)

    preds.to_parquet(OUT_PATH, index=False)

    print("🚨 Isolation Forest predictions written to:", OUT_PATH)
    print("📊 Anomaly ratio:", preds["anomaly_label"].mean().round(4))
