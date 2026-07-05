from scripts.extract_api_data import extract_api_data
from scripts.upload_to_minio import upload_files_to_minio

def run_ingestion_pipeline():
    print("Starting raw data ingestion pipeline...\n")

    extract_api_data()
    print("\nExtraction completed.\n")

    upload_files_to_minio()
    print("\nUpload to MinIO completed.\n")

    print("Raw data ingestion pipeline finished successfully.")

if __name__ == "__main__":
    run_ingestion_pipeline()