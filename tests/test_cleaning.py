import pandas as pd

from cleaning import parse_date


def test_valid_date():

    result = parse_date("2022-06-15")

    assert result == pd.Timestamp("2022-06-15")


def test_invalid_date():

    result = parse_date("2021-13-13")

    assert pd.isna(result)


def test_missing_date():

    result = parse_date(None)

    assert pd.isna(result)


def test_numeric_date():

    result = parse_date(6152022)

    assert result == pd.Timestamp("2022-06-15")


def test_leap_year_date():

    result = parse_date("2024-02-29")

    assert result == pd.Timestamp("2024-02-29")


def test_invalid_leap_year_date():

    result = parse_date("2023-02-29")

    assert pd.isna(result)