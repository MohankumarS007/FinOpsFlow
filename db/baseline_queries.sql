SELECT service, SUM(cost) AS total_cost
FROM costs_table
GROUP BY service
ORDER BY total_cost DESC;