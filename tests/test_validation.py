
import pandas as pd

from scripts.validate_data import validate_dataframe, validate_dataset


# Test 1: Empty DataFrame
def test_empty_dataframe():
    df = pd.DataFrame()
    result = validate_dataframe(df)

    assert result["total_rows"] == 0
    assert result["is_empty"] is True


# Test 2: Missing values
def test_missing_values():
    df = pd.DataFrame({
        "account_id": ["A101", None],
        "cost": [100, 200]
    })

    result = validate_dataframe(df)

    assert result["missing_values"]["account_id"] == 1
    assert result["missing_values"]["cost"] == 0


# Test 3: Duplicate rows
def test_duplicate_rows():
    df = pd.DataFrame({
        "account_id": ["A101", "A101"],
        "cost": [100, 100]
    })

    result = validate_dataframe(df)

    assert result["duplicate_rows"] == 1


# Test 4: Total rows and columns
def test_total_rows_and_columns():
    df = pd.DataFrame({
        "account_id": ["A101", "A102"],
        "cost": [100, 200]
    })

    result = validate_dataframe(df)

    assert result["total_rows"] == 2
    assert result["total_columns"] == 2


# Test 5: Missing dataset
def test_missing_dataset(tmp_path):
    file_path = tmp_path / "missing.parquet"

    result = validate_dataset(file_path)

    assert result["status"] == "missing"


# Test 6: Negative cost detection
def test_negative_cost_detection():
    df = pd.DataFrame({
        "account_id": ["A101", "A102", "A103"],
        "cost": [100, -50, 200]
    })

    result = validate_dataframe(df)

    assert result["negative_cost_rows"] == 1


# Test 7: Clean data quality score
def test_clean_data_quality_score():
    df = pd.DataFrame({
        "account_id": ["A101", "A102"],
        "cost": [100, 200]
    })

    result = validate_dataframe(df)

    assert result["missing_percentage"] == 0
    assert result["duplicate_percentage"] == 0
    assert result["quality_score"] == 100.0


# Test 8: Missing data quality score
def test_missing_data_quality_score():
    df = pd.DataFrame({
        "account_id": ["A101", None],
        "cost": [100, 200]
    })

    result = validate_dataframe(df)

    assert result["missing_percentage"] == 25.0
    assert result["quality_score"] == 87.5


# Test 9: Duplicate percentage
def test_duplicate_percentage():
    df = pd.DataFrame({
        "account_id": ["A101", "A101"],
        "cost": [100, 100]
    })

    result = validate_dataframe(df)

    assert result["duplicate_rows"] == 1
    assert result["duplicate_percentage"] == 50.0
    assert result["quality_score"] == 75.0


# Test 10: Missing required columns
def test_missing_required_columns():
    df = pd.DataFrame({
        "account_id": ["A101", "A102"]
    })

    result = validate_dataframe(df)

    assert result["missing_columns"] == ["cost"]
    assert result["is_schema_valid"] is False


# Test 11: Valid required columns
def test_valid_required_columns():
    df = pd.DataFrame({
        "account_id": ["A101", "A102"],
        "cost": [100, 200]
    })

    result = validate_dataframe(df)

    assert result["missing_columns"] == []
    assert result["is_schema_valid"] is True


# Test 12: All required columns missing
def test_all_required_columns_missing():
    df = pd.DataFrame({
        "region": ["India", "US"]
    })

    result = validate_dataframe(df)

    assert result["missing_columns"] == ["account_id", "cost"]
    assert result["is_schema_valid"] is False


# Test 13: Detect non-numeric billing costs
def test_invalid_cost_detection():
    df = pd.DataFrame({
        "account_id": ["A101", "A102", "A103"],
        "cost": [100, "unknown", 200]
    })

    result = validate_dataframe(df)

    assert result["invalid_cost_rows"] == 1


# Test 14: Valid numeric billing costs
def test_valid_cost_values():
    df = pd.DataFrame({
        "account_id": ["A101", "A102"],
        "cost": [100, 200]
    })

    result = validate_dataframe(df)

    assert result["invalid_cost_rows"] == 0


# Test 15: Negative cost in mixed column
def test_negative_cost_in_mixed_column():
    df = pd.DataFrame({
        "account_id": ["A101", "A102", "A103"],
        "cost": [100, -50, "unknown"]
    })

    result = validate_dataframe(df)

    assert result["negative_cost_rows"] == 1
    assert result["invalid_cost_rows"] == 1


# Test 16: Zero cost detection
def test_zero_cost_detection():
    df = pd.DataFrame({
        "account_id": ["A101", "A102", "A103", "A104"],
        "cost": [100, 0, 200, 0]
    })

    result = validate_dataframe(df)

    assert result["zero_cost_rows"] == 2


# Test 17: Missing billing cost
def test_missing_cost_detection():
    df = pd.DataFrame({
        "account_id": ["A101", "A102", "A103"],
        "cost": [100, None, 200]
    })

    result = validate_dataframe(df)

    assert result["missing_values"]["cost"] == 1
    assert result["missing_cost_rows"] == 1

# Test 18: Missing account ID
def test_missing_account_id_detection():
    df = pd.DataFrame({
        "account_id": ["A101", None, "A103"],
        "cost": [100, 200, 300]
    })

    result = validate_dataframe(df)

    assert result["missing_account_id_rows"] == 1


# Test 19: Blank account ID
def test_blank_account_id_detection():
    df = pd.DataFrame({
        "account_id": ["A101", "   ", "A103"],
        "cost": [100, 200, 300]
    })

    result = validate_dataframe(df)

    assert result["missing_account_id_rows"] == 1
    # Test 20: Duplicate account ID detection
def test_duplicate_account_id_detection():
    df = pd.DataFrame({
        "account_id": ["A101", "A102", "A101", "A103"],
        "cost": [100, 200, 300, 400]
    })

    result = validate_dataframe(df)

    assert result["duplicate_account_id_rows"] == 1
