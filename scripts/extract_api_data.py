import json
from pathlib import Path

import requests
from config.api_config import API_ENDPOINTS

RAW_DATA_DIR = Path("data/raw")

def extract_api_data():
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    for dataset_name, url in API_ENDPOINTS.items():
        print(f"Downloading {dataset_name}...")

        response = requests.get(url)
        response.raise_for_status()

        data = response.json()

        file_path = RAW_DATA_DIR / f"{dataset_name}.json"

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        print(f"Saved {dataset_name} to {file_path}")

if __name__ == "__main__":
    extract_api_data()