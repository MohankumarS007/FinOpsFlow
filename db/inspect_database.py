from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_FILE = PROJECT_ROOT / "db" / "finopsflow.duckdb"
EXPECTED_BILLING_TABLES = ("aws_billing", "azure_billing")


def quote_identifier(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'


def main() -> int:
    print("FinOpsFlow DuckDB database inspection")
    print(f"Database file: {DB_FILE}")

    if not DB_FILE.is_file():
        print("ERROR: Database file was not found.")
        print("Inspection summary: database unavailable.")
        return 1

    try:
        with duckdb.connect(str(DB_FILE), read_only=True) as connection:
            relations = connection.execute(
                """
                SELECT table_schema, table_name, table_type
                FROM information_schema.tables
                WHERE table_catalog = current_database()
                  AND table_type IN ('BASE TABLE', 'VIEW')
                ORDER BY table_schema, table_name
                """
            ).fetchall()

            print("\nTables and views:")
            if not relations:
                print("  (none found)")

            for schema, name, relation_type in relations:
                print(f"\n{schema}.{name} ({relation_type})")
                columns = connection.execute(
                    """
                    SELECT column_name, data_type
                    FROM information_schema.columns
                    WHERE table_schema = ? AND table_name = ?
                    ORDER BY ordinal_position
                    """,
                    [schema, name],
                ).fetchall()
                if columns:
                    for column_name, data_type in columns:
                        print(f"  {column_name}: {data_type}")
                else:
                    print("  (no columns found)")

            print("\nBilling row counts:")
            relations_by_name = {}
            for schema, name, relation_type in relations:
                relations_by_name.setdefault(name.lower(), (schema, name, relation_type))

            available_tables = []
            count_errors = []
            for expected_name in EXPECTED_BILLING_TABLES:
                relation = relations_by_name.get(expected_name)
                if relation is None:
                    print(f"  {expected_name}: NOT FOUND")
                    continue

                schema, name, relation_type = relation
                available_tables.append(expected_name)
                qualified_name = (
                    f"{quote_identifier(schema)}.{quote_identifier(name)}"
                )
                try:
                    row_count = connection.execute(
                        f"SELECT COUNT(*) FROM {qualified_name}"
                    ).fetchone()[0]
                    print(f"  {expected_name}: {row_count} rows ({relation_type})")
                except duckdb.Error as error:
                    count_errors.append(expected_name)
                    print(f"  {expected_name}: count unavailable ({error})")

            missing_tables = [
                name
                for name in EXPECTED_BILLING_TABLES
                if name not in available_tables
            ]
            print("\nInspection summary:")
            print(f"  Tables and views found: {len(relations)}")
            print(
                "  Expected billing tables/views available: "
                f"{len(available_tables)}/{len(EXPECTED_BILLING_TABLES)}"
            )
            if missing_tables:
                print(f"  Missing billing tables: {', '.join(missing_tables)}")
            else:
                print("  Missing billing tables: none")
            if count_errors:
                print(f"  Row count errors: {', '.join(count_errors)}")

            return 1 if missing_tables or count_errors else 0
    except (duckdb.Error, OSError) as error:
        print(f"ERROR: Could not inspect the database: {error}")
        print("Inspection summary: database connection or inspection failed.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
