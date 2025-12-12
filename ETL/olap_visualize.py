import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Paths
DB = r"C:\Users\User\Desktop\2040\ETL\retail_dw.db"
OUTPUT_DIR = r"C:\Users\User\Desktop\2040\ETL\outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)  # create outputs folder if missing

# Connect to DB and query data
conn = sqlite3.connect(DB)
q = """
SELECT COALESCE(sf.Country,'Unknown') as Country, td.Quarter, SUM(sf.SalesAmount) as TotalSales
FROM SalesFact sf
JOIN TimeDim td ON sf.TimeKey = td.TimeKey
GROUP BY Country, td.Quarter
ORDER BY Country, td.Quarter;
"""
df = pd.read_sql(q, conn)
conn.close()

# Aggregate country total (sum across quarters) for top 15
agg = df.groupby('Country').TotalSales.sum().sort_values(ascending=False).head(15)

# Plot
plt.figure(figsize=(10,6))
plt.bar(agg.index, agg.values, color='skyblue')
plt.xticks(rotation=45, ha='right')
plt.ylabel('Total Sales')
plt.title('Top 15 Countries by Total Sales')
plt.tight_layout()

# Save plot
output_file = os.path.join(OUTPUT_DIR, "top15_countries_sales.png")
plt.savefig(output_file, dpi=200)
print(f"Saved {output_file}")
