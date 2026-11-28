import sqlite3
from pathlib import Path

import pytest

DB_PATH = Path(__file__).parent.parent / "data" / "f1.db"


@pytest.fixture
def conn():
    connection = sqlite3.connect(DB_PATH)
    yield connection
    connection.close()


def test_database_exists():
    assert DB_PATH.exists(), "Run data/build_database.py first"


def test_all_tables_present(conn):
    expected = {
        "circuits", "constructors", "drivers", "races",
        "constructor_results", "constructor_standings",
        "driver_standings", "results",
    }
    tables = {
        row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }
    assert expected.issubset(tables)


def test_no_empty_tables(conn):
    for table in ["races", "drivers", "constructors", "results"]:
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        assert count > 0, f"{table} is empty"


def test_results_reference_valid_races(conn):
    """Every result must point at a race that actually exists (referential integrity)."""
    orphaned = conn.execute(
        """
        SELECT COUNT(*) FROM results r
        LEFT JOIN races ra ON r.raceId = ra.raceId
        WHERE ra.raceId IS NULL
        """
    ).fetchone()[0]
    assert orphaned == 0


def test_results_reference_valid_drivers(conn):
    orphaned = conn.execute(
        """
        SELECT COUNT(*) FROM results r
        LEFT JOIN drivers d ON r.driverId = d.driverId
        WHERE d.driverId IS NULL
        """
    ).fetchone()[0]
    assert orphaned == 0


def test_known_historical_fact_hamilton_2020_champion(conn):
    """Sanity check against a real, independently verifiable fact: Lewis
    Hamilton won the 2020 F1 World Championship."""
    row = conn.execute(
        """
        SELECT d.forename || ' ' || d.surname AS driver, SUM(r.points) AS pts
        FROM results r
        JOIN races ra ON r.raceId = ra.raceId
        JOIN drivers d ON r.driverId = d.driverId
        WHERE ra.year = 2020
        GROUP BY r.driverId
        ORDER BY pts DESC
        LIMIT 1
        """
    ).fetchone()
    assert row[0] == "Lewis Hamilton"


def test_year_range_is_plausible(conn):
    min_year, max_year = conn.execute("SELECT MIN(year), MAX(year) FROM races").fetchone()
    assert min_year <= 1960
    assert max_year >= 2020
