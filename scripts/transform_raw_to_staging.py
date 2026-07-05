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


def transform_products(cursor):
    # Clear staging table first
    cursor.execute("DELETE FROM ETL_PIPELINE_DB.STAGING.STG_PRODUCTS")

    insert_products_sql = """
        INSERT INTO ETL_PIPELINE_DB.STAGING.STG_PRODUCTS (
            product_id,
            title,
            price,
            category,
            description,
            image_url,
            rating_rate,
            rating_count,
            loaded_at
        )
        SELECT
            raw_data:id::NUMBER AS product_id,
            raw_data:title::STRING AS title,
            raw_data:price::FLOAT AS price,
            raw_data:category::STRING AS category,
            raw_data:description::STRING AS description,
            raw_data:image::STRING AS image_url,
            raw_data:rating.rate::FLOAT AS rating_rate,
            raw_data:rating.count::NUMBER AS rating_count,
            loaded_at
        FROM ETL_PIPELINE_DB.RAW.PRODUCTS_RAW
    """

    cursor.execute(insert_products_sql)
    print("STG_PRODUCTS loaded successfully.")


def transform_users(cursor):
    # Clear staging table first
    cursor.execute("DELETE FROM ETL_PIPELINE_DB.STAGING.STG_USERS")

    insert_users_sql = """
        INSERT INTO ETL_PIPELINE_DB.STAGING.STG_USERS (
            user_id,
            email,
            username,
            first_name,
            last_name,
            city,
            street,
            street_number,
            zipcode,
            phone,
            loaded_at
        )
        SELECT
            raw_data:id::NUMBER AS user_id,
            raw_data:email::STRING AS email,
            raw_data:username::STRING AS username,
            raw_data:name.firstname::STRING AS first_name,
            raw_data:name.lastname::STRING AS last_name,
            raw_data:address.city::STRING AS city,
            raw_data:address.street::STRING AS street,
            raw_data:address.number::NUMBER AS street_number,
            raw_data:address.zipcode::STRING AS zipcode,
            raw_data:phone::STRING AS phone,
            loaded_at
        FROM ETL_PIPELINE_DB.RAW.USERS_RAW
    """

    cursor.execute(insert_users_sql)
    print("STG_USERS loaded successfully.")


def transform_carts(cursor):
    # Clear staging table first
    cursor.execute("DELETE FROM ETL_PIPELINE_DB.STAGING.STG_CARTS")

    insert_carts_sql = """
        INSERT INTO ETL_PIPELINE_DB.STAGING.STG_CARTS (
            cart_id,
            user_id,
            cart_date,
            product_id,
            quantity,
            loaded_at
        )
        SELECT
            c.raw_data:id::NUMBER AS cart_id,
            c.raw_data:userId::NUMBER AS user_id,
            TO_DATE(c.raw_data:date::STRING) AS cart_date,
            f.value:productId::NUMBER AS product_id,
            f.value:quantity::NUMBER AS quantity,
            c.loaded_at
        FROM ETL_PIPELINE_DB.RAW.CARTS_RAW c,
             LATERAL FLATTEN(input => c.raw_data:products) f
    """

    cursor.execute(insert_carts_sql)
    print("STG_CARTS loaded successfully.")


def transform_raw_to_staging():
    conn = get_snowflake_connection()
    cursor = conn.cursor()

    try:
        transform_products(cursor)
        transform_users(cursor)
        transform_carts(cursor)

        print("RAW to STAGING transformation completed successfully.")

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    transform_raw_to_staging()