import json
from pathlib import Path

import snowflake.connector
from cryptography.hazmat.primitives import serialization

from config.snowflake_config import (
    SNOWFLAKE_USER,
    SNOWFLAKE_ACCOUNT,
    SNOWFLAKE_WAREHOUSE,
    SNOWFLAKE_DATABASE,
    SNOWFLAKE_SCHEMA,
    SNOWFLAKE_PRIVATE_KEY_PATH
)

RAW_DATA_DIR = Path("data/raw")

FILE_TABLE_MAPPING = {
    "products.json": "ETL_PIPELINE_DB.RAW.PRODUCTS_RAW",
    "users.json": "ETL_PIPELINE_DB.RAW.USERS_RAW",
    "carts.json": "ETL_PIPELINE_DB.RAW.CARTS_RAW"
}


def load_private_key():
    private_key_path = Path(SNOWFLAKE_PRIVATE_KEY_PATH)

    with open(private_key_path, "rb") as key_file:
        p_key = serialization.load_pem_private_key(
            key_file.read(),
            password=None
        )

    private_key_bytes = p_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    return private_key_bytes


def get_snowflake_connection():
    private_key_bytes = load_private_key()

    conn = snowflake.connector.connect(
        user=SNOWFLAKE_USER,
        account=SNOWFLAKE_ACCOUNT,
        private_key=private_key_bytes,
        warehouse=SNOWFLAKE_WAREHOUSE,
        database=SNOWFLAKE_DATABASE,
        schema=SNOWFLAKE_SCHEMA,
        role="ETL_ROLE"
    )

    return conn


def clear_raw_tables(cursor):
    print("Clearing RAW tables before reload...")

    cursor.execute("DELETE FROM ETL_PIPELINE_DB.RAW.PRODUCTS_RAW")
    cursor.execute("DELETE FROM ETL_PIPELINE_DB.RAW.USERS_RAW")
    cursor.execute("DELETE FROM ETL_PIPELINE_DB.RAW.CARTS_RAW")

    print("RAW tables cleared.")


def load_file_to_table(conn, file_name, table_name):
    file_path = RAW_DATA_DIR / file_name

    if not file_path.exists():
        print(f"File not found: {file_path}")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        records = json.load(f)

    if not isinstance(records, list):
        print(f"Expected a list of records in {file_name}, but got something else.")
        return

    cursor = conn.cursor()

    insert_query = f"""
        INSERT INTO {table_name} (source_file, raw_data)
        SELECT %s, PARSE_JSON(%s)
    """

    inserted_count = 0

    try:
        for record in records:
            record_json = json.dumps(record)
            cursor.execute(insert_query, (file_name, record_json))
            inserted_count += 1

        print(f"Loaded {inserted_count} records into {table_name}")

    finally:
        cursor.close()


def load_all_raw_data_to_snowflake():
    conn = get_snowflake_connection()
    cursor = conn.cursor()

    try:
        clear_raw_tables(cursor)

        for file_name, table_name in FILE_TABLE_MAPPING.items():
            print(f"Loading {file_name} into {table_name}...")
            load_file_to_table(conn, file_name, table_name)

        print("Raw data load to Snowflake completed successfully.")

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    load_all_raw_data_to_snowflake()