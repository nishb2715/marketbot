CREATE TABLE nse_stocks (
    symbol TEXT PRIMARY KEY,
    price NUMERIC,
    open NUMERIC,
    high NUMERIC,
    low NUMERIC,
    volume BIGINT,
    change NUMERIC,
    pchange NUMERIC,
    last_updated TIMESTAMP
);
CREATE TABLE bse_stocks (
    scrip_code TEXT PRIMARY KEY,
    name TEXT,
    price NUMERIC,
    open NUMERIC,
    high NUMERIC,
    low NUMERIC,
    change NUMERIC,
    pchange NUMERIC,
    last_updated TIMESTAMP
);
CREATE TABLE nse_indices (
    index_name TEXT PRIMARY KEY,
    last NUMERIC,
    open NUMERIC,
    high NUMERIC,
    low NUMERIC,
    change NUMERIC,
    pchange NUMERIC,
    last_updated TIMESTAMP
);
