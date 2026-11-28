"""
Execute every .sql file in sql/ against the built database, printing and
saving results. This is both a demo runner and a correctness check: if any
query has a syntax error or references a non-existent column, this will
fail loudly and immediately.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "f1.db"
SQL_DIR = Path(__file__).parent.parent / "sql"
REPORT_DIR = Path(__file__).parent.parent / "reports"


def split_statements(sql_text: str) -> list[str]:
    """Split a .sql file into individual statements, skipping comment-only chunks."""
    # Remove line comments, then split on ';'
    no_comments = re.sub(r"--.*", "", sql_text)
    raw_statements = [s.strip() for s in no_comments.split(";")]
    return [s for s in raw_statements if s]


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    REPORT_DIR.mkdir(exist_ok=True)

    report_lines = []
    for sql_file in sorted(SQL_DIR.glob("*.sql")):
        report_lines.append(f"\n{'=' * 70}\n{sql_file.name}\n{'=' * 70}")
        print(f"\n### {sql_file.name} ###")
        statements = split_statements(sql_file.read_text())
        for i, stmt in enumerate(statements, 1):
            cursor = conn.execute(stmt)
            rows = cursor.fetchall()
            cols = [d[0] for d in cursor.description] if cursor.description else []
            header = " | ".join(cols)
            print(f"\n-- statement {i} ({len(rows)} rows) --")
            print(header)
            report_lines.append(f"\n-- statement {i} ({len(rows)} rows) --\n{header}")
            for row in rows[:10]:
                line = " | ".join(str(v) for v in row)
                print(line)
                report_lines.append(line)

    (REPORT_DIR / "query_output.txt").write_text("\n".join(report_lines))
    conn.close()
    print(f"\nFull output saved to {REPORT_DIR / 'query_output.txt'}")


if __name__ == "__main__":
    main()
