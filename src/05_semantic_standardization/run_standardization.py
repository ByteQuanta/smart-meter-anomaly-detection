from pathlib import Path
import pandas as pd

from .semantic_mapper import apply_semantic_mapping
from .unit_normalization import normalize_units
from .timezone_alignment import align_timezone

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data" / "00_raw"
OUT_DIR = PROJECT_ROOT / "data" / "03_standardized"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    csv_path = next(RAW_DIR.rglob("*.csv"))
    df = pd.read_csv(csv_path)

    # 1️⃣ Semantic column mapping
    df = apply_semantic_mapping(df)

    # 2️⃣ Timestamp normalization
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = align_timezone(df, "UTC")

    # 3️⃣ Unit normalization
    df = normalize_units(df)

    out_path = OUT_DIR / "smart_meter_semantic.parquet"
    df.to_parquet(out_path, index=False)

    print("✅ Semantic standardized data written to:", out_path)
    print("📊 Columns:", df.columns.tolist())


if __name__ == "__main__":
    main()

