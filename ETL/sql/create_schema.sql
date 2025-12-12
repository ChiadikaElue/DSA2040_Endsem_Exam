-- create_dims_and_fact.sql
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS TimeDim (
    TimeKey INTEGER PRIMARY KEY,
    Date TEXT NOT NULL,    -- ISO date 'YYYY-MM-DD'
    Day INTEGER,
    Month INTEGER,
    Quarter TEXT,
    Year INTEGER
);
CREATE TABLE IF NOT EXISTS CustomerDim (
    CustomerKey INTEGER PRIMARY KEY,
    CustomerID INTEGER,
    total_purchases REAL,
    num_transactions INTEGER,
    country TEXT
);

CREATE TABLE IF NOT EXISTS ProductDim (
    ProductKey INTEGER PRIMARY KEY,
    ProductID TEXT,        -- original StockCode
    Description TEXT,
    Category TEXT
);

CREATE TABLE IF NOT EXISTS SalesFact (
    FactID INTEGER PRIMARY KEY,
    InvoiceNo TEXT,
    ProductKey INTEGER,
    CustomerKey INTEGER,
    TimeKey INTEGER,
    Quantity INTEGER,
    UnitPrice REAL,
    SalesAmount REAL,
    Country TEXT,         -- denormalized for quick country rollups
    FOREIGN KEY (ProductKey) REFERENCES ProductDim(ProductKey),
    FOREIGN KEY (CustomerKey) REFERENCES CustomerDim(CustomerKey),
    FOREIGN KEY (TimeKey) REFERENCES TimeDim(TimeKey)
);
