Modern ETL Pipeline with Airflow, MinIO, and Snowflake
Overview

This project is an end-to-end ETL (Extract, Transform, Load) pipeline built using Apache Airflow, MinIO, and Snowflake. It ingests e-commerce data from the Fake Store API, stores raw JSON files in object storage, loads them into Snowflake raw tables, transforms them into structured staging tables, and finally builds analytics-ready mart tables for reporting and downstream analysis.

The pipeline is fully orchestrated through Airflow, containerized with Docker, and follows a layered warehouse design:

Source API → Raw JSON → MinIO → Snowflake RAW → Snowflake STAGING → Snowflake MART
Project Goals

The goal of this project was to build a realistic modern data pipeline that demonstrates:

API-based data ingestion
object storage as a raw data landing layer
Snowflake-based warehousing
layered transformations using RAW, STAGING, and MART schemas
orchestration using Apache Airflow
reproducible local execution using Docker Compose
Architecture
High-Level Flow
Fake Store API
   ↓
Extract raw JSON files locally
   ↓
Upload raw files to MinIO
   ↓
Load raw JSON into Snowflake RAW tables
   ↓
Transform RAW data into structured STAGING tables
   ↓
Transform STAGING data into analytics-ready MART tables
Tech Stack
Orchestration
Apache Airflow
Object Storage
MinIO
Data Warehouse
Snowflake
Language
Python
Containerization
Docker
Docker Compose
Libraries / Connectors
snowflake-connector-python
cryptography
requests
minio
Project Structure
modern-etl-pipeline/
│
├── airflow/
│   └── dags/
│       └── etl_ingestion_dag.py
│
├── config/
│   └── snowflake_config.py
│
├── data/
│   └── raw/
│       ├── products.json
│       ├── users.json
│       └── carts.json
│
├── keys/
│   ├── snowflake_rsa_key.p8
│   └── snowflake_rsa_key.pub
│
├── scripts/
│   ├── extract_api_data.py
│   ├── upload_to_minio.py
│   ├── run_ingestion.py
│   ├── load_raw_to_snowflake.py
│   ├── transform_raw_to_staging.py
│   ├── transform_staging_to_mart.py
│   ├── generate_snowflake_keys.py
│   └── test_snowflake_connection.py
│
├── minio_data/
├── Dockerfile.airflow
├── docker-compose.yml
└── README.md
Data Pipeline Layers
1. RAW Layer

The RAW layer stores the original JSON payloads from the API in Snowflake with minimal processing.

RAW tables
RAW.PRODUCTS_RAW
RAW.USERS_RAW
RAW.CARTS_RAW

Each table stores:

source file name
raw JSON payload
load timestamp

This layer acts as the warehouse landing zone and preserves the original structure of the source data.

2. STAGING Layer

The STAGING layer converts nested raw JSON into relational, analysis-friendly tables.

STAGING tables
STAGING.STG_PRODUCTS
STAGING.STG_USERS
STAGING.STG_CARTS
Examples of transformations
extracting product attributes like title, category, price, and rating
flattening nested cart product arrays into individual cart line items
extracting user details like name, email, address, and phone
standardizing types for IDs, prices, and dates
3. MART Layer

The MART layer contains aggregated business-facing analytics tables built from the staging layer.

MART tables
MART_PRODUCT_SALES

Product-level sales and demand metrics:

product ID
product title
category
price
total quantity sold
number of cart occurrences
estimated revenue
MART_USER_ORDER_SUMMARY

User-level order behavior summary:

user ID
username
email
total items added to carts
distinct products bought
estimated spend
MART_CATEGORY_PERFORMANCE

Category-level performance summary:

category
total products
total quantity sold
estimated revenue
average product price
Airflow DAG

The full pipeline is orchestrated through a single DAG:

DAG name

etl_ingestion_pipeline

Task flow
run_raw_ingestion
    ↓
load_raw_to_snowflake
    ↓
transform_raw_to_staging
    ↓
transform_staging_to_mart
Task descriptions
1. run_raw_ingestion
calls the Fake Store API
saves JSON files locally
uploads them to MinIO
2. load_raw_to_snowflake
connects to Snowflake
clears RAW tables
loads JSON records into Snowflake RAW tables
3. transform_raw_to_staging
transforms raw JSON into structured STAGING tables
4. transform_staging_to_mart
builds analytics-ready MART tables from STAGING
Pipeline Features
1. End-to-end orchestration

The complete ETL flow can be triggered from Airflow in a single run.

2. Layered warehouse design

The project follows a common warehouse modeling approach:

RAW for ingestion and retention
STAGING for cleaned structured data
MART for analytics consumption
3. Idempotent reload behavior

The RAW and STAGING loads are designed to clear existing table data before reloading, making repeated DAG runs predictable and avoiding duplicate records during development/testing.

4. Snowflake key-pair authentication

Snowflake access is configured using RSA key-pair authentication for the ETL service user instead of username/password authentication.

5. Dockerized local environment

Airflow, Postgres metadata DB, and MinIO run locally via Docker Compose for reproducibility.

Setup Instructions
1. Clone the repository
git clone <your-repo-url>
cd modern-etl-pipeline
2. Create and activate a virtual environment (optional for local script testing)
Windows PowerShell
python -m venv .venv
.venv\Scripts\Activate.ps1
Install local dependencies
pip install requests minio snowflake-connector-python cryptography
3. Configure Snowflake

Create the following in Snowflake:

Warehouse
ETL_WH
Database
ETL_PIPELINE_DB
Schemas
RAW
STAGING
MART
Service Role / User

Create an ETL role and service user with access to:

warehouse usage
database usage
schema usage
SELECT / INSERT / DELETE on RAW, STAGING, and MART tables as needed
4. Configure Snowflake key-pair authentication

Generate an RSA private/public key pair and place them in the keys/ folder.

Example files:

keys/snowflake_rsa_key.p8
keys/snowflake_rsa_key.pub

Then assign the public key to your Snowflake ETL user.

5. Update Snowflake config

Edit:

config/snowflake_config.py

and set:

account identifier
warehouse
database
schema
service username
private key path
6. Start the Docker services
docker compose up -d --build

This starts:

Airflow webserver
Airflow scheduler
Airflow metadata Postgres
MinIO
7. Open Airflow

Airflow UI:

http://localhost:8080

Default credentials (if configured that way in compose):

username: admin
password: admin
Running the Pipeline
Option 1 — Run through Airflow

Open Airflow UI and trigger:

etl_ingestion_pipeline

This runs the complete ETL workflow from ingestion to MART generation.

Option 2 — Run scripts manually

You can also run each step independently from the project root:

Ingestion
python -m scripts.run_ingestion
Load RAW to Snowflake
python -m scripts.load_raw_to_snowflake
Transform RAW to STAGING
python -m scripts.transform_raw_to_staging
Transform STAGING to MART
python -m scripts.transform_staging_to_mart
Example Analytics Questions Answered by the MART Layer

Using the MART tables, this pipeline can answer questions such as:

Product analytics
Which products appear most frequently in carts?
Which products generate the highest estimated revenue?
Which categories are most popular?
User analytics
Which users have the highest estimated spend?
How many distinct products has each user bought?
How many items has each user added to carts?
Category analytics
Which category generates the most revenue?
Which category has the highest quantity sold?
What is the average product price by category?
Example Validation Queries
RAW counts
SELECT COUNT(*) FROM ETL_PIPELINE_DB.RAW.PRODUCTS_RAW;
SELECT COUNT(*) FROM ETL_PIPELINE_DB.RAW.USERS_RAW;
SELECT COUNT(*) FROM ETL_PIPELINE_DB.RAW.CARTS_RAW;
STAGING counts
SELECT COUNT(*) FROM ETL_PIPELINE_DB.STAGING.STG_PRODUCTS;
SELECT COUNT(*) FROM ETL_PIPELINE_DB.STAGING.STG_USERS;
SELECT COUNT(*) FROM ETL_PIPELINE_DB.STAGING.STG_CARTS;
MART counts
SELECT COUNT(*) FROM ETL_PIPELINE_DB.MART.MART_PRODUCT_SALES;
SELECT COUNT(*) FROM ETL_PIPELINE_DB.MART.MART_USER_ORDER_SUMMARY;
SELECT COUNT(*) FROM ETL_PIPELINE_DB.MART.MART_CATEGORY_PERFORMANCE;
Challenges Solved During the Build

This project involved solving several real implementation issues commonly encountered in data engineering workflows, including:

Docker/Airflow service setup and container dependency issues
Airflow DAG import and task dependency problems
MinIO connectivity inside Docker containers
Snowflake key-pair authentication setup
role-based grants for RAW, STAGING, and MART layers
path resolution issues between local development and containerized Airflow execution
idempotent reload logic to avoid duplicate development loads
Possible Future Improvements

There are several ways this pipeline can be extended further:

1. Incremental loading

Instead of clearing and reloading entire tables, implement incremental loads using timestamps, merge logic, or change detection.

2. Data quality checks

Add validation tasks in Airflow for:

null checks
duplicate checks
row count thresholds
schema validation
3. BI / dashboard integration

Connect the MART layer to Power BI, Tableau, or Streamlit dashboards.

4. Better observability

Add logging, alerting, and monitoring around DAG runs and load failures.

5. Environment variable / secret management

Move sensitive Snowflake and MinIO configuration into environment variables or a secrets manager.

6. Unit tests / integration tests

Add tests for transformation logic and DAG task behavior.

Key Learnings

Through this project, I gained hands-on experience with:

building orchestrated ETL pipelines using Airflow
designing warehouse layers (RAW, STAGING, MART)
working with Snowflake as a cloud data warehouse
integrating object storage into ingestion workflows
containerizing data engineering tools with Docker
handling access control, authentication, and orchestration issues in a real pipeline setup
Author

Kushagra Kesharwani
B.Tech CSE | Data Engineering / Backend / ETL Projects