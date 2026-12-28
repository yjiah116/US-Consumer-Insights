-- SQLite example: load the official numeric-coded data as table "survey" first.
-- The weights below are sample-scaled; the denominator excludes nonresponses.
SELECT ppagecat AS age_code,
       COUNT(*) AS unweighted_n,
       SUM(CASE WHEN INF3_e = 1 THEN 1 ELSE 0 END) AS yes_n,
       SUM(weight) AS weight_denominator,
       100.0 * SUM(CASE WHEN INF3_e = 1 THEN weight ELSE 0 END) / SUM(weight) AS weighted_percent,
       SUM(weight) * SUM(weight) / SUM(weight * weight) AS effective_n_weight_only
FROM survey
WHERE INF3_e IN (0, 1) AND weight > 0 AND ppagecat IS NOT NULL
GROUP BY ppagecat
ORDER BY ppagecat;
