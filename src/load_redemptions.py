import json
import hashlib
from pathlib import Path

from snowflake_connection import get_connection


def load_redemptions():

    file_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "raw"
        / "redemptions.json"
    )

    file_bytes = file_path.read_bytes()

    batch_id = hashlib.sha256(file_bytes).hexdigest()

    payload = json.loads(file_bytes)

    if not isinstance(payload.get("redemptions"), list):
        raise ValueError("Invalid redemptions array")

    with get_connection() as connection:

        connection.autocommit(False)

        with connection.cursor() as cursor:

            try:

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM RAW.RAW_REDEMPTIONS
                    WHERE BATCH_ID = %s
                """, (batch_id,))

                if cursor.fetchone()[0] > 0:
                    print("JSON batch already loaded.")
                    return

                cursor.execute("""
                    INSERT INTO RAW.RAW_REDEMPTIONS (
                        BATCH_ID,
                        SOURCE_FILE,
                        JSON_PAYLOAD
                    )
                    SELECT %s, %s, PARSE_JSON(%s)
                """, (
                    batch_id,
                    file_path.name,
                    json.dumps(payload)
                ))

                connection.commit()

                print("JSON loaded successfully!")
                print("Raw JSON records: 1")
                print(
                    "Redemption transactions:",
                    len(payload["redemptions"])
                )

            except Exception:
                connection.rollback()
                raise


if __name__ == "__main__":
    load_redemptions()