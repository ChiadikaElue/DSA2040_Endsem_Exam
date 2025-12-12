SELECT SUM(sf.SalesAmount) AS ElectronicsSales
FROM SalesFact sf
JOIN ProductDim pd ON sf.ProductKey = pd.ProductKey
WHERE pd.Category = 'electronics';
