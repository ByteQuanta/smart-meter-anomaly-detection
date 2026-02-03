import pandas as pd
from pathlib import Path
import json
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "00_raw" / "smart_meter"
OUTPUT_DIR = PROJECT_ROOT / "data" / "01_provenance"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def estimate_granularity(ts: pd.Series):
    deltas = ts.sort_values().diff().dropna()
    if deltas.empty:
        return None
    most_common = Counter(deltas).most_common(1)[0][0]
    return str(most_common)


def generate_dataset_profile(csv_path: Path) -> dict:
    df = pd.read_csv(csv_path)

    # timestamp heuristic
    timestamp_col = next((c for c in df.columns if "time" in c.lower()), None)
    if timestamp_col:
        df[timestamp_col] = pd.to_datetime(df[timestamp_col], errors="coerce")

    # entity heuristic
    entity_col = next(
        (c for c in df.columns if "meter" in c.lower() or "id" in c.lower()),
        None,
    )

    profile = {
        "file_name": csv_path.name,
        "row_count": len(df),
        "columns": list(df.columns),
        "dtypes": {c: str(df[c].dtype) for c in df.columns},
        "timestamp_column": timestamp_col,
        "entity_column": entity_col,
    }

    if timestamp_col:
        profile["time_range"] = {
            "start": str(df[timestamp_col].min()),
            "end": str(df[timestamp_col].max()),
        }
        profile["estimated_granularity"] = estimate_granularity(df[timestamp_col])

    if entity_col:
        profile["entity_count"] = df[entity_col].nunique()

    return profile


if __name__ == "__main__":
    csv_files = list(RAW_DATA_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError("No CSV files found in raw data directory.")

    profile = generate_dataset_profile(csv_files[0])

    output_path = OUTPUT_DIR / "dataset_profile.json"
    with open(output_path, "w") as f:
        json.dump(profile, f, indent=2)

    print("Dataset profile written to:", output_path)

