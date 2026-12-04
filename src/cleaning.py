import pandas as pd
from ingestion import read_source_files
from transformation import standardize_schema


def parse_date(value):

    # Handle missing values
    if pd.isna(value):
        return pd.NaT

    value = str(value).strip()

    # Handle numeric USA date formats (MMDDYYYY)
    if value.isdigit() and len(value) in (7, 8):

        value = value.zfill(8)

        return pd.to_datetime(
            value,
            format="%m%d%Y",
            errors="coerce"
        )

    # Handle standard date formats
    return pd.to_datetime(
        value,
        errors="coerce"
    )


def clean_data(df):

    df = df.copy()

    date_columns = [
        "dob",
        "enrollment_date",
        "flight_date"
    ]

    for column in date_columns:

        # Preserve original values for auditing
        df[f"raw_{column}"] = df[column]

        # Convert dates
        df[column] = df[column].apply(parse_date)

        # Identify invalid dates
        df[f"invalid_{column}"] = (
            df[f"raw_{column}"].notna()
            & df[column].isna()
        )

    # Standardize member ID
    df["member_id"] = df["member_id"].astype("string")

    # Remove unnecessary spaces
    df["member_name"] = (
        df["member_name"].astype("string").str.strip()
    )

    # Standardize uppercase values
    df["tier_code"] = (
        df["tier_code"].astype("string").str.strip().str.upper()
    )

    df["country"] = (
        df["country"].astype("string").str.strip().str.upper()
    )

    return df


if __name__ == "__main__":

    india_df, usa_df, australia_df = read_source_files()

    combined_df = standardize_schema(
        india_df,
        usa_df,
        australia_df
    )

    cleaned_df = clean_data(combined_df)

    print("\nCleaned Member Data:")

    print(cleaned_df[[
        "member_id",
        "member_name",
        "dob",
        "enrollment_date",
        "flight_date",
        "country"
    ]].to_string(index=False))

    print("\nInvalid Enrollment Dates:")

    print(cleaned_df.loc[
        cleaned_df["invalid_enrollment_date"],
        ["member_id", "member_name", "raw_enrollment_date"]
    ])

    print("\nTotal Records:", len(cleaned_df))