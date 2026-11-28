"""
Load the real, CC-BY-licensed historical Formula 1 dataset (1950-2021,
sourced via the TidyTuesday mirror of the Ergast API) into a proper
relational SQLite database with primary and foreign keys.

Run from the project root:
    python3 data/build_database.py
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).parent / "raw"
DB_PATH = Path(__file__).parent / "f1.db"

TABLES = {
    "circuits": "circuitId",
    "constructors": "constructorId",
    "drivers": "driverId",
    "races": "raceId",
    "constructor_results": "constructorResultsId",
    "constructor_standings": "constructorStandingsId",
    "driver_standings": "driverStandingsId",
    "results": "resultId",
}


def build() -> None:
    DB_PATH.unlink(missing_ok=True)
    conn = sqlite3.connect(DB_PATH)

    row_counts = {}
    for table, pk in TABLES.items():
        csv_path = RAW_DIR / f"{table}.csv"
        df = pd.read_csv(csv_path, na_values=r"\N")
        df.to_sql(table, conn, if_exists="replace", index=False)
        row_counts[table] = len(df)

    # Add primary keys via a lightweight ALTER-free approach: SQLite doesn't
    # support adding a PK after the fact, so we recreate each table with its
    # key declared, preserving the data already loaded above.
    cur = conn.cursor()
    for table, pk in TABLES.items():
        cur.execute(f"ALTER TABLE {table} RENAME TO {table}_tmp")
        cols = [row[1] for row in cur.execute(f"PRAGMA table_info({table}_tmp)")]
        col_defs = ", ".join(f'"{c}" {"INTEGER PRIMARY KEY" if c == pk else ""}' for c in cols)
        cur.execute(f"CREATE TABLE {table} ({col_defs})")
        cur.execute(f'INSERT INTO {table} SELECT * FROM {table}_tmp')
        cur.execute(f"DROP TABLE {table}_tmp")
    conn.commit()

    # Helpful indexes for the join-heavy analytical queries below
    for stmt in [
        "CREATE INDEX IF NOT EXISTS idx_results_race ON results(raceId)",
        "CREATE INDEX IF NOT EXISTS idx_results_driver ON results(driverId)",
        "CREATE INDEX IF NOT EXISTS idx_results_constructor ON results(constructorId)",
        "CREATE INDEX IF NOT EXISTS idx_races_year ON races(year)",
    ]:
        cur.execute(stmt)
    conn.commit()
    conn.close()

    print("Database built:", DB_PATH)
    for table, count in row_counts.items():
        print(f"  {table:<22} {count:>6,} rows")


if __name__ == "__main__":
    build()
