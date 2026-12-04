# SkyPoints — Production Architecture

## 1. Objective

Design a scalable and reliable data engineering pipeline capable of processing billions of member profile and redemption transaction records daily.

## 2. Technology Stack

- Azure Data Lake Storage Gen2
- Azure Data Factory
- Snowflake
- Snowpipe
- Snowflake Streams and Tasks
- Python
- SQL
- Azure Key Vault
- Git and Pytest

## 3. Data Ingestion

Source systems deliver daily member profile files and JSON redemption feeds.

Files are stored in Azure Data Lake Storage and organized by source system, country and ingestion date.

Snowpipe or COPY INTO loads the files into Snowflake raw tables using parallel bulk ingestion instead of individual row inserts.

## 4. Incremental Processing

Snowflake Streams capture changes in raw tables.

Snowflake Tasks or Azure Data Factory orchestrate transformation and validation workflows.

Only new or changed records are processed, reducing unnecessary computation.

## 5. Data Quality

The pipeline performs:

- Mandatory field validation.
- Business key uniqueness validation.
- Date format validation.
- Future date validation.
- Country validation.
- Duplicate record detection.
- Source-to-target record reconciliation.
- JSON structure and transaction validation.

Invalid records are stored in rejection tables with error descriptions and source metadata.

## 6. Latest Record Wins

Incoming records are compared using a reliable global member identity and source update timestamp.

The latest record is retained using window functions and SQL MERGE.

When a member changes country, the outdated country record is removed and the latest record is inserted into the appropriate country table within a transaction.

Conflicting records with identical update timestamps are quarantined for investigation.

The supplied member files do not contain reliable global identities or update timestamps. The current implementation therefore uses provisional country-specific member keys and demonstrates migration using synthetic test records.

## 7. Scalability

The production pipeline avoids loading billions of records into a single Python DataFrame.

Scalability is achieved through:

- Parallel file ingestion.
- Distributed Snowflake SQL processing.
- Incremental transformations.
- Appropriate warehouse sizing.
- Automatic warehouse suspension and resumption.
- Micro-partition pruning.
- Clustering where justified by query performance.
- Incremental updates to country-specific tables.

Performance and capacity must be validated through representative load testing.

## 8. Failure Handling

Every ingestion batch has a unique batch identifier.

Batch-level audit records track processing status, source counts, successful records and rejected records.

Failed activities can be retried independently.

Database transactions prevent partial target updates.

Concurrent processing is controlled through orchestration and batch ownership.

## 9. Security

Database credentials must not be committed to Git.

Production credentials are managed using Azure Key Vault or secure service authentication.

Role-based access control, least-privilege permissions and encryption protect member information.

## 10. Monitoring

The pipeline monitors:

- Source and target record counts.
- Rejected record counts.
- Duplicate records.
- Pipeline execution duration.
- Warehouse utilization.
- Failed ingestion batches.
- Data freshness.
- Processing latency.

Alerts notify the engineering team when failures or unexpected data quality issues occur.

## 11. JSON Redemption Integration

Nested redemption arrays are flattened using Snowflake LATERAL FLATTEN.

Transaction records are joined to member profiles using a verified member identity mapping.

Unmatched transactions are retained and flagged for reconciliation.

## 12. Current Implementation and Limitations

The current project demonstrates ingestion, cleaning, enrichment, validation, country distribution, Snowflake loading, JSON flattening and automated Python unit testing.

All 24 implemented Python unit tests passed successfully.

Azure Data Lake, Azure Data Factory, Snowpipe, Streams, Tasks and production monitoring are proposed architecture components and have not been deployed.

Production readiness requires additional integration testing, load testing, identity resolution, concurrency controls and incremental country-table synchronization.