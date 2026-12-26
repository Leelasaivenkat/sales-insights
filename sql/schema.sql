PRAGMA foreign_keys = ON;
CREATE TABLE products (
    sku TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL
);
CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    order_date TEXT NOT NULL,
    region TEXT NOT NULL,
    channel TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('Completed','Cancelled'))
);
CREATE TABLE order_lines (
    line_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    sku TEXT NOT NULL REFERENCES products(sku),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_paise INTEGER NOT NULL CHECK (unit_price_paise > 0),
    unit_discount_paise INTEGER NOT NULL CHECK (unit_discount_paise >= 0 AND unit_discount_paise < unit_price_paise),
    unit_cost_paise INTEGER NOT NULL CHECK (unit_cost_paise >= 0),
    fulfillment_unit_paise INTEGER NOT NULL CHECK (fulfillment_unit_paise >= 0),
    fee_unit_paise INTEGER NOT NULL CHECK (fee_unit_paise >= 0)
);
CREATE TABLE returns (
    return_id TEXT PRIMARY KEY,
    line_id TEXT NOT NULL REFERENCES order_lines(line_id),
    return_date TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    reason TEXT NOT NULL,
    resalable INTEGER NOT NULL CHECK (resalable IN (0,1)),
    handling_unit_paise INTEGER NOT NULL CHECK (handling_unit_paise >= 0)
);
CREATE INDEX ix_orders_date ON orders(order_date);
CREATE INDEX ix_lines_order ON order_lines(order_id);
CREATE INDEX ix_returns_line ON returns(line_id);
