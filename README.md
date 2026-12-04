# SkyPoints — Data Engineering Pipeline

## Project Overview

SkyPoints is an airline loyalty program data engineering solution developed as part of the Incubyte Data Craftsperson Technical Assessment.

The project implements an ETL pipeline to process heterogeneous member profile data from multiple countries and semi-structured mileage redemption transactions.

The solution uses Python for data processing and Snowflake on Microsoft Azure for data storage, transformation and analytics.

## Business Requirements

- Ingest member data from India, USA and Australia.
- Standardize heterogeneous source schemas.
- Clean and validate incoming records.
- Calculate member age from date of birth.
- Identify stale members based on the 90-day flight inactivity rule.
- Distribute members into country-specific target tables.
- Demonstrate Latest Record Wins for country migration.
- Flatten nested JSON redemption transactions.
- Maintain rejected records for auditing.
- Design a scalable architecture for billions of daily records.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | ETL development |
| Pandas | Data transformation and cleaning |
| Snowflake | Cloud data warehouse |
| Microsoft Azure | Snowflake cloud platform |
| SQL | Data transformation and target loading |
| Pytest | Automated unit testing |
| Git | Version control |
| VS Code | Development environment |

## Architecture

```mermaid
flowchart TD
    A[Country Member Files] --> B[Python Ingestion]
    B --> C[Snowflake RAW Layer]
    C --> D[Schema Standardization]
    D --> E[Data Cleaning]
    E --> F[Age and Stale Member Enrichment]
    F --> G[Data Validation]
    G -->|Valid| H[Staging Members]
    G -->|Invalid| I[Rejected Members]
    H --> J[Member Current]
    J --> K[Table India]
    J --> L[Table USA]
    J --> M[Table Australia]
    N[Redemption JSON Feed] --> O[Raw Redemptions]
    O --> P[Lateral Flatten]
    P --> Q[Redemption Transactions]
```

## Project Structure

```text
skypoints-data-engineering/
├── data/
│   ├── raw/
│   ├── processed/
│   └── rejected/
├── docs/
│   └── production_architecture.md
├── sql/
│   ├── 01_setup_database.sql
│   ├── 02_create_tables.sql
│   ├── 03_load_target.sql
│   ├── 04_test_country_migration.sql
│   └── 05_flatten_redemptions.sql
├── src/
│   ├── ingestion.py
│   ├── transformation.py
│   ├── cleaning.py
│   ├── enrichment.py
│   ├── validation.py
│   ├── distribution.py
│   ├── snowflake_connection.py
│   ├── load_raw.py
│   ├── load_staging.py
│   └── load_redemptions.py
├── tests/
│   ├── test_cleaning.py
│   ├── test_enrichment.py
│   ├── test_validation.py
│   └── test_distribution.py
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## Database Design

The Snowflake database contains three logical layers.

### RAW Layer

- RAW_MEMBERS
- RAW_REDEMPTIONS

Stores original source records and ingestion metadata.

### STAGING Layer

- STG_MEMBERS
- REJECTED_MEMBERS

Stores cleaned, enriched and validated member records along with rejected records and validation errors.

### TARGET Layer

- MEMBER_CURRENT
- TABLE_INDIA
- TABLE_USA
- TABLE_AUSTRALIA
- REDEMPTION_TRANSACTIONS

Stores current member profiles, country-specific member data and flattened redemption transactions.

## Data Quality Rules

The implemented validation includes:

- Mandatory member ID validation.
- Mandatory member name validation.
- Mandatory enrollment date validation.
- Invalid date detection.
- Future date detection.
- Country validation.
- Duplicate country and member ID detection.
- Flight date before enrollment validation.
- Enrollment date before birth validation.

Rejected records are retained for auditing and troubleshooting.

The assessment identifies member name as a key column. Duplicate names across countries require identity reconciliation before they can safely be treated as the same member.

## Derived Columns

### Age

Age is calculated from the member's date of birth and a configurable reference date, accounting for whether the member's birthday has occurred.

### Stale Member

A member is classified as stale when the number of days since the last flight exceeds 90 days.

- 89 days: False
- 90 days: False
- 91 days: True
- Missing flight date: Unknown

## Latest Record Wins

The migration demonstration uses a global member identifier and update timestamp to determine the latest member record.

Snowflake MERGE updates the current member profile, while country-specific synchronization removes the outdated country record and inserts the latest record into the destination country table.

The supplied member dataset does not provide reliable global identifiers or source update timestamps. Country-specific composite keys are therefore used provisionally for the sample data.

Cross-country migration is demonstrated separately using synthetic records and temporary Snowflake tables.

## JSON Processing

Redemption JSON data is stored using Snowflake's VARIANT data type.

LATERAL FLATTEN converts nested redemption arrays into individual transaction rows.

SQL MERGE supports sequential reruns without creating duplicate transaction IDs.

A LEFT JOIN with a verified member identity mapping can enrich redemption transactions with member profile information.

Unmatched transactions are retained for reconciliation.

## Installation and Setup

### Prerequisites

- Python 3.10 or compatible version
- Git
- Snowflake account
- Access to the supplied assessment datasets

### Create a Virtual Environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Configure Snowflake

Create a local `.env` file containing the following configuration:

```env
SNOWFLAKE_ACCOUNT=your_account_identifier
SNOWFLAKE_USER=your_username
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_ROLE=SYSADMIN
SNOWFLAKE_WAREHOUSE=SKYPOINTS_WH
SNOWFLAKE_DATABASE=SKYPOINTS_DB
SNOWFLAKE_SCHEMA=RAW
SNOWFLAKE_AUTHENTICATOR=username_password_mfa
```

The `.env` file must never be committed to version control.

### Prepare Source Data

Place the required member files and redemption JSON file inside `data/raw/`.

The current ingestion implementation expects:

- IND.xlsx
- USA.xlsx
- AUS.xlsx
- redemptions.json

Source files are excluded from version control.

## Pipeline Execution

### Step 1: Database Setup

Execute the following SQL files in Snowflake:

```text
sql/01_setup_database.sql
sql/02_create_tables.sql
```

### Step 2: Test Snowflake Connectivity

```powershell
python src/snowflake_connection.py
```

### Step 3: Load Raw Member Data

```powershell
python src/load_raw.py
```

### Step 4: Load Staging Data

```powershell
python src/load_staging.py
```

### Step 5: Load Target Tables

Execute in Snowflake:

```text
sql/03_load_target.sql
```

### Step 6: Test Country Migration

Execute in the same Snowflake session:

```text
sql/04_test_country_migration.sql
```

### Step 7: Load Redemption JSON

```powershell
python src/load_redemptions.py
```

Execute in Snowflake:

```text
sql/05_flatten_redemptions.sql
```

## Automated Testing

Execute:

```powershell
python -m pytest -v
```

### Verified Test Results

| Module | Passed Tests |
|---|---:|
| Data Cleaning | 6 |
| Data Enrichment | 6 |
| Data Validation | 8 |
| Country Distribution | 4 |
| Total | 24 |

All 24 Python unit tests passed in the local development environment.

## Expected Sample Data Results

| Table | Expected Records |
|---|---:|
| RAW_MEMBERS | 9 |
| STG_MEMBERS | 8 |
| REJECTED_MEMBERS | 1 |
| MEMBER_CURRENT | 8 |
| TABLE_INDIA | 3 |
| TABLE_USA | 3 |
| TABLE_AUSTRALIA | 2 |
| RAW_REDEMPTIONS | 1 |
| REDEMPTION_TRANSACTIONS | 2 |

The sample contains an invalid enrollment date that is captured by the rejection process.

## Production Scalability

The proposed production architecture includes:

- Azure Data Lake Storage Gen2.
- Azure Data Factory orchestration.
- Snowpipe and COPY INTO bulk ingestion.
- Snowflake Streams and Tasks.
- Incremental SQL transformations.
- Batch auditing and recovery.
- Centralized monitoring.
- Azure Key Vault.
- Distributed processing and workload-based warehouse sizing.

Detailed architecture documentation is available in [Production Architecture](docs/production_architecture.md).

These additional production services are proposed rather than deployed.

## Engineering Decisions and Limitations

- Original source records are retained for traceability.
- Batch identifiers support sequential reruns.
- Database transactions prevent partial staging updates.
- The sample implementation uses Pandas and individual inserts; production processing would use bulk ingestion and distributed SQL.
- Country target tables currently use full refreshes.
- Global member identity and source update timestamps require an upstream data contract.
- Member-name uniqueness conflicts require reconciliation.
- JSON transaction rejection auditing and concurrent execution controls require further implementation.
- Production throughput and Snowflake integration testing remain to be validated.

## AI-Assisted Development

ChatGPT was used to assist with architecture design, implementation, SQL development, debugging, automated test design and documentation.

The implementation was executed incrementally in the local development environment, with Git commits recording the evolution of the solution.

## Conclusion

This project demonstrates an end-to-end sample-scale data engineering pipeline covering ingestion, transformation, data quality, cloud data warehousing, country-specific distribution and semi-structured JSON processing.

The proposed production architecture describes how the solution can evolve into a scalable and reliable enterprise data platform.