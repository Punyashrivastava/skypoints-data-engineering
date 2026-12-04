import json
import hashlib

import pandas as pd

from ingestion import read_source_files, RAW_DATA_PATH
from snowflake_connection import get_connection


def load_raw_members():

    india_df, usa_df, australia_df = read_source_files()

    sources = [
        ("IND.xlsx", "IND", india_df),
        ("USA.xlsx", "USA", usa_df),
        ("AUS.xlsx", "AUS", australia_df)
    ]

    # Generate a repeatable batch ID from source files
    batch_hash = hashlib.sha256()

    for file_name, country, df in sources:
        batch_hash.update(file_name.encode())
        batch_hash.update(
            (RAW_DATA_PATH / file_name).read_bytes()
        )

    batch_id = batch_hash.hexdigest()

    records = []

    for file_name, country, df in sources:

        for row_number, (_, row) in enumerate(
            df.iterrows(), start=2
        ):

            payload = json.loads(
                row.to_json(date_format="iso")
            )

            records.append((
                file_name,
                row_number,
                country,
                json.dumps(payload),
                batch_id
            ))

    query = """
        INSERT INTO SKYPOINTS_DB.RAW.RAW_MEMBERS (
            SOURCE_FILE,
            SOURCE_ROW_NUMBER,
            SOURCE_COUNTRY,
            RAW_PAYLOAD,
            BATCH_ID
        )
        SELECT
            %s,
            %s,
            %s,
            PARSE_JSON(%s),
            %s
    """

    with get_connection() as connection:

        connection.autocommit(False)

        with connection.cursor() as cursor:

            try:

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM SKYPOINTS_DB.RAW.RAW_MEMBERS
                    WHERE BATCH_ID = %s
                """, (batch_id,))

                existing_count = cursor.fetchone()[0]

                if existing_count == len(records):

                    print("Batch already loaded.")
                    return

                if existing_count != 0:
                    raise ValueError(
                        "Incomplete batch already exists"
                    )

                for record in records:
                    cursor.execute(query, record)

                connection.commit()

                print("\nRaw data loaded successfully!")
                print("Batch ID:", batch_id)
                print("Total records inserted:", len(records))

            except Exception:

                connection.rollback()
                raise


if __name__ == "__main__":
    load_raw_members()