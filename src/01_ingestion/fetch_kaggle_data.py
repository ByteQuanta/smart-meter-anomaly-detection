import kagglehub
import shutil
from pathlib import Path
from datetime import datetime
import json

# Download latest version
download_path = kagglehub.dataset_download(
    "ziya07/smart-meter-electricity-consumption-dataset"
)

print("Downloaded to:", download_path)

# Project root assumption
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "00_raw" / "smart_meter"

RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Copy files into data/00_raw
for item in Path(download_path).iterdir():
    target = RAW_DATA_DIR / item.name
    if item.is_dir():
        shutil.copytree(item, target, dirs_exist_ok=True)
    else:
        shutil.copy2(item, target)

print(f"Raw data copied to: {RAW_DATA_DIR}")

# Write ingestion metadata
metadata = {
    "source": "kaggle",
    "dataset": "ziya07/smart-meter-electricity-consumption-dataset",
    "download_timestamp": datetime.utcnow().isoformat(),
    "raw_path": str(RAW_DATA_DIR)
}

meta_file = RAW_DATA_DIR / "_ingestion_metadata.json"
with open(meta_file, "w") as f:
    json.dump(metadata, f, indent=2)

print("Ingestion metadata written.")
