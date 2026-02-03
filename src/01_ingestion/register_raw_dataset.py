from pathlib import Path
import json
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "00_raw" / "smart_meter"
PROVENANCE_DIR = PROJECT_ROOT / "data" / "01_provenance"
PROVENANCE_DIR.mkdir(parents=True, exist_ok=True)

REGISTRY_PATH = PROVENANCE_DIR / "dataset_registry.json"


def load_registry():
    if REGISTRY_PATH.exists():
        with open(REGISTRY_PATH) as f:
            return json.load(f)
    return []


def register_dataset():
    ingestion_meta_path = RAW_DATA_DIR / "_ingestion_metadata.json"
    if not ingestion_meta_path.exists():
        raise FileNotFoundError("Ingestion metadata not found. Run fetch_kaggle_data.py first.")

    with open(ingestion_meta_path) as f:
        ingestion_meta = json.load(f)

    dataset_id = f"smart_meter__kaggle__{datetime.utcnow().date()}"

    entry = {
        "dataset_id": dataset_id,
        "source": ingestion_meta.get("source"),
        "dataset": ingestion_meta.get("dataset"),
        "registered_at": datetime.utcnow().isoformat(),
        "raw_path": ingestion_meta.get("raw_path"),
        "status": "ACTIVE"
    }

    registry = load_registry()

    # prevent duplicate registration
    if any(d["dataset_id"] == dataset_id for d in registry):
        print("Dataset already registered:", dataset_id)
        return

    registry.append(entry)

    with open(REGISTRY_PATH, "w") as f:
        json.dump(registry, f, indent=2)

    print("Dataset registered:", dataset_id)


if __name__ == "__main__":
    register_dataset()
