-- =====================================================================
-- INTRO SQL TIER: real Formula 1 history (1950-2021), SELECT/WHERE/JOIN
-- =====================================================================

-- Q1. All British Grand Prix races, most recent first
SELECT name, date, year
FROM races
WHERE name = 'British Grand Prix'
ORDER BY year DESC
LIMIT 10;

-- Q2. All drivers with the surname 'Schumacher'
SELECT driverId, forename, surname, nationality, dob
FROM drivers
WHERE surname = 'Schumacher';

-- Q3. Basic JOIN: which constructor did each driver finish P1 for, in 2021?
SELECT ra.round, ra.name AS race_name, d.forename || ' ' || d.surname AS driver,
       c.name AS constructor
FROM results r
JOIN races ra        ON r.raceId = ra.raceId
JOIN drivers d        ON r.driverId = d.driverId
JOIN constructors c   ON r.constructorId = c.constructorId
WHERE ra.year = 2021 AND r.positionOrder = 1
ORDER BY ra.round;

-- Q4. Count of races held per circuit, top 10 most-used circuits
SELECT ci.name AS circuit, COUNT(*) AS races_held
FROM races ra
JOIN circuits ci ON ra.circuitId = ci.circuitId
GROUP BY ci.name
ORDER BY races_held DESC
LIMIT 10;

-- Q5. All constructors from Italy
SELECT name, nationality
FROM constructors
WHERE nationality = 'Italian';
