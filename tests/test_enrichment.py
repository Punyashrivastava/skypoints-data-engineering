import pandas as pd

from enrichment import calculate_age, enrich_data


def test_age_calculation():

    dob = pd.Timestamp("2000-01-01")
    reference_date = pd.Timestamp("2025-01-01")

    assert calculate_age(dob, reference_date) == 25


def test_age_before_birthday():

    dob = pd.Timestamp("2000-12-31")
    reference_date = pd.Timestamp("2025-01-01")

    assert calculate_age(dob, reference_date) == 24


def test_missing_dob():

    result = calculate_age(
        pd.NaT,
        pd.Timestamp("2025-01-01")
    )

    assert pd.isna(result)


def test_future_dob():

    result = calculate_age(
        pd.Timestamp("2030-01-01"),
        pd.Timestamp("2025-01-01")
    )

    assert pd.isna(result)


def test_stale_member_boundary():

    reference_date = pd.Timestamp("2025-06-01")

    df = pd.DataFrame({
        "dob": [
            pd.Timestamp("2000-01-01")
        ] * 3,

        "flight_date": [
            reference_date - pd.Timedelta(days=89),
            reference_date - pd.Timedelta(days=90),
            reference_date - pd.Timedelta(days=91)
        ]
    })

    result = enrich_data(df, reference_date)

    assert result["stale_member"].tolist() == [
        False,
        False,
        True
    ]


def test_missing_flight_date():

    df = pd.DataFrame({
        "dob": [pd.Timestamp("2000-01-01")],
        "flight_date": [pd.NaT]
    })

    result = enrich_data(
        df,
        pd.Timestamp("2025-06-01")
    )

    assert pd.isna(result.loc[0, "stale_member"])