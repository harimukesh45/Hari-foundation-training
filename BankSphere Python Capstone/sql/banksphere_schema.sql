-- Sprint 1: BankSphereDB Schema & Sample Data (MySQL 8)
DROP DATABASE IF EXISTS BankSphereDB;
CREATE DATABASE BankSphereDB;
USE BankSphereDB;

-- 1. Customer Table
CREATE TABLE Customer (
    CustomerID INT AUTO_INCREMENT PRIMARY KEY,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    NationalID VARCHAR(30) NOT NULL UNIQUE
);

-- 2. Account Table
CREATE TABLE Account (
    AccountID INT AUTO_INCREMENT PRIMARY KEY,
    CustomerID INT NOT NULL,
    AccountType VARCHAR(20) NOT NULL,
    Balance DECIMAL(15,2) NOT NULL DEFAULT 0.00 CHECK (Balance >= 0),
    OpenedDate DATE NOT NULL,
    Status VARCHAR(20) NOT NULL DEFAULT 'Active',
    CONSTRAINT fk_account_customer FOREIGN KEY (CustomerID) REFERENCES Customer(CustomerID) ON DELETE CASCADE
);

-- 3. Transaction Table
CREATE TABLE `Transaction` (
    TransactionID INT AUTO_INCREMENT PRIMARY KEY,
    AccountID INT NOT NULL,
    TransactionType VARCHAR(20) NOT NULL,
    Amount DECIMAL(15,2) NOT NULL CHECK (Amount > 0),
    TransactionDate DATETIME NOT NULL,
    RelatedAccountID INT NULL,
    CONSTRAINT fk_transaction_account FOREIGN KEY (AccountID) REFERENCES Account(AccountID) ON DELETE CASCADE
);

-- 4. Branch Table
CREATE TABLE Branch (
    BranchID INT AUTO_INCREMENT PRIMARY KEY,
    BranchName VARCHAR(100) NOT NULL,
    City VARCHAR(50) NOT NULL
);

-- 5. Card Table
CREATE TABLE Card (
    CardID INT AUTO_INCREMENT PRIMARY KEY,
    AccountID INT NOT NULL,
    CardNumberMasked VARCHAR(20) NOT NULL,
    ExpiryDate DATE NOT NULL,
    Status VARCHAR(20) NOT NULL DEFAULT 'Active',
    CONSTRAINT fk_card_account FOREIGN KEY (AccountID) REFERENCES Account(AccountID) ON DELETE CASCADE
);

-- 6. FraudFlag Table
CREATE TABLE FraudFlag (
    FlagID INT AUTO_INCREMENT PRIMARY KEY,
    TransactionID INT NOT NULL,
    Reason VARCHAR(200) NOT NULL,
    FlaggedOn DATETIME NOT NULL,
    Reviewed BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT fk_fraudflag_transaction FOREIGN KEY (TransactionID) REFERENCES `Transaction`(TransactionID) ON DELETE CASCADE
);

-- Insert 10 Sample Rows into Customer
INSERT INTO Customer (FirstName, LastName, Email, NationalID) VALUES
('Aarav', 'Sharma', 'aarav.sharma@example.com', 'NID100001'),
('Priya', 'Patel', 'priya.patel@example.com', 'NID100002'),
('Rohan', 'Verma', 'rohan.verma@example.com', 'NID100003'),
('Ananya', 'Reddy', 'ananya.reddy@example.com', 'NID100004'),
('Vikram', 'Nair', 'vikram.nair@example.com', 'NID100005'),
('Meera', 'Iyer', 'meera.iyer@example.com', 'NID100006'),
('Karthik', 'Menon', 'karthik.menon@example.com', 'NID100007'),
('Sneha', 'Gupta', 'sneha.gupta@example.com', 'NID100008'),
('Aditya', 'Joshi', 'aditya.joshi@example.com', 'NID100009'),
('Kavya', 'Rao', 'kavya.rao@example.com', 'NID100010');

-- Insert 10 Sample Rows into Account
INSERT INTO Account (CustomerID, AccountType, Balance, OpenedDate, Status) VALUES
(1, 'Savings', 15000.00, '2023-01-15', 'Active'),
(2, 'Checking', 8500.50, '2023-02-20', 'Active'),
(3, 'Savings', 42000.00, '2023-03-10', 'Active'),
(4, 'Checking', 3200.75, '2023-04-05', 'Frozen'),
(5, 'Savings', 19800.00, '2023-05-12', 'Active'),
(6, 'Checking', 5400.00, '2023-06-18', 'Active'),
(7, 'Savings', 76000.00, '2023-07-22', 'Active'),
(8, 'Checking', 1200.00, '2023-08-30', 'Active'),
(9, 'Savings', 0.00, '2023-09-14', 'Closed'),
(10, 'Checking', 27500.25, '2023-10-01', 'Active');

-- Insert 10 Sample Rows into Transaction
INSERT INTO `Transaction` (AccountID, TransactionType, Amount, TransactionDate, RelatedAccountID) VALUES
(1, 'Deposit', 5000.00, '2025-01-05 10:15:00', NULL),
(2, 'Withdrawal', 1200.00, '2025-01-06 14:20:00', NULL),
(3, 'Transfer', 3500.00, '2025-01-07 09:45:00', 1),
(5, 'Deposit', 8000.00, '2025-01-08 16:10:00', NULL),
(6, 'Withdrawal', 950.00, '2025-01-09 11:30:00', NULL),
(7, 'Transfer', 15000.00, '2025-01-10 13:05:00', 2),
(8, 'Deposit', 2500.00, '2025-01-11 17:40:00', NULL),
(10, 'Withdrawal', 4000.00, '2025-01-12 08:50:00', NULL),
(1, 'Transfer', 2000.00, '2025-01-13 12:15:00', 5),
(3, 'Withdrawal', 6000.00, '2025-01-14 15:25:00', NULL);

-- Insert 10 Sample Rows into Branch
INSERT INTO Branch (BranchName, City) VALUES
('BankSphere Central', 'Mumbai'),
('BankSphere Tech Park', 'Bengaluru'),
('BankSphere Marina', 'Chennai'),
('BankSphere Cyberabad', 'Hyderabad'),
('BankSphere Connaught', 'New Delhi'),
('BankSphere Salt Lake', 'Kolkata'),
('BankSphere Koregaon', 'Pune'),
('BankSphere SG Highway', 'Ahmedabad'),
('BankSphere MG Road', 'Kochi'),
('BankSphere Nellore Main', 'Nellore');

-- Insert 10 Sample Rows into Card
INSERT INTO Card (AccountID, CardNumberMasked, ExpiryDate, Status) VALUES
(1, '**** **** **** 4821', '2028-05-31', 'Active'),
(2, '**** **** **** 1934', '2027-08-31', 'Active'),
(3, '**** **** **** 7742', '2029-01-31', 'Active'),
(4, '**** **** **** 6019', '2026-12-31', 'Blocked'),
(5, '**** **** **** 3385', '2028-11-30', 'Active'),
(6, '**** **** **** 9120', '2024-06-30', 'Expired'),
(7, '**** **** **** 5567', '2029-09-30', 'Active'),
(8, '**** **** **** 8403', '2027-03-31', 'Active'),
(9, '**** **** **** 2298', '2025-04-30', 'Blocked'),
(10, '**** **** **** 6714', '2028-07-31', 'Active');

-- Insert 10 Sample Rows into FraudFlag
INSERT INTO FraudFlag (TransactionID, Reason, FlaggedOn, Reviewed) VALUES
(3, 'High-value cross-account transfer', '2025-01-07 09:46:00', TRUE),
(6, 'Large transfer exceeding daily threshold', '2025-01-10 13:06:00', FALSE),
(10, 'Unusual ATM withdrawal location', '2025-01-14 15:26:00', FALSE),
(2, 'Multiple rapid withdrawal attempts', '2025-01-06 14:22:00', TRUE),
(8, 'Off-hours high-amount withdrawal', '2025-01-12 08:52:00', FALSE),
(9, 'New recipient transfer flagged', '2025-01-13 12:16:00', FALSE),
(4, 'Sudden deposit spike above baseline', '2025-01-08 16:12:00', TRUE),
(5, 'Merchant category anomaly', '2025-01-09 11:32:00', FALSE),
(1, 'Initial large cash deposit verification', '2025-01-05 10:17:00', TRUE),
(7, 'Velocity check triggered on deposit', '2025-01-11 17:42:00', FALSE);
