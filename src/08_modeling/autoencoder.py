from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler

# -----------------------
# Paths
# -----------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

FEATURE_PATH = PROJECT_ROOT / "data" / "04_features" / "features.parquet"
OUT_DIR = PROJECT_ROOT / "data" / "05_predictions"
OUT_DIR.mkdir(parents=True, exist_ok=True)

OUT_PATH = OUT_DIR / "autoencoder_predictions.parquet"


def run_autoencoder(df: pd.DataFrame) -> pd.DataFrame:
    ts = df["timestamp"]

    feature_cols = [
        c for c in df.columns
        if c not in {"timestamp", "label"}
    ]

    X = df[feature_cols]

    # -----------------------
    # 🔧 FEATURE HYGIENE (KRİTİK)
    # -----------------------
    X = X.replace([np.inf, -np.inf], np.nan)
    X = X.fillna(method="ffill").fillna(method="bfill")
    X = X.astype("float64")

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    autoencoder = MLPRegressor(
        hidden_layer_sizes=(32, 16, 32),
        activation="relu",
        max_iter=200,
        random_state=42,
    )

    autoencoder.fit(X_scaled, X_scaled)

    X_recon = autoencoder.predict(X_scaled)

    reconstruction_error = np.mean(
        (X_scaled - X_recon) ** 2,
        axis=1
    )

    threshold = np.percentile(reconstruction_error, 97)
    anomaly_label = (reconstruction_error > threshold).astype(int)

    return pd.DataFrame({
        "timestamp": ts,
        "reconstruction_error": reconstruction_error,
        "anomaly_label": anomaly_label,
    })


if __name__ == "__main__":
    df = pd.read_parquet(FEATURE_PATH)

    preds = run_autoencoder(df)

    preds.to_parquet(OUT_PATH, index=False)

    print("🧠 Autoencoder predictions written to:", OUT_PATH)
    print("📊 Anomaly ratio:", preds["anomaly_label"].mean().round(4))
