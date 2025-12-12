SELECT
  td.Year,
  td.Month,
  SUM(sf.SalesAmount) AS TotalSales,
  SUM(sf.Quantity) AS TotalQuantity
FROM SalesFact sf
JOIN TimeDim td ON sf.TimeKey = td.TimeKey
WHERE COALESCE(sf.Country, '') = 'United Kingdom'
GROUP BY td.Year, td.Month
ORDER BY td.Year, td.Month;
