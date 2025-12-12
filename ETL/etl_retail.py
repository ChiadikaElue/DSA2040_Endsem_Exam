import os
import logging
from datetime import datetime, timedelta
import sqlite3
import pandas as pd
import numpy as np

# CONFIGURATION
CSV_PATH = r"C:\Users\User\Desktop\2040\ETL\data\online_retail.csv"
SQLITE_DB = r"C:\Users\User\Desktop\2040\ETL\retail_dw.db"
CURRENT_DATE = datetime(2025, 8, 12)
LAST_YEAR_START = CURRENT_DATE - timedelta(days=365)
GENERATE_SYNTHETIC = False
N_SYNTH = 1000
RANDOM_SEED = 42

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("ETL_Retail")

def generate_synthetic(n=N_SYNTH, seed=RANDOM_SEED):
    np.random.seed(seed)
    invoices = [f"INV{100000 + i}" for i in range(n)]
    stock_codes = [f"P{1000 + (i % 200)}" for i in range(n)]
    descriptions = [f"Product {(i % 200)}" for i in range(n)]
    quantities = np.random.randint(1, 51, size=n)
    unit_prices = np.round(np.random.uniform(1, 100, size=n), 2)
    start_ts = int(datetime(2023, 1, 1).timestamp())
    end_ts = int(datetime(2025, 8, 12).timestamp())
    dates = pd.to_datetime(np.random.randint(start_ts, end_ts, n), unit='s')
    customer_ids = np.random.choice(range(1000, 1100), size=n)
    countries = np.random.choice(['United Kingdom', 'Germany', 'France', 'Netherlands', 'EIRE'], size=n)

    df = pd.DataFrame({
        'InvoiceNo': invoices,
        'StockCode': stock_codes,
        'Description': descriptions,
        'Quantity': quantities,
        'InvoiceDate': dates,
        'UnitPrice': unit_prices,
        'CustomerID': customer_ids,
        'Country': countries
    })
    return df

def extract(csv_path=CSV_PATH, generate=GENERATE_SYNTHETIC):
    if generate:
        logger.info("Extract: generating synthetic data")
        return generate_synthetic()
    if not os.path.exists(csv_path):
        logger.error(f"CSV file not found: {csv_path}")
        raise FileNotFoundError(f"{csv_path} does not exist")
    logger.info(f"Extract: reading CSV at {csv_path}")
    df = pd.read_csv(csv_path, encoding="ISO-8859-1")
    df.columns = [c.strip() for c in df.columns]
    return df

def transform(df):
    logger.info("Transform: starting")
    df = df.copy()
    # Parse dates and numeric fields
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], errors='coerce')
    df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce')
    df['UnitPrice'] = pd.to_numeric(df['UnitPrice'], errors='coerce')
    df = df.dropna(subset=['InvoiceDate', 'Quantity', 'UnitPrice'])
    before = len(df)
    df = df[(df['Quantity'] > 0) & (df['UnitPrice'] > 0)]
    logger.info(f"Transform: removed {before - len(df)} rows with non-positive Quantity or UnitPrice")

    df['TotalSales'] = df['Quantity'] * df['UnitPrice']

    # Simple product category heuristic
    def categorize(desc):
        if pd.isna(desc): return 'misc'
        s = str(desc).lower()
        if any(k in s for k in ['dress','shirt','scarf','jacket']): return 'clothing'
        if any(k in s for k in ['mug','cup','ceramic','glass']): return 'housewares'
        if any(k in s for k in ['gift','card','present']): return 'gifts'
        return 'misc'
    df['Category'] = df['Description'].astype(str).apply(categorize)

    # Customer summary
    cust_df = (df.dropna(subset=['CustomerID'])
               .groupby('CustomerID')
               .agg(total_purchases=('TotalSales','sum'),
                    num_transactions=('InvoiceNo', pd.Series.nunique),
                    country=('Country', lambda x: x.mode().iat[0] if not x.mode().empty else np.nan))
               .reset_index())

    # Filter last year
    mask = (df['InvoiceDate'] >= LAST_YEAR_START) & (df['InvoiceDate'] <= CURRENT_DATE)
    fact_df = df.loc[mask].copy()

    # Time columns
    fact_df['Date'] = fact_df['InvoiceDate'].dt.date
    fact_df['Year'] = fact_df['InvoiceDate'].dt.year
    fact_df['Month'] = fact_df['InvoiceDate'].dt.month
    fact_df['Quarter'] = fact_df['InvoiceDate'].dt.to_period('Q').astype(str)

    # Product dimension
    product_dim = df[['StockCode','Description','Category']].drop_duplicates().rename(columns={'StockCode':'ProductID'})

    return fact_df, cust_df, product_dim

def load_to_sqlite(fact_df, cust_df, product_dim_df, sqlite_path=SQLITE_DB):
    logger.info(f"Load: writing to {sqlite_path}")
    os.makedirs(os.path.dirname(sqlite_path), exist_ok=True)
    conn = sqlite3.connect(sqlite_path)
    cur = conn.cursor()

    # Create schema
    schema_file = 'sql/create_schema.sql'
    if not os.path.exists(schema_file):
        logger.error(f"Schema file not found: {schema_file}")
        raise FileNotFoundError(schema_file)
    cur.executescript(open(schema_file, 'r').read())
    conn.commit()

    # Time dimension
    time_df = fact_df[['Date','Year','Month','Quarter']].drop_duplicates().reset_index(drop=True)
    time_df = time_df.reset_index().rename(columns={'index':'TimeKey'})
    time_df['TimeKey'] += 1
    time_df.to_sql('TimeDim', conn, if_exists='append', index=False)

    # Customer dimension
    cust_df = cust_df.reset_index(drop=True).reset_index().rename(columns={'index':'CustomerKey'})
    cust_df['CustomerKey'] += 1
    cust_df.to_sql('CustomerDim', conn, if_exists='append', index=False)

    # Product dimension
    product_dim_df = product_dim_df.reset_index(drop=True).reset_index().rename(columns={'index':'ProductKey'})
    product_dim_df['ProductKey'] += 1
    product_dim_df.to_sql('ProductDim', conn, if_exists='append', index=False)

    # Sales fact mapping
    cust_map = cust_df[['CustomerID','CustomerKey']]
    prod_map = product_dim_df[['ProductID','ProductKey']]
    time_map = time_df[['Date','TimeKey']]

    merged = (fact_df
              .merge(prod_map, left_on='StockCode', right_on='ProductID', how='left')
              .merge(cust_map, left_on='CustomerID', right_on='CustomerID', how='left')
              .merge(time_map, left_on='Date', right_on='Date', how='left'))

    salesfact = merged[['InvoiceNo','ProductKey','CustomerKey','TimeKey','Quantity','UnitPrice','TotalSales','Country']] \
                .rename(columns={'TotalSales':'SalesAmount'})
    salesfact.to_sql('SalesFact', conn, if_exists='append', index=False)

    conn.commit()
    conn.close()
    logger.info("Load: finished")

def etl_pipeline():
    df = extract(CSV_PATH, GENERATE_SYNTHETIC)
    fact_df, cust_df, product_dim = transform(df)
    load_to_sqlite(fact_df, cust_df, product_dim)

if __name__ == "__main__":
    etl_pipeline()
