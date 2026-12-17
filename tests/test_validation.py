
import pandas as pd

from scripts.validate_data import validate_dataframe, validate_dataset


def test_empty_dataframe():
    df = pd.DataFrame()

    result = validate_dataframe(df)

    assert result["total_rows"] == 0
    assert result["is_empty"] is True


def test_missing_values():
    df = pd.DataFrame({
        "account_id": ["A101", None],
        "cost": [100, 200]
    })

    result = validate_dataframe(df)

    assert result["missing_values"]["account_id"] == 1
    assert result["missing_values"]["cost"] == 0


def test_duplicate_rows():
    df = pd.DataFrame({
        "account_id": ["A101", "A101"],
        "cost": [100, 100]
    })

    result = validate_dataframe(df)

    assert result["duplicate_rows"] == 1


def test_total_rows_and_columns():
    df = pd.DataFrame({
        "account_id": ["A101", "A102"],
        "cost": [100, 200]
    })

    result = validate_dataframe(df)

    assert result["total_rows"] == 2
    assert result["total_columns"] == 2


def test_missing_dataset(tmp_path):
    file_path = tmp_path / "missing.parquet"

    result = validate_dataset(file_path)

    assert result["status"] == "missing"


def test_negative_cost_detection():
    df = pd.DataFrame({
        "account_id": ["A101", "A102", "A103"],
        "cost": [100, -50, 200]
    })

    result = validate_dataframe(df)

    assert result["negative_cost_rows"] == 1


def test_clean_data_quality_score():
    df = pd.DataFrame({
        "account_id": ["A101", "A102"],
        "cost": [100, 200]
    })

    result = validate_dataframe(df)

    assert result["missing_percentage"] == 0
    assert result["duplicate_percentage"] == 0
    assert result["quality_score"] == 100.0


def test_missing_data_quality_score():
    df = pd.DataFrame({
        "account_id": ["A101", None],
        "cost": [100, 200]
    })

    result = validate_dataframe(df)

    assert result["missing_percentage"] == 25.0
    assert result["quality_score"] == 87.5


def test_duplicate_percentage():
    df = pd.DataFrame({
        "account_id": ["A101", "A101"],
        "cost": [100, 100]
    })

    result = validate_dataframe(df)

    assert result["duplicate_rows"] == 1
    assert result["duplicate_percentage"] == 50.0
    assert result["quality_score"] == 75.0
