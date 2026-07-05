from minio import Minio
from minio.error import S3Error
from config.minio_config import (
    MINIO_ENDPOINT,
    MINIO_ACCESS_KEY,
    MINIO_SECRET_KEY,
    MINIO_BUCKET
)

def upload_files_to_minio():
    client = Minio(
        MINIO_ENDPOINT,
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=False
    )

    files_to_upload = {
        "products": "data/raw/products.json",
        "users": "data/raw/users.json",
        "carts": "data/raw/carts.json"
    }

    for dataset_name, file_path in files_to_upload.items():
        object_name = f"{dataset_name}/{dataset_name}.json"

        try:
            client.fput_object(
                bucket_name=MINIO_BUCKET,
                object_name=object_name,
                file_path=file_path
            )
            print(f"Uploaded {file_path} -> {MINIO_BUCKET}/{object_name}")

        except S3Error as err:
            print(f"Failed to upload {file_path}: {err}")

if __name__ == "__main__":
    upload_files_to_minio()