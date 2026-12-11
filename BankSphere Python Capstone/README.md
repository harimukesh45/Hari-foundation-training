# BankSphere – Banking Management System

A Python-based console banking application backed by MySQL 8, designed to manage customers, bank accounts, financial transactions, payment cards, and fraud monitoring through a structured relational database.

## Project Overview

BankSphere is a digital banking management system developed to simplify and manage essential banking operations. The application provides a structured approach to customer and account management, transaction processing, card management, and suspicious transaction monitoring.

The system uses Python for application development and MySQL 8 for persistent data storage, ensuring organized data management and relational integrity.

## Key Features

- **Customer Management:** Maintain customer information, including personal details, email addresses, and national identification numbers.
- **Branch Management:** Store and manage bank branch information.
- **Account Management:** Create and manage customer accounts, account types, balances, and account statuses.
- **Transaction Management:** Support deposits, withdrawals, and fund transfers with transaction records.
- **Card Management:** Maintain payment card details, expiry dates, and card statuses.
- **Fraud Monitoring:** Identify and flag suspicious transactions with reasons and review status.
- **Account Validation:** Enforce balance constraints and maintain data consistency.
- **Unit Testing:** Validate application functionality using Python's built-in unittest framework.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| MySQL 8 | Relational database management |
| SQL | Database schema and queries |
| unittest | Unit testing |

## Database Design

The project uses a relational database named **BankSphereDB**, consisting of six tables.

| Table Name | Description |
|---|---|
| Customer | Stores customer information |
| Branch | Stores bank branch details |
| Account | Maintains customer account information |
| Transaction | Records financial transactions |
| Card | Manages payment card information |
| FraudFlag | Stores suspicious transaction alerts |

### Database Relationships

- Customer → Account (One-to-Many)
- Branch → Account (One-to-Many)
- Account → Card (One-to-Many)
- Account → Transaction (One-to-Many)
- Transaction → FraudFlag (One-to-Many)
- Account → Transaction (Logical relationship through RelatedAccountID)

**Database:** MySQL 8  
**Total Tables:** 6  
**Foreign Keys:** 5  
**Logical Relationships:** 1

## Project Structure

```text
BankSphere/
│
├── config/
│   └── db.properties
│
├── sql/
│   └── banksphere_schema.sql
│
├── tests/
│   └── Unit test files
│
├── main/
│   └── main_module.py
│
├── requirements.txt
└── README.md
```

## Prerequisites

Before running the application, ensure that the following are installed:

- Python 3.x
- MySQL Server 8.0
- MySQL Command Line Client
- pip (Python package manager)

## Setup & Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd BankSphere
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the MySQL Database

Execute the SQL schema script using MySQL 8:

```bash
mysql -u root -p < sql/banksphere_schema.sql
```

Enter your MySQL password when prompted.

### 4. Configure Database Credentials

Update the database connection details in:

```text
config/db.properties
```

Provide the appropriate MySQL hostname, port, username, password, and database configuration according to the application's connection settings.

## Running the Application

Start the BankSphere console application from the project root directory:

```bash
python -m main.main_module
```

Follow the console instructions to interact with the banking system.

## Running Unit Tests

Execute the following command to discover and run the unit tests:

```bash
python -m unittest discover -s tests
```

The unittest framework executes the available test cases and reports their results in the terminal.

## Data Integrity & Constraints

The database incorporates the following constraints:

- Primary keys to uniquely identify records.
- Foreign keys to maintain relationships between tables.
- Unique constraints for customer email and national identification numbers.
- Balance validation to prevent negative account balances.
- Transaction amount validation to ensure positive transaction values.
- Default account and card statuses.
- Cascading deletion for selected dependent records.

## Future Enhancements

- Role-based authentication and authorization.
- Enhanced transaction monitoring and fraud detection.
- Transaction history and downloadable account statements.
- Improved reporting and analytics.
- Integration with a graphical user interface.

## License

This project is developed for educational and academic purposes.