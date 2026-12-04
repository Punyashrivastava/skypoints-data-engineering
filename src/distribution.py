import pandas as pd
from pathlib import Path

from ingestion import read_source_files
from transformation import standardize_schema
from cleaning import clean_data
from enrichment import enrich_data
from validation import validate_data


def latest_record_wins(df):

    required_columns = {
        "global_member_id",
        "updated_at"
    }

    if not required_columns.issubset(df.columns):
        raise ValueError(
            "Global member ID and update timestamp are required"
        )

    df = df.copy()

    df["updated_at"] = pd.to_datetime(
        df["updated_at"],
        errors="raise",
        utc=True
    )

    if df[["global_member_id", "updated_at"]].isna().any().any():
        raise ValueError("Missing identity or update timestamp")

    # Remove identical records
    df = df.drop_duplicates()

    # Reject ambiguous records with identical timestamps
    if df.duplicated(
        subset=["global_member_id", "updated_at"]
    ).any():
        raise ValueError("Conflicting member update records")

    # Sort latest records first
    df = df.sort_values(
        by="updated_at",
        ascending=False
    )

    # Keep the latest record for each global member
    df = df.drop_duplicates(
        subset=["global_member_id"],
        keep="first"
    )

    return df.reset_index(drop=True)


def split_by_country(df):

    country_tables = {}

    for country, country_df in df.groupby("country"):

        country_tables[country] = (
            country_df.reset_index(drop=True)
        )

    return country_tables


if __name__ == "__main__":

    india_df, usa_df, australia_df = read_source_files()

    combined_df = standardize_schema(
        india_df,
        usa_df,
        australia_df
    )

    cleaned_df = clean_data(combined_df)

    enriched_df = enrich_data(cleaned_df)

    valid_df, rejected_df = validate_data(enriched_df)

    country_tables = split_by_country(valid_df)

    output_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "processed"
    )

    output_path.mkdir(parents=True, exist_ok=True)

    print("\nCountry-wise Member Distribution:")

    for country, country_df in country_tables.items():

        file_name = f"members_{country.lower()}.csv"

        country_df.to_csv(
            output_path / file_name,
            index=False
        )

        print(f"\nCountry: {country}")
        print(f"Total Members: {len(country_df)}")

        print(country_df[[
            "member_id",
            "member_name",
            "age",
            "stale_member"
        ]].to_string(index=False))

    print("\nTotal Distributed Records:",
          sum(len(df) for df in country_tables.values()))

    # Demonstrate Latest Record Wins
    # Using synthetic member migration data

    migration_data = pd.DataFrame({
        "global_member_id": ["1001", "1001", "1002"],
        "member_name": ["Rahul", "Rahul", "John"],
        "country": ["IND", "USA", "AUS"],
        "updated_at": [
            "2025-01-10",
            "2025-06-15",
            "2025-03-20"
        ]
    })

    print("\nBefore Latest Record Wins:")
    print(migration_data.to_string(index=False))

    latest_df = latest_record_wins(migration_data)

    print("\nAfter Latest Record Wins:")
    print(latest_df.to_string(index=False))