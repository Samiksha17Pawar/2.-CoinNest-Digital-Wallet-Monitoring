
# CoinNest – Digital Wallet Transaction Monitoring System

**Case Study 12 | Variant B | MCA 2026–28**

CoinNest is a Python-based digital wallet transaction monitoring system developed for a fictional digital wallet company based in Bengaluru. It uses SQLite to store wallet data, Pandas to clean and analyse transaction records, and SQL to monitor payment performance and identify suspicious activity.

## 1. Project Objectives

The project addresses the following requirements:

- Store customer, account, transaction, merchant and fraud alert information in a relational database.
- Maintain a database structure normalised to Third Normal Form (3NF).
- Perform CRUD operations through a menu-driven Python CLI.
- Retry failed payments using a decorator that logs every attempt.
- Clean and analyse transaction data using Pandas.
- Fetch foreign exchange rates from the Frankfurter API and convert foreign-currency values to INR.
- Analyse daily payment success and failure rates for each payment method.
- Use SQL queries, views, indexes and query plans for analysis and performance comparison.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| SQLite | Relational database |
| Pandas | Data cleaning and analysis |
| Requests | API integration |
| Frankfurter API | Foreign exchange rates |
| python-dotenv | Environment configuration |
| Pytest | Automated testing |
| Flake8 | Code quality checking |
| Logging | Application and ETL logs |
| Git and GitHub | Version control |

## 3. Project Structure

```text
CoinNest/
│
├── main.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── CoinNest_Final_Project_Report.pdf
│
├── src/
│   └── coinnest/
│       ├── __init__.py
│       ├── auth.py
│       ├── config.py
│       ├── database.py
│       ├── repository.py
│       ├── seed.py
│       ├── retry.py
│       ├── etl.py
│       ├── analysis.py
│       └── logging_config.py
│
├── sql/
│   ├── schema.sql
│   └── queries.sql
│
├── data/
│   ├── raw/
│   └── processed/
│
├── tests/
│
├── reports/
│
└── logs/
```

*The project may also contain supporting screenshots, generated data and verification evidence.*

## 4. Database Design

The SQLite database uses related tables to organise wallet information and maintain data integrity.

Main tables:

1. **Customers** – Stores customer details.
2. **Accounts** – Stores wallet account information.
3. **Transactions** – Stores payment transaction details.
4. **Merchants** – Stores merchant information.
5. **Fraud Alerts** – Stores alerts related to suspicious transactions.

Supporting tables are used for payment methods, payment attempts and exchange rates.

The database uses primary keys, foreign keys, UNIQUE constraints and CHECK constraints. Foreign key enforcement is enabled through SQLite.

## 5. Installation and Setup (macOS)

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd CoinNest
```

### Step 2: Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create your local environment file:

```bash
cp .env.example .env
```

Use the locally configured environment values when prompted by the application. Keep `.env` private and do not commit it to Git.

### Step 5: Run the application

```bash
export PYTHONPATH="$PWD/src"
python3 main.py
```

## 6. Main Features

### A. Menu-Driven CLI

The application provides a command-line interface for managing wallet data. It supports database operations such as adding, viewing, updating and deleting records.

### B. Failed Payment Retry

A Python decorator is used to retry failed payment operations. Each attempt is recorded through the logging system.

### C. Pandas Data Cleaning

The project processes more than 1,000 transaction records. Cleaning operations include:

- Removing duplicate transaction references.
- Handling invalid or negative amounts.
- Standardising currency codes.
- Converting transaction dates into a consistent format.
- Creating additional columns for analysis.

### D. Foreign Exchange Integration

The Frankfurter API provides exchange-rate information. The ETL process uses these rates to convert foreign-currency transaction amounts into INR.

A fallback exchange-rate dataset is also available for situations where the API cannot be reached.

### E. SQL Analysis

SQL queries are used for:

- Joining related database tables.
- Calculating transaction summaries.
- Using Common Table Expressions (CTEs).
- Applying window functions.
- Analysing daily payment success and failure rates.
- Comparing query execution plans before and after adding an index.

### F. ETL Pipeline

The ETL pipeline follows three stages:

1. **Extract:** Read transaction data and retrieve exchange rates.
2. **Transform:** Clean, standardise and prepare records using Pandas.
3. **Load:** Insert processed records into SQLite while avoiding duplicate entries.

The pipeline is designed to be rerun without repeatedly inserting the same imported records.

## 7. Testing and Code Quality

Automated tests are written using Pytest. The tests use fixtures and an in-memory SQLite database to verify application functionality.

Run the tests:

```bash
python3 -m pytest -v
```

Run Flake8:

```bash
python3 -m flake8 src tests
```

The project also uses Python logging to record application activity and ETL execution details in log files and the console.

## 8. Project Verification

The project was checked for:

- Database integrity and foreign key consistency.
- Successful creation of synthetic customer and transaction records.
- CRUD operations and failed-payment retry functionality.
- ETL rerun behaviour and duplicate prevention.
- SQL and Pandas analytical result consistency.
- Query execution plan comparison.
- Automated test execution and code quality checks.

Supporting screenshots and verification evidence are available in the project folders.

## 9. Limitations

- The project uses synthetic customer and transaction data.
- It is an academic CLI-based prototype, not a production digital wallet.
- Fraud alerts demonstrate basic monitoring rather than a production-grade fraud detection model.
- Exchange-rate availability depends on the external Frankfurter API or the included fallback data.

## 10. Final Project Report

The final project report is available in:

`CoinNest_Final_Project_Report.pdf`

It describes the project overview, database design, implementation, analysis, testing and results.

## 11. AI Tool Disclosure

AI tools were used as development assistance during parts of the project, including planning, debugging and documentation. The project implementation, execution, testing and verification were reviewed as part of the development process.

---

**Project:** CoinNest – Digital Wallet Transaction Monitoring System  
**Case Study:** 12 – Variant B  
**Location:** Bengaluru  
**Course:** MCA 2026–28
