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

def test_snowflake_connection():
    private_key_bytes = load_private_key()

    conn = snowflake.connector.connect(
        user=SNOWFLAKE_USER,
        account=SNOWFLAKE_ACCOUNT,
        private_key=private_key_bytes,
        warehouse=SNOWFLAKE_WAREHOUSE,
        database=SNOWFLAKE_DATABASE,
        schema=SNOWFLAKE_SCHEMA
    )

    cursor = conn.cursor()

    try:
        cursor.execute("SELECT CURRENT_VERSION()")
        result = cursor.fetchone()
        print("Connected to Snowflake successfully.")
        print("Snowflake version:", result[0])

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    test_snowflake_connection()