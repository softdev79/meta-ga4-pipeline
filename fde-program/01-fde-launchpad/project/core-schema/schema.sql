-- Meridian core schema: the clean target every later module uses.
-- Written in SQL that both PostgreSQL and SQLite accept, so you can start with zero installs.
--
-- Three rules worth copying into every project:
--   1. Money is an INTEGER number of paise. Never a float: 0.1 + 0.2 is not 0.3 in floating point.
--   2. Every "must be true" rule is a constraint, so bad data cannot get in through a side door.
--   3. Personal data (PII) sits in one table, so access to it can be controlled in one place.

CREATE TABLE customers (
    customer_id    INTEGER PRIMARY KEY,
    full_name      TEXT    NOT NULL,          -- PII
    email          TEXT,                      -- PII
    phone          TEXT,                      -- PII
    date_of_birth  DATE,                      -- PII, sensitive
    city           TEXT    NOT NULL,
    pincode        TEXT    NOT NULL,
    status         TEXT    NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive')),
    created_at     TIMESTAMP NOT NULL
);

CREATE TABLE products (
    product_id        INTEGER PRIMARY KEY,
    sku               TEXT    NOT NULL UNIQUE,
    name              TEXT    NOT NULL,
    category          TEXT    NOT NULL,
    unit_price_paise  INTEGER NOT NULL CHECK (unit_price_paise > 0),
    is_active         BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE warehouses (
    warehouse_id  INTEGER PRIMARY KEY,
    code          TEXT NOT NULL UNIQUE,
    name          TEXT NOT NULL,
    city          TEXT NOT NULL
);

CREATE TABLE orders (
    order_id        INTEGER PRIMARY KEY,
    customer_id     INTEGER NOT NULL REFERENCES customers (customer_id),
    warehouse_id    INTEGER NOT NULL REFERENCES warehouses (warehouse_id),
    status          TEXT    NOT NULL CHECK (status IN
                      ('placed','paid','picking','packed','shipped','delivered','cancelled','returned')),
    payment_method  TEXT    NOT NULL CHECK (payment_method IN ('upi','card','cod','netbanking')),
    total_paise     INTEGER NOT NULL CHECK (total_paise >= 0),
    ordered_at      TIMESTAMP NOT NULL,
    updated_at      TIMESTAMP NOT NULL
);

CREATE TABLE order_items (
    order_id          INTEGER NOT NULL REFERENCES orders (order_id),
    line_no           INTEGER NOT NULL,
    product_id        INTEGER NOT NULL REFERENCES products (product_id),
    quantity          INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_paise  INTEGER NOT NULL CHECK (unit_price_paise > 0),   -- price at the time of sale, not today's
    discount_pct      INTEGER NOT NULL DEFAULT 0 CHECK (discount_pct BETWEEN 0 AND 100),
    PRIMARY KEY (order_id, line_no)
);

CREATE TABLE inventory (
    warehouse_id  INTEGER NOT NULL REFERENCES warehouses (warehouse_id),
    product_id    INTEGER NOT NULL REFERENCES products (product_id),
    on_hand       INTEGER NOT NULL CHECK (on_hand >= 0),
    reserved      INTEGER NOT NULL DEFAULT 0 CHECK (reserved >= 0),
    updated_at    TIMESTAMP NOT NULL,
    PRIMARY KEY (warehouse_id, product_id),
    CHECK (reserved <= on_hand)               -- the database itself refuses to oversell
);

-- Indexes answer real questions. Each one below names the question it exists for.
CREATE INDEX ix_orders_customer   ON orders (customer_id, ordered_at);     -- "show this customer's orders"
CREATE INDEX ix_orders_status     ON orders (status, ordered_at);          -- "what is stuck in picking?"
CREATE INDEX ix_items_product     ON order_items (product_id);             -- "who bought this product?"
