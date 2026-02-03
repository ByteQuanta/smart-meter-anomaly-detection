# src/07_feature_store/feature_registry.py

from pathlib import Path
import pandas as pd

from .base_features import build_base_features
from .rolling_features import build_rolling_features
from .seasonal_features import build_seasonal_features


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "03_standardized" / "smart_meter_semantic.parquet"
OUT_PATH = PROJECT_ROOT / "data" / "04_features" / "features.parquet"
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)


def build_feature_store() -> pd.DataFrame:
    df = pd.read_parquet(DATA_PATH)
    df = df.sort_values("timestamp")

    df = build_base_features(df)
    df = build_rolling_features(df)
    df = build_seasonal_features(df)

    return df


if __name__ == "__main__":
    features = build_feature_store()
    features.to_parquet(OUT_PATH, index=False)

    print("🧠 Feature store written to:", OUT_PATH)
    print("📊 Feature count:", features.shape[1])
