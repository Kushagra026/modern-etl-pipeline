import os
import json
import pandas as pd

# Input and output folders
RAW_FOLDER = "data/raw"
PROCESSED_FOLDER = "data/processed"

# Create processed folder if it doesn't exist
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

# Files to process
files = [
    "products.json",
    "users.json",
    "carts.json"
]

for file_name in files:

    input_path = os.path.join(RAW_FOLDER, file_name)

    with open(input_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    df = pd.DataFrame(data)

    output_file = file_name.replace(".json", ".csv")
    output_path = os.path.join(PROCESSED_FOLDER, output_file)

    df.to_csv(output_path, index=False)

    print(f"Processed {file_name} -> {output_file}")

print("\nProcessing completed.")