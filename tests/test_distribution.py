import pandas as pd

from distribution import (
    latest_record_wins,
    split_by_country
)


def test_latest_record_wins():

    df = pd.DataFrame([
        {
            "global_member_id": "1001",
            "member_name": "Rahul",
            "country": "IND",
            "updated_at": "2025-01-10"
        },
        {
            "global_member_id": "1001",
            "member_name": "Rahul",
            "country": "USA",
            "updated_at": "2025-06-15"
        }
    ])

    result = latest_record_wins(df)

    assert len(result) == 1
    assert result.iloc[0]["country"] == "USA"


def test_outdated_record_does_not_win():

    df = pd.DataFrame([
        {
            "global_member_id": "1001",
            "country": "USA",
            "updated_at": "2025-06-15"
        },
        {
            "global_member_id": "1001",
            "country": "IND",
            "updated_at": "2024-12-01"
        }
    ])

    result = latest_record_wins(df)

    assert len(result) == 1
    assert result.iloc[0]["country"] == "USA"


def test_country_distribution():

    df = pd.DataFrame([
        {"member_id": "1", "country": "IND"},
        {"member_id": "2", "country": "IND"},
        {"member_id": "3", "country": "USA"},
        {"member_id": "4", "country": "AUS"}
    ])

    result = split_by_country(df)

    assert len(result["IND"]) == 2
    assert len(result["USA"]) == 1
    assert len(result["AUS"]) == 1


def test_identical_records():

    df = pd.DataFrame([
        {
            "global_member_id": "1001",
            "country": "IND",
            "updated_at": "2025-01-01"
        },
        {
            "global_member_id": "1001",
            "country": "IND",
            "updated_at": "2025-01-01"
        }
    ])

    result = latest_record_wins(df)

    assert len(result) == 1