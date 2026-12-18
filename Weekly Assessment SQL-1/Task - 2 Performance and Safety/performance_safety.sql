-- 1. Create table
CREATE TABLE performance_orders (
    id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL,
    amount NUMERIC(10,2),
    status VARCHAR(20)
);

-- 2. Insert 200,000 records
INSERT INTO performance_orders (customer_id, amount, status)
SELECT
    (n % 10000) + 1,
    (n % 5000) + 100,
    CASE WHEN n % 2 = 0 THEN 'completed' ELSE 'pending' END
FROM generate_series(1, 200000) AS n;

-- 3. Performance before index
EXPLAIN ANALYZE
SELECT *
FROM performance_orders
WHERE customer_id = 5000;

-- Before index execution time: 25.951 ms

-- 4. Create index
CREATE INDEX idx_performance_orders_customer
ON performance_orders(customer_id);

-- 5. Performance after index
EXPLAIN ANALYZE
SELECT *
FROM performance_orders
WHERE customer_id = 5000;

-- After index execution time: 0.340 ms
-- Scan type: Bitmap Heap Scan