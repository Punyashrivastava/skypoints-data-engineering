import pandas as pd
from pathlib import Path

from ingestion import read_source_files
from transformation import standardize_schema
from cleaning import clean_data
from enrichment import enrich_data


def validate_data(df, reference_date=None):

    df = df.copy()

    if reference_date is None:
        reference_date = pd.Timestamp.today().normalize()
    else:
        reference_date = pd.Timestamp(reference_date).normalize()

    duplicate_keys = df.duplicated(
        subset=["country", "member_id"],
        keep=False
    )

    validation_errors = []

    for index, row in df.iterrows():

        errors = []

        # Mandatory field checks
        if pd.isna(row["member_id"]) or not str(
            row["member_id"]
        ).strip():
            errors.append("Missing Member ID")

        if pd.isna(row["member_name"]) or not str(
            row["member_name"]
        ).strip():
            errors.append("Missing Member Name")

        if pd.isna(row["enrollment_date"]):
            errors.append("Missing or Invalid Enrollment Date")

        # Invalid optional date checks
        if row["invalid_dob"]:
            errors.append("Invalid DOB")

        if row["invalid_flight_date"]:
            errors.append("Invalid Flight Date")

        # Country validation
        if row["country"] not in ["IND", "USA", "AUS"]:
            errors.append("Invalid Country Code")

        # Future date checks
        for column in ["dob", "enrollment_date", "flight_date"]:

            if pd.notna(row[column]):

                if row[column] > reference_date:
                    errors.append(f"Future {column}")

        # Flight date must not precede enrollment
        if (
            pd.notna(row["flight_date"])
            and pd.notna(row["enrollment_date"])
        ):

            if row["flight_date"] < row["enrollment_date"]:
                errors.append("Flight Date Before Enrollment")

        # Enrollment must not precede birth
        if (
            pd.notna(row["dob"])
            and pd.notna(row["enrollment_date"])
        ):

            if row["enrollment_date"] < row["dob"]:
                errors.append("Enrollment Date Before DOB")

        # Duplicate source key check
        if duplicate_keys.loc[index]:
            errors.append("Duplicate Country and Member ID")

        validation_errors.append("; ".join(errors))

    df["validation_errors"] = validation_errors

    # Separate valid and rejected records
    valid_df = df[
        df["validation_errors"] == ""
    ].copy()

    rejected_df = df[
        df["validation_errors"] != ""
    ].copy()

    return valid_df, rejected_df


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

    print("\nValid Records:")

    print(valid_df[[
        "member_id",
        "member_name",
        "country",
        "age",
        "stale_member"
    ]].to_string(index=False))

    print("\nRejected Records:")

    print(rejected_df[[
        "member_id",
        "member_name",
        "country",
        "validation_errors"
    ]].to_string(index=False))

    print("\nData Quality Summary:")
    print("Total Records:", len(enriched_df))
    print("Valid Records:", len(valid_df))
    print("Rejected Records:", len(rejected_df))

    # Save output files
    data_path = Path(__file__).resolve().parents[1] / "data"

    valid_df.to_csv(
        data_path / "processed" / "valid_members.csv",
        index=False
    )

    rejected_df.to_csv(
        data_path / "rejected" / "rejected_members.csv",
        index=False
    )

    print("\nOutput files saved successfully.")