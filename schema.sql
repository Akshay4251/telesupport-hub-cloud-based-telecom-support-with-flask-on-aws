-- ============================================================
--  TeleSupport Hub – MySQL Schema
--  Run this in MySQL Workbench after connecting to your RDS
-- ============================================================

CREATE DATABASE IF NOT EXISTS telesupport_db;
USE telesupport_db;

-- ── 1. Customers ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS customers (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(100)        NOT NULL,
    mobile     VARCHAR(15)         NOT NULL,
    email      VARCHAR(100) UNIQUE NOT NULL,
    password   VARCHAR(256)        NOT NULL,
    address    TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── 2. Purchases ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS purchases (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    customer_id   INT          NOT NULL,
    service_name  VARCHAR(100) NOT NULL,
    purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
);

-- ── 3. Tickets ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tickets (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT          NOT NULL,
    description TEXT         NOT NULL,
    plan_type   VARCHAR(50),
    priority    ENUM('High','Medium','Low') DEFAULT 'Medium',
    status      VARCHAR(20) DEFAULT 'Open',
    date_raised TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE CASCADE
);

-- ── Sample Data ───────────────────────────────────────────────
-- Passwords are SHA-256 of 'Test@123'
INSERT INTO customers (name, mobile, email, password, address) VALUES
('Rahul Sharma',  '9876543210', 'rahul@example.com',  SHA2('Test@123',256), 'Mumbai, Maharashtra'),
('Priya Patel',   '9123456789', 'priya@example.com',  SHA2('Test@123',256), 'Pune, Maharashtra'),
('Amit Desai',    '9001234567', 'amit@example.com',   SHA2('Test@123',256), 'Nagpur, Maharashtra');

INSERT INTO purchases (customer_id, service_name) VALUES
(1, 'Premium Plan - ₹699/month'),
(1, 'Data Booster 5GB - ₹99'),
(2, 'Standard Plan - ₹399/month'),
(3, 'Basic Plan - ₹199/month');

INSERT INTO tickets (customer_id, description, plan_type, priority, status) VALUES
(1, 'Internet speed is very slow since morning.', 'Premium Plan', 'High',   'Open'),
(2, 'Unable to make international calls.',        'Standard Plan','Medium', 'In Progress'),
(3, 'Need to upgrade my current plan.',           'Basic Plan',   'Low',    'Resolved');