from pathlib import Path
import hashlib
import json
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "00_raw" / "smart_meter"
OUTPUT_DIR = PROJECT_ROOT / "data" / "01_provenance"


def md5_hash(file_path: Path) -> str:
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def generate_lineage(csv_path: Path) -> dict:
    ingestion_meta = csv_path.parent / "_ingestion_metadata.json"

    lineage = {
        "file_name": csv_path.name,
        "raw_path": str(csv_path),
        "file_md5": md5_hash(csv_path),
        "generated_at": datetime.utcnow().isoformat(),
    }

    if ingestion_meta.exists():
        with open(ingestion_meta) as f:
            lineage["ingestion_metadata"] = json.load(f)

    return lineage


if __name__ == "__main__":
    csv_files = list(RAW_DATA_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError("No CSV files found.")

    lineage = generate_lineage(csv_files[0])

    output_path = OUTPUT_DIR / "lineage.json"
    with open(output_path, "w") as f:
        json.dump(lineage, f, indent=2)

    print("Lineage metadata written to:", output_path)
