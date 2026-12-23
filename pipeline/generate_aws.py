"""Compatibility entry point for the AWS generator."""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from generate_aws import main


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=1_000_000)
    parser.add_argument("--days", type=int, default=180)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="data/aws.parquet")
    parser.add_argument("--csv-out", default="data/aws.csv")
    args = parser.parse_args()

    main(args.rows, args.days, args.seed, args.out, args.csv_out)
