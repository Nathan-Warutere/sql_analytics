# f1-sql-analytics

![CI](https://github.com/Nathan-Warutere/f1-sql-analytics/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-green)

A relational SQL project (Intro → Advanced tier) built on **real historical
Formula 1 data (1950–2021)** — 8 linked tables, 25,220 race results — not a
toy invented schema.

## Data (real, attributed, open)

CC-BY licensed, originally from the Ergast API, via the
[TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/master/data/2021/2021-09-07)
project. Full provenance: [`data/raw/SOURCE.md`](data/raw/SOURCE.md).

| Table | Rows |
|---|---|
| races | 1,058 |
| results | 25,220 |
| driver_standings | 33,206 |
| constructor_standings | 12,626 |
| drivers | 853 |
| constructors | 211 |
| circuits | 77 |

## Setup

```bash
pip install -r requirements.txt
python3 data/build_database.py   # builds data/f1.db with PKs + indexes
pytest tests/ -v                 # 7 passed: schema integrity + a known-fact check
python3 scripts/run_queries.py   # runs every query below against real data
```

## Intro tier — `sql/01_intro_queries.sql`
SELECT/WHERE/ORDER BY, basic JOINs, GROUP BY + COUNT. Example: top 10
most-used circuits in F1 history by races held (Monza leads with 71).

## Advanced tier — `sql/02_advanced_queries.sql`
CTEs, window functions (`RANK()`, `SUM() OVER`, `LAG()`), correlated
subqueries. Real results produced by these queries:

**Championship progression (2021), cumulative points via a windowed CTE:**
Hamilton's running total climbed from 25 pts after round 1 to 177 pts
through round 10 — computed with `SUM(points) OVER (PARTITION BY driverId
ORDER BY round ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`.

**Constructor dominance via LAG() year-over-year win deltas:** Mercedes'
win count jumped from 1 (2012) to 16 (2014) with the new turbo-hybrid
era, then fell from 19 wins (2016) to 12 (2017) as Ferrari/Red Bull
caught up — a real, verifiable inflection point in F1 history, surfaced
purely from SQL.

**Multi-CTE championship-and-wins table** (query A4) correctly reproduces
real history: 2020 → Lewis Hamilton, 347.0 pts, 11 wins; 2021 → Max
Verstappen, 224.5 pts, 7 wins.

Full captured output of every query: [`reports/query_output.txt`](reports/query_output.txt).

## What I'd improve with more time
- Migrate from SQLite to Postgres and add `EXPLAIN ANALYZE` query-plan
  comparisons for the heavier window-function queries
- Add a materialized "season_summary" view instead of recomputing CTEs
- Parameterize `run_queries.py` to accept a `--year` filter via CLI args

## License
MIT — see [LICENSE](LICENSE).
