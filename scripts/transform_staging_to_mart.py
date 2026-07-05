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


def build_mart_product_sales(cursor):
    cursor.execute("DELETE FROM ETL_PIPELINE_DB.MART.MART_PRODUCT_SALES")

    insert_sql = """
        INSERT INTO ETL_PIPELINE_DB.MART.MART_PRODUCT_SALES (
            product_id,
            title,
            category,
            price,
            total_quantity_sold,
            total_cart_occurrences,
            estimated_revenue,
            mart_loaded_at
        )
        SELECT
            p.product_id,
            p.title,
            p.category,
            p.price,
            COALESCE(SUM(c.quantity), 0) AS total_quantity_sold,
            COUNT(c.product_id) AS total_cart_occurrences,
            COALESCE(SUM(c.quantity * p.price), 0) AS estimated_revenue,
            CURRENT_TIMESTAMP()
        FROM ETL_PIPELINE_DB.STAGING.STG_PRODUCTS p
        LEFT JOIN ETL_PIPELINE_DB.STAGING.STG_CARTS c
            ON p.product_id = c.product_id
        GROUP BY
            p.product_id,
            p.title,
            p.category,
            p.price
    """

    cursor.execute(insert_sql)
    print("MART_PRODUCT_SALES built successfully.")


def build_mart_user_order_summary(cursor):
    cursor.execute("DELETE FROM ETL_PIPELINE_DB.MART.MART_USER_ORDER_SUMMARY")

    insert_sql = """
        INSERT INTO ETL_PIPELINE_DB.MART.MART_USER_ORDER_SUMMARY (
            user_id,
            username,
            email,
            total_items_added,
            distinct_products_bought,
            total_estimated_spend,
            mart_loaded_at
        )
        SELECT
            u.user_id,
            u.username,
            u.email,
            COALESCE(SUM(c.quantity), 0) AS total_items_added,
            COUNT(DISTINCT c.product_id) AS distinct_products_bought,
            COALESCE(SUM(c.quantity * p.price), 0) AS total_estimated_spend,
            CURRENT_TIMESTAMP()
        FROM ETL_PIPELINE_DB.STAGING.STG_USERS u
        LEFT JOIN ETL_PIPELINE_DB.STAGING.STG_CARTS c
            ON u.user_id = c.user_id
        LEFT JOIN ETL_PIPELINE_DB.STAGING.STG_PRODUCTS p
            ON c.product_id = p.product_id
        GROUP BY
            u.user_id,
            u.username,
            u.email
    """

    cursor.execute(insert_sql)
    print("MART_USER_ORDER_SUMMARY built successfully.")


def build_mart_category_performance(cursor):
    cursor.execute("DELETE FROM ETL_PIPELINE_DB.MART.MART_CATEGORY_PERFORMANCE")

    insert_sql = """
        INSERT INTO ETL_PIPELINE_DB.MART.MART_CATEGORY_PERFORMANCE (
            category,
            total_products,
            total_quantity_sold,
            estimated_revenue,
            avg_product_price,
            mart_loaded_at
        )
        SELECT
            p.category,
            COUNT(DISTINCT p.product_id) AS total_products,
            COALESCE(SUM(c.quantity), 0) AS total_quantity_sold,
            COALESCE(SUM(c.quantity * p.price), 0) AS estimated_revenue,
            AVG(p.price) AS avg_product_price,
            CURRENT_TIMESTAMP()
        FROM ETL_PIPELINE_DB.STAGING.STG_PRODUCTS p
        LEFT JOIN ETL_PIPELINE_DB.STAGING.STG_CARTS c
            ON p.product_id = c.product_id
        GROUP BY p.category
    """

    cursor.execute(insert_sql)
    print("MART_CATEGORY_PERFORMANCE built successfully.")


def transform_staging_to_mart():
    conn = get_snowflake_connection()
    cursor = conn.cursor()

    try:
        build_mart_product_sales(cursor)
        build_mart_user_order_summary(cursor)
        build_mart_category_performance(cursor)

        print("STAGING to MART transformation completed successfully.")

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    transform_staging_to_mart()