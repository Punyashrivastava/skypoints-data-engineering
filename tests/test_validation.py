import pandas as pd
import pytest

from validation import validate_data


REFERENCE_DATE = pd.Timestamp("2025-06-01")


@pytest.fixture
def valid_member():

    return pd.DataFrame([{
        "member_id": "1001",
        "member_name": "Test Member",
        "country": "IND",
        "dob": pd.Timestamp("2000-01-01"),
        "enrollment_date": pd.Timestamp("2022-01-01"),
        "flight_date": pd.Timestamp("2024-01-01"),
        "tier_code": "GLD",
        "invalid_dob": False,
        "invalid_enrollment_date": False,
        "invalid_flight_date": False
    }])


def test_valid_member(valid_member):

    valid, rejected = validate_data(
        valid_member,
        REFERENCE_DATE
    )

    assert len(valid) == 1
    assert len(rejected) == 0


def test_missing_member_id(valid_member):

    valid_member.loc[0, "member_id"] = None

    valid, rejected = validate_data(
        valid_member,
        REFERENCE_DATE
    )

    assert len(valid) == 0
    assert len(rejected) == 1


def test_missing_member_name(valid_member):

    valid_member.loc[0, "member_name"] = None

    valid, rejected = validate_data(
        valid_member,
        REFERENCE_DATE
    )

    assert len(valid) == 0
    assert len(rejected) == 1


def test_invalid_enrollment_date(valid_member):

    valid_member.loc[0, "enrollment_date"] = pd.NaT

    valid_member.loc[
        0, "invalid_enrollment_date"
    ] = True

    valid, rejected = validate_data(
        valid_member,
        REFERENCE_DATE
    )

    assert len(valid) == 0
    assert len(rejected) == 1


def test_invalid_country(valid_member):

    valid_member.loc[0, "country"] = "XYZ"

    valid, rejected = validate_data(
        valid_member,
        REFERENCE_DATE
    )

    assert len(valid) == 0
    assert len(rejected) == 1


def test_duplicate_members(valid_member):

    duplicate_df = pd.concat(
        [valid_member, valid_member],
        ignore_index=True
    )

    valid, rejected = validate_data(
        duplicate_df,
        REFERENCE_DATE
    )

    assert len(valid) == 0
    assert len(rejected) == 2


def test_flight_before_enrollment(valid_member):

    valid_member.loc[0, "flight_date"] = (
        pd.Timestamp("2020-01-01")
    )

    valid, rejected = validate_data(
        valid_member,
        REFERENCE_DATE
    )

    assert len(valid) == 0
    assert len(rejected) == 1


def test_future_enrollment(valid_member):

    valid_member.loc[0, "enrollment_date"] = (
        pd.Timestamp("2030-01-01")
    )

    valid, rejected = validate_data(
        valid_member,
        REFERENCE_DATE
    )

    assert len(valid) == 0
    assert len(rejected) == 1