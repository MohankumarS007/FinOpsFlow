from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from focus_schema import FOCUS_SCHEMA


PROJECT_ROOT = Path(__file__).resolve().parent.parent
FOCUS_DIR = PROJECT_ROOT / "data" / "processed" / "focus"
AWS_FILE = FOCUS_DIR / "aws_focus.parquet"
AZURE_FILE = FOCUS_DIR / "azure_focus.parquet"
UNIFIED_FILE = FOCUS_DIR / "unified_focus.parquet"


def build():
    missing = [str(path) for path in (AWS_FILE, AZURE_FILE) if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing standardized inputs: {missing}")

    aws = pq.read_table(AWS_FILE)
    azure = pq.read_table(AZURE_FILE)

    if not aws.schema.equals(FOCUS_SCHEMA, check_metadata=False):
        raise ValueError("AWS standardized schema does not match FOCUS_SCHEMA")
    if not azure.schema.equals(FOCUS_SCHEMA, check_metadata=False):
        raise ValueError("Azure standardized schema does not match FOCUS_SCHEMA")

    unified = pa.concat_tables([aws, azure], promote_options="none")
    pq.write_table(unified, UNIFIED_FILE)

    result = pq.read_table(UNIFIED_FILE)
    if result.num_rows != aws.num_rows + azure.num_rows:
        raise ValueError("Unified FOCUS row count mismatch")
    if not result.schema.equals(FOCUS_SCHEMA, check_metadata=False):
        raise ValueError("Unified FOCUS schema mismatch")

    print(f"Unified FOCUS rows: {result.num_rows:,}")
    print(f"Unified FOCUS AWS rows: {aws.num_rows:,}")
    print(f"Unified FOCUS Azure rows: {azure.num_rows:,}")
    print(f"Unified FOCUS output: {UNIFIED_FILE}")


if __name__ == "__main__":
    build()
