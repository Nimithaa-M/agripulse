DROP TABLE IF EXISTS fact_price;
DROP TABLE IF EXISTS dim_market;
DROP TABLE IF EXISTS dim_commodity;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_market (
    market_id INT AUTO_INCREMENT PRIMARY KEY,
    state VARCHAR(40) NOT NULL,
    district VARCHAR(60) NOT NULL,
    market VARCHAR(100) NOT NULL,
    UNIQUE KEY uq_market (state, district, market)
);

CREATE TABLE dim_commodity (
    commodity_id INT AUTO_INCREMENT PRIMARY KEY,
    commodity VARCHAR(60) NOT NULL,
    UNIQUE KEY uq_commodity (commodity)
);

CREATE TABLE dim_date (
    date_key DATE PRIMARY KEY,
    year SMALLINT NOT NULL,
    month TINYINT NOT NULL,
    month_name VARCHAR(12) NOT NULL,
    iso_week TINYINT NOT NULL,
    weekday_num TINYINT NOT NULL,
    day_name VARCHAR(12) NOT NULL,
    is_sunday TINYINT NOT NULL
);

CREATE TABLE fact_price (
    date_key DATE NOT NULL,
    market_id INT NOT NULL,
    commodity_id INT NOT NULL,
    variety VARCHAR(60) NOT NULL,
    grade VARCHAR(40) NOT NULL,
    min_price DECIMAL(10,2) NOT NULL,
    max_price DECIMAL(10,2) NOT NULL,
    modal_price DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (date_key, market_id, commodity_id, variety, grade),
    KEY idx_commodity_date (commodity_id, date_key),
    KEY idx_market (market_id),
    CONSTRAINT fk_fact_date FOREIGN KEY (date_key) REFERENCES dim_date (date_key),
    CONSTRAINT fk_fact_market FOREIGN KEY (market_id) REFERENCES dim_market (market_id),
    CONSTRAINT fk_fact_commodity FOREIGN KEY (commodity_id) REFERENCES dim_commodity (commodity_id)
);