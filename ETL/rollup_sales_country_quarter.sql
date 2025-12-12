SELECT
  COALESCE(sf.Country, 'Unknown') AS Country,
  td.Quarter,
  SUM(sf.SalesAmount) AS TotalSales
FROM SalesFact sf
JOIN TimeDim td ON sf.TimeKey = td.TimeKey
GROUP BY Country, td.Quarter
ORDER BY Country, td.Quarter;