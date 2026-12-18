DROP TABLE IF EXISTS constraint_employees;
DROP TABLE IF EXISTS constraint_departments;
-- 1. Parent table
CREATE TABLE constraint_departments (
    id INT PRIMARY KEY
);

INSERT INTO constraint_departments VALUES (1);

-- 2. Table with required constraints
CREATE TABLE constraint_employees (
    id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE,
    department_id INT REFERENCES constraint_departments(id),
    age INT CHECK (age >= 18)
);

-- 3. Valid record
INSERT INTO constraint_employees
VALUES (1, 'Arun', 'arun@example.com', 1, 25);

-- 4. NOT NULL violation
INSERT INTO constraint_employees
VALUES (2, NULL, 'null@example.com', 1, 25);

-- 5. UNIQUE violation
INSERT INTO constraint_employees
VALUES (3, 'Rahul', 'arun@example.com', 1, 30);

-- 6. FOREIGN KEY violation
INSERT INTO constraint_employees
VALUES (4, 'Priya', 'priya@example.com', 999, 28);

-- 7. CHECK violation
INSERT INTO constraint_employees
VALUES (5, 'Divya', 'divya@example.com', 1, 15);

-- 8. Display valid records
SELECT * FROM constraint_employees;