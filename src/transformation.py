import pandas as pd
from ingestion import read_source_files


def standardize_schema(india_df, usa_df, australia_df):

    # Standardize India columns
    india_df = india_df.rename(columns={
        "ID": "member_id",
        "Name": "member_name",
        "DOB": "dob",
        "TierCode": "tier_code",
        "EnrollmentDate": "enrollment_date",
        "Flight Date": "flight_date",
        "Individual or Corporate": "member_type"
    })

    india_df["country"] = "IND"

    # Standardize USA columns
    usa_df = usa_df.rename(columns={
        "ID": "member_id",
        "Name": "member_name",
        "TierCode": "tier_code",
        "EnrollmentDate": "enrollment_date",
        "FlightDate": "flight_date"
    })

    usa_df["country"] = "USA"

    # Standardize Australia columns
    australia_df = australia_df.rename(columns={
        "Unique ID": "member_id",
        "Member Name": "member_name",
        "Tier Type": "tier_code",
        "Date of Birth": "dob",
        "Date of Enrollment": "enrollment_date",
        "Date of Flight": "flight_date"
    })

    australia_df["country"] = "AUS"

    # Combine all three DataFrames
    combined_df = pd.concat(
        [india_df, usa_df, australia_df],
        ignore_index=True
    )

    return combined_df


if __name__ == "__main__":

    india_df, usa_df, australia_df = read_source_files()

    combined_df = standardize_schema(
        india_df, usa_df, australia_df
    )

    print("\nCombined Member Data:")
    print(combined_df.to_string(index=False))

    print("\nTotal Records:", len(combined_df))

    print("\nColumns:")
    print(combined_df.columns.tolist())