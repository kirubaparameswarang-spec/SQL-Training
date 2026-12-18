-- QUERY 1: Create Customers table
CREATE TABLE customers (
    id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL
);

-- QUERY 2: Create Orders table
CREATE TABLE orders (
    id INT PRIMARY KEY,
    customer_id INT REFERENCES customers(id),
    amount NUMERIC(10,2) NOT NULL,
    ordered_at DATE NOT NULL
);

-- QUERY 3: Create Products table with JSONB
CREATE TABLE products (
    id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    attrs JSONB
);

-- QUERY 4: Insert customers
INSERT INTO customers (id, name, city) VALUES
(1, 'Arun', 'Chennai'),
(2, 'Priya', 'Mumbai'),
(3, 'Rahul', 'Chennai'),
(4, 'Divya', 'Bangalore');

-- QUERY 5: Insert original orders and 6 additional orders
INSERT INTO orders (id, customer_id, amount, ordered_at) VALUES
(101, 1, 700, '2026-01-05'),
(102, 1, 600, '2026-02-10'),
(103, 2, 300, '2026-01-20'),
(104, 2, 800, '2026-03-05'),
(105, 3, 1200, '2026-02-15'),
(106, 3, 450, '2026-03-10'),
(107, 1, 900, '2026-03-20'),
(108, 2, 500, '2026-04-01'),
(109, 3, 650, '2026-04-10');

-- QUERY 6: Insert products with JSONB attributes
INSERT INTO products (id, name, attrs) VALUES
(1, 'Laptop A', '{"brand":"Dell","ram":16}'),
(2, 'Laptop B', '{"brand":"HP","ram":8}');

-- QUERY 7: Total sales per customer above 1000
SELECT
    c.id,
    c.name,
    SUM(o.amount) AS total_sales
FROM customers c
JOIN orders o ON c.id = o.customer_id
GROUP BY c.id, c.name
HAVING SUM(o.amount) > 1000
ORDER BY total_sales DESC;

-- QUERY 8: Customers who have never ordered
SELECT
    c.id,
    c.name,
    c.city
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
WHERE o.id IS NULL;

-- QUERY 9: Top customer per city using CTE
WITH customer_sales AS (
    SELECT
        c.id,
        c.name,
        c.city,
        COALESCE(SUM(o.amount), 0) AS total_sales
    FROM customers c
    LEFT JOIN orders o ON c.id = o.customer_id
    GROUP BY c.id, c.name, c.city
),
ranked_customers AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY city
            ORDER BY total_sales DESC, id
        ) AS city_rank
    FROM customer_sales
)
SELECT id, name, city, total_sales
FROM ranked_customers
WHERE city_rank = 1
ORDER BY city;

-- QUERY 10: Rank orders per customer using ROW_NUMBER()
SELECT
    customer_id,
    id AS order_id,
    amount,
    ROW_NUMBER() OVER (
        PARTITION BY customer_id
        ORDER BY amount DESC
    ) AS order_rank
FROM orders
ORDER BY customer_id, order_rank;

-- QUERY 11: Show previous order amount using LAG()
SELECT
    customer_id,
    id AS order_id,
    ordered_at,
    amount,
    LAG(amount) OVER (
        PARTITION BY customer_id
        ORDER BY ordered_at, id
    ) AS previous_order_amount
FROM orders
ORDER BY customer_id, ordered_at;

-- QUERY 12: Find Dell products using JSONB containment
SELECT id, name, attrs
FROM products
WHERE attrs @> '{"brand":"Dell"}';

-- QUERY 13: Extract RAM value from JSONB
SELECT
    id,
    name,
    attrs ->> 'ram' AS ram
FROM products;
