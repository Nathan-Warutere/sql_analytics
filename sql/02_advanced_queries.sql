-- ==========================================================================
-- ADVANCED SQL TIER: CTEs, window functions, correlated subqueries, ranking
-- ==========================================================================

-- A1. Window function: rank every driver's finishing position within each
--     race by points scored that race (handles ties correctly with RANK()).
SELECT ra.year, ra.name AS race, d.forename || ' ' || d.surname AS driver,
       r.points,
       RANK() OVER (PARTITION BY r.raceId ORDER BY r.points DESC) AS points_rank
FROM results r
JOIN races ra   ON r.raceId = ra.raceId
JOIN drivers d  ON r.driverId = d.driverId
WHERE ra.year = 2021 AND ra.round = 1
ORDER BY points_rank
LIMIT 10;

-- A2. CTE + window function: running championship points total per driver
--     across a season, race by race (a "championship progression" query --
--     the kind of thing a sports-analytics or BI role actually asks for).
WITH season_results AS (
    SELECT ra.round, ra.name AS race_name,
           d.driverId, d.forename || ' ' || d.surname AS driver,
           r.points
    FROM results r
    JOIN races ra  ON r.raceId = ra.raceId
    JOIN drivers d ON r.driverId = d.driverId
    WHERE ra.year = 2021
)
SELECT round, race_name, driver, points,
       SUM(points) OVER (
           PARTITION BY driverId ORDER BY round
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS cumulative_points
FROM season_results
WHERE driver IN ('Max Verstappen', 'Lewis Hamilton')
ORDER BY driver, round;

-- A3. Correlated subquery + aggregation: constructors whose average finishing
--     position beats the all-time average finishing position (top performers).
SELECT c.name AS constructor,
       ROUND(AVG(r.positionOrder), 2) AS avg_finish_position,
       COUNT(*) AS races_entered
FROM results r
JOIN constructors c ON r.constructorId = c.constructorId
GROUP BY c.name
HAVING races_entered >= 50
   AND avg_finish_position < (
        SELECT AVG(positionOrder) FROM results
   )
ORDER BY avg_finish_position
LIMIT 10;

-- A4. Multi-CTE: identify each season's champion (most points) and show
--     how many races that driver actually won that year.
WITH season_points AS (
    SELECT ra.year, r.driverId, SUM(r.points) AS total_points
    FROM results r
    JOIN races ra ON r.raceId = ra.raceId
    GROUP BY ra.year, r.driverId
),
season_champion AS (
    SELECT year, driverId, total_points,
           RANK() OVER (PARTITION BY year ORDER BY total_points DESC) AS pos
    FROM season_points
),
wins AS (
    SELECT ra.year, r.driverId, COUNT(*) AS wins
    FROM results r
    JOIN races ra ON r.raceId = ra.raceId
    WHERE r.positionOrder = 1
    GROUP BY ra.year, r.driverId
)
SELECT sc.year, d.forename || ' ' || d.surname AS champion,
       sc.total_points, COALESCE(w.wins, 0) AS wins_that_season
FROM season_champion sc
JOIN drivers d ON sc.driverId = d.driverId
LEFT JOIN wins w ON w.year = sc.year AND w.driverId = sc.driverId
WHERE sc.pos = 1
ORDER BY sc.year DESC
LIMIT 15;

-- A5. Window function LAG(): year-over-year change in a constructor's win
--     count (useful for spotting a team's rise/decline).
WITH constructor_wins_per_year AS (
    SELECT ra.year, c.name AS constructor, COUNT(*) AS wins
    FROM results r
    JOIN races ra        ON r.raceId = ra.raceId
    JOIN constructors c  ON r.constructorId = c.constructorId
    WHERE r.positionOrder = 1
    GROUP BY ra.year, c.name
)
SELECT year, constructor, wins,
       wins - LAG(wins) OVER (PARTITION BY constructor ORDER BY year) AS change_from_prior_year
FROM constructor_wins_per_year
WHERE constructor = 'Mercedes'
ORDER BY year;
