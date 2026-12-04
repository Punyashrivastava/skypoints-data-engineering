import json
import pandas as pd

from snowflake_connection import get_connection
from transformation import standardize_schema
from cleaning import clean_data
from enrichment import enrich_data
from validation import validate_data


def to_db_value(value):

    # Convert Pandas missing values to SQL NULL
    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.date()

    if hasattr(value, "item"):
        return value.item()

    return value


def load_staging_members():

    reference_date = pd.Timestamp.today().normalize()

    with get_connection() as connection:

        connection.autocommit(False)

        with connection.cursor() as cursor:

            try:

                # Step 1: Identify the latest raw batch
                cursor.execute("""
                    SELECT BATCH_ID
                    FROM SKYPOINTS_DB.RAW.RAW_MEMBERS
                    GROUP BY BATCH_ID
                    ORDER BY MAX(INGESTED_AT) DESC,
                             BATCH_ID DESC
                    LIMIT 1
                """)

                result = cursor.fetchone()

                if result is None:
                    print("No raw records found.")
                    return

                batch_id = result[0]

                # Step 2: Read raw records
                cursor.execute("""
                    SELECT
                        RAW_RECORD_ID,
                        SOURCE_COUNTRY,
                        RAW_PAYLOAD
                    FROM SKYPOINTS_DB.RAW.RAW_MEMBERS
                    WHERE BATCH_ID = %s
                    ORDER BY RAW_RECORD_ID
                """, (batch_id,))

                raw_records = cursor.fetchall()

                country_data = {
                    "IND": [],
                    "USA": [],
                    "AUS": []
                }

                raw_payloads = {}

                for raw_id, country, payload in raw_records:

                    record = json.loads(payload)

                    raw_payloads[raw_id] = payload

                    record["raw_record_id"] = raw_id
                    record["batch_id"] = batch_id

                    country_data[country].append(record)

                # Step 3: Create DataFrames
                india_df = pd.DataFrame(
                    country_data["IND"]
                )

                usa_df = pd.DataFrame(
                    country_data["USA"]
                )

                australia_df = pd.DataFrame(
                    country_data["AUS"]
                )

                # Step 4: Apply transformations
                combined_df = standardize_schema(
                    india_df,
                    usa_df,
                    australia_df
                )

                cleaned_df = clean_data(combined_df)

                enriched_df = enrich_data(
                    cleaned_df,
                    reference_date
                )

                valid_df, rejected_df = validate_data(
                    enriched_df,
                    reference_date
                )

                # Step 5: Verify record reconciliation
                if len(valid_df) + len(rejected_df) != len(raw_records):
                    raise ValueError(
                        "Record count mismatch"
                    )

                # Step 6: Remove previous staging results
                # for this batch to support safe reruns
                cursor.execute("""
                    DELETE FROM
                        SKYPOINTS_DB.STAGING.STG_MEMBERS
                    WHERE BATCH_ID = %s
                """, (batch_id,))

                cursor.execute("""
                    DELETE FROM
                        SKYPOINTS_DB.STAGING.REJECTED_MEMBERS
                    WHERE BATCH_ID = %s
                """, (batch_id,))

                # Step 7: Insert valid records
                valid_query = """
                    INSERT INTO
                    SKYPOINTS_DB.STAGING.STG_MEMBERS (
                        RAW_RECORD_ID,
                        BATCH_ID,
                        MEMBER_ID,
                        MEMBER_NAME,
                        ENROLLMENT_DATE,
                        FLIGHT_DATE,
                        TIER_CODE,
                        COUNTRY,
                        DOB,
                        MEMBER_TYPE,
                        AGE,
                        DAYS_SINCE_LAST_FLIGHT,
                        STALE_MEMBER,
                        REFERENCE_DATE
                    )
                    VALUES (
                        %s, %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s, %s
                    )
                """

                valid_columns = [
                    "raw_record_id",
                    "batch_id",
                    "member_id",
                    "member_name",
                    "enrollment_date",
                    "flight_date",
                    "tier_code",
                    "country",
                    "dob",
                    "member_type",
                    "age",
                    "days_since_last_flight",
                    "stale_member"
                ]

                for _, row in valid_df.iterrows():

                    values = tuple(
                        to_db_value(row[column])
                        for column in valid_columns
                    )

                    values += (reference_date.date(),)

                    cursor.execute(valid_query, values)

                # Step 8: Insert rejected records
                rejected_query = """
                    INSERT INTO
                    SKYPOINTS_DB.STAGING.REJECTED_MEMBERS (
                        RAW_RECORD_ID,
                        BATCH_ID,
                        MEMBER_ID,
                        MEMBER_NAME,
                        COUNTRY,
                        RAW_PAYLOAD,
                        VALIDATION_ERRORS
                    )
                    SELECT
                        %s, %s, %s, %s, %s,
                        PARSE_JSON(%s), %s
                """

                for _, row in rejected_df.iterrows():

                    raw_id = to_db_value(
                        row["raw_record_id"]
                    )

                    values = (
                        raw_id,
                        batch_id,
                        to_db_value(row["member_id"]),
                        to_db_value(row["member_name"]),
                        to_db_value(row["country"]),
                        raw_payloads[raw_id],
                        row["validation_errors"]
                    )

                    cursor.execute(
                        rejected_query,
                        values
                    )

                # Step 9: Commit the transaction
                connection.commit()

                print("\nStaging data loaded successfully!")
                print("Batch ID:", batch_id)
                print("Total Raw Records:", len(raw_records))
                print("Valid Records:", len(valid_df))
                print("Rejected Records:", len(rejected_df))

            except Exception:

                connection.rollback()

                print("Staging load failed. Changes rolled back.")

                raise


if __name__ == "__main__":
    load_staging_members()