import pandas as pd

from ingestion import read_source_files
from transformation import standardize_schema
from cleaning import clean_data


def calculate_age(dob, reference_date):

    if pd.isna(dob):
        return pd.NA

    if dob > reference_date:
        return pd.NA

    age = reference_date.year - dob.year

    # Check whether the birthday has occurred
    if (reference_date.month, reference_date.day) < (
        dob.month, dob.day
    ):
        age -= 1

    return age


def enrich_data(df, reference_date=None):

    df = df.copy()

    # Use current date if no reference date is supplied
    if reference_date is None:
        reference_date = pd.Timestamp.today().normalize()
    else:
        reference_date = pd.Timestamp(reference_date).normalize()

    # Calculate member age
    df["age"] = df["dob"].apply(
        lambda dob: calculate_age(dob, reference_date)
    ).astype("Int64")

    # Calculate days since last flight
    df["days_since_last_flight"] = (
        reference_date - df["flight_date"]
    ).dt.days.astype("Int64")

    # Calculate stale member flag
    df["stale_member"] = (
        df["days_since_last_flight"] > 90
    ).astype("boolean")

    return df


if __name__ == "__main__":

    india_df, usa_df, australia_df = read_source_files()

    combined_df = standardize_schema(
        india_df,
        usa_df,
        australia_df
    )

    cleaned_df = clean_data(combined_df)

    enriched_df = enrich_data(cleaned_df)

    print("\nEnriched Member Data:")

    print(enriched_df[[
        "member_id",
        "member_name",
        "country",
        "dob",
        "age",
        "flight_date",
        "days_since_last_flight",
        "stale_member"
    ]].to_string(index=False))

    print("\nTotal Records:", len(enriched_df))