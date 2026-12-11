# CoinNest – Transaction Monitoring System

**MCA 2026–28 | Programming with Python & Relational Database | Case Study No. 12 (CoinNest, Bengaluru)**

- **Student Name:** Samiksha Pawar
- **Roll Number:** 150097926019
- **Programme:** MCA (2026–28)
- **Institution:** [PLACEHOLDER: College / Institute Name], [PLACEHOLDER: University Name]
- **Faculty Guide:** [PLACEHOLDER: Faculty Guide Name]
- **Submission Date:** [PLACEHOLDER: Submission Date]

---

## Student Declaration

I, Samiksha Pawar (Roll Number: 150097926019), hereby declare that the project report titled "CoinNest – Transaction Monitoring System" submitted in partial fulfilment of the requirements for the degree of Master of Computer Applications (MCA), Academic Year 2026–28, under the subject Programming with Python & Relational Database (Case Study No. 12), is a genuine record of work carried out by me.

The database schema, Python modules, ETL pipeline, SQL analytics, and automated test results presented in this report reflect the actual implemented system. Synthetic data generated via Faker is used exclusively; no real customer or financial records are included. AI-assisted development tools were used during implementation and verification, and every module has been reviewed, executed, and understood by me.

Place: Bengaluru / [PLACEHOLDER: City]
Date: [PLACEHOLDER: Submission Date]

Signature of Student:
Samiksha Pawar
Roll Number: 150097926019

## Certificate

This is to certify that the project work entitled "CoinNest – Transaction Monitoring System" (Case Study No. 12 – CoinNest, Bengaluru) has been bonafide carried out by Samiksha Pawar (Roll Number: 150097926019), student of MCA (2026–28), in partial fulfilment of the subject Programming with Python & Relational Database at [PLACEHOLDER: College / Institute Name], affiliated to [PLACEHOLDER: University Name].

The project demonstrates relational database normalization (3NF), Python OOP CLI development, failed-payment retry logging using decorators, Pandas ETL data cleaning, Frankfurter API currency conversion, SQL analytics, and automated pytest/flake8 verification.

Faculty Guide:
[PLACEHOLDER: Faculty Guide Name & Designation]

Head of Department:
[PLACEHOLDER: HOD Name & Department]

Date: [PLACEHOLDER: Submission Date]
College Seal: [PLACEHOLDER: Institution Stamp]

## Acknowledgement

I express my sincere gratitude to my faculty guide, [PLACEHOLDER: Faculty Guide Name], and the Department of Computer Applications at [PLACEHOLDER: College / Institute Name] for their guidance and support throughout the MCA 2026–28 Programming with Python & Relational Database coursework.

I also thank the open-source Python ecosystem—specifically SQLite, Pandas, Requests, Faker, python-dotenv, pytest, and Flake8—and the Frankfurter exchange-rate API, which enabled the implementation and verification of this transaction monitoring system.

## Abstract

CoinNest – Transaction Monitoring System is a modular Python 3 and SQLite command-line application developed for Case Study No. 12 (CoinNest, Bengaluru). Digital wallet platforms that rely on flat files face duplicate transaction debits, untracked payment retries, inconsistent currency codes, and delayed visibility into payment failures and suspicious activity.

The system implements a Third Normal Form (3NF) SQLite relational schema with eight core tables (customers, accounts, merchants, payment_methods, exchange_rates, transactions, payment_attempts, fraud_alerts), an idempotent ETL staging table (imported_transactions), and strict foreign-key enforcement (PRAGMA foreign_keys = ON). A menu-driven Object-Oriented CLI provides admin authentication, parameterised CRUD operations, atomic commit/rollback handling, and a @retry_failed_payment decorator that logs every payment attempt.

At official case-study scale, the seeder generates 10,000 Bengaluru customers and 30,000 monthly transactions in 0.41 seconds, alongside 29,358 payment attempts and 748 fraud alerts. The Pandas ETL pipeline cleans 1,225 dirty CSV records down to 857 valid rows, fetches INR conversion rates from the Frankfurter API with CSV fallback, and loads SQLite without duplicates across reruns. The daily_payment_method_rates SQL view answers the official business question and matches Pandas calculations across all 155 date/method groups. All 17 pytest tests and strict Flake8 checks pass with zero errors.

## 1. Introduction

Digital wallet platforms process high volumes of daily retail payments across heterogeneous channels such as UPI, debit cards, credit cards, net banking, and wallet balances. Maintaining these records reliably requires relational data integrity, deterministic retry auditing, automated data cleaning for external feeds, and accurate operational analytics.

CoinNest – Transaction Monitoring System addresses these requirements using Python 3 and SQLite 3. The application is structured as an installable package (src/coinnest/) driven by a terminal dashboard (main.py) and validated by an automated pytest suite and Flake8 linter.

## 2. Problem Statement

CoinNest, a Bengaluru-based digital wallet provider, previously tracked wallet payments in flat files. Flat-file storage introduces four operational risks: (1) duplicate transaction references and negative amounts corrupting ledger totals, (2) payment retries overwriting prior failure history instead of auditing every attempt, (3) inconsistent currency codes and mixed date formats breaking foreign-currency INR reconciliation, and (4) slow full-table scans when computing daily payment-method success and failure rates.

## 3. Project Objectives

The primary objectives of the project are:
• Design and normalize a 3NF SQLite database with primary keys, foreign keys, UNIQUE, and CHECK constraints.
• Build a modular, authenticated, menu-driven Python OOP CLI using parameterised SQL queries and commit/rollback safety.
• Implement a @retry_failed_payment Python decorator that logs every payment attempt in payment_attempts.
• Demonstrate official case-study scale with 10,000 Bengaluru customers and 30,000 monthly transactions.
• Build a rerunnable Pandas ETL pipeline with Frankfurter API INR conversion and CSV fallback.
• Answer the official business question via SQL views, CTEs, window functions, and index query-plan analysis, cross-checked against Pandas.

## 4. Scope of the Project

The project covers backend database design, CLI administration, synthetic data generation, ETL processing, SQL/Pandas analytics, and automated testing on macOS. In accordance with case-study constraints, it remains a local Python + SQLite CLI application using synthetic Faker data and does not expose a web interface or external cloud database.

## 5. Case Study Overview – CoinNest

Case Study No. 12 models CoinNest, a digital wallet operating in Bengaluru. The operational workload represents 10,000 registered customers, 10,000 wallet accounts, 25 Bengaluru merchants across 5 categories (Retail, Food, Travel, Entertainment, Utilities), 5 payment methods (UPI, Debit Card, Credit Card, Net Banking, Wallet), and 30,000 monthly transactions across INR, USD, EUR, and GBP.

## 6. Functional and Non-Functional Requirements

| ID | Requirement | Implementation Module |
| --- | --- | --- |
| FR-1 | Admin login with attempt limit and masked password | src/coinnest/auth.py |
| FR-2 | Customer CRUD (Create, Read, Update, Delete) | src/coinnest/repository.py |
| FR-3 | Seed 10,000 customers & 30,000 monthly transactions | src/coinnest/seed.py |
| FR-4 | Retry failed payments & log every attempt | src/coinnest/retry.py |
| FR-5 | Clean dirty CSV & convert FX to INR via API/CSV | src/coinnest/etl.py |
| FR-6 | Daily payment-method success/failure rates & index plan | src/coinnest/analysis.py |
| NFR-1 | 3NF schema with PRAGMA foreign_keys = ON | schema.sql, database.py |
| NFR-2 | Parameterised SQL & atomic commit/rollback | repository.py, etl.py |
| NFR-3 | PEP 8 compliance (Flake8) & automated pytest suite | tests/, pyproject.toml |

## 7. Hardware and Software Requirements

| Category | Specification / Tool | Verified Version / Detail |
| --- | --- | --- |
| Hardware | Apple MacBook Air | Apple Silicon, 16 GB RAM |
| OS | macOS | Darwin (zsh terminal / VS Code) |
| Language | Python 3 (>=3.10) | Python 3.14.6 (.venv) |
| Database | SQLite 3 (stdlib sqlite3) | PRAGMA foreign_keys = ON |
| Libraries | pandas, requests, Faker, python-dotenv | requirements.txt |
| QA Tools | pytest, flake8 | pytest 9.0.3, flake8 >=7.0 |

## 8. Technology Stack

The application is built with Python 3.14.6, SQLite 3, Pandas (>=2.0) for vectorized data cleaning and aggregation, Requests (>=2.31) for Frankfurter API HTTP calls, Faker (>=20.0, en_IN locale) for synthetic Bengaluru data, python-dotenv (>=1.0) for .env configuration, pytest (>=8.0) with in-memory SQLite fixtures, and Flake8 (>=7.0) for PEP 8 linting.

## 9. System Architecture

CoinNest follows a layered modular architecture separating presentation (cli.py, auth.py), business logic and data access (repository.py, retry.py), data engineering (seed.py, etl.py), analytics (analysis.py, sql/analysis_queries.sql), and persistence (database.py, schema.sql).

![Figure 1: CoinNest System Architecture](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/diagrams/01_system_architecture.png)

**Figure 1: CoinNest System Architecture**

![Figure 2: Project Folder Structure](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/01_project_structure.png)

**Figure 2: Project Folder Structure**

## 10. System Workflow

Upon launching main.py, logging is configured to logs/coinnest.log and the administrator is prompted for credentials. After successful PBKDF2 authentication, the 10-option dashboard initializes the SQLite schema and loops until the user selects Logout (0).

![Figure 3: CoinNest Application Workflow](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/diagrams/02_application_workflow.png)

**Figure 3: CoinNest Application Workflow**

## 11. Database Design

The database uses SQLite with foreign-key enforcement enabled on every connection (PRAGMA foreign_keys = ON in both schema.sql and database.connect()). Monetary values are stored as integer minor units (balance_minor_units, amount_minor_units, amount_inr_paise) to avoid floating-point rounding drift.

## 12. ER Diagram

The Entity-Relationship diagram models one-to-many relationships from customers to accounts, accounts/merchants/payment_methods/exchange_rates to transactions, and transactions to payment_attempts and fraud_alerts, plus the imported_transactions staging table.

![Figure 4: CoinNest Entity-Relationship Diagram (3NF SQLite Schema)](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/diagrams/03_er_diagram.png)

**Figure 4: CoinNest Entity-Relationship Diagram (3NF SQLite Schema)**

## 13. Database Schema and Table Descriptions

| Table Name | Primary Key | Purpose & Key Constraints |
| --- | --- | --- |
| customers | customer_id | Bengaluru customer profiles; UNIQUE email & phone |
| accounts | account_id | Wallet accounts; FK customer_id, CHECK balance >= 0 |
| merchants | merchant_id | Bengaluru merchants; UNIQUE merchant_name, category |
| payment_methods | payment_method_id | Payment channels (UPI, Cards, Net Banking, Wallet) |
| exchange_rates | exchange_rate_id | Daily FX-to-INR rates; UNIQUE(base, target, date) |
| transactions | transaction_id | Logical payments; CHECK amount > 0, status IN (...) |
| payment_attempts | attempt_id | Child retry log; ON DELETE CASCADE, UNIQUE(txn, attempt) |
| fraud_alerts | fraud_alert_id | Risk alerts; CHECK risk_score BETWEEN 1 AND 100 |
| imported_transactions | transaction_ref | Idempotent ETL staging table (UPSERT target) |

![Figure 5: SQLite Schema Objects (sqlite_master)](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/06_database_schema.png)

**Figure 5: SQLite Schema Objects (sqlite_master)**

![Figure 6: Seeded Database Record Counts (10,000 Customers / 30,000 Transactions)](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/07_seeded_database_counts.png)

**Figure 6: Seeded Database Record Counts (10,000 Customers / 30,000 Transactions)**

## 14. Normalization (1NF, 2NF, 3NF)

• First Normal Form (1NF): Every column holds atomic values and every table has a primary key. Repeating payment attempts and fraud alerts are stored in separate child tables rather than repeating columns.
• Second Normal Form (2NF): All tables use single-column surrogate primary keys (or single-column natural key transaction_ref in staging), eliminating partial-key dependencies.
• Third Normal Form (3NF): Non-key attributes depend only on the primary key. Customer details live in customers (not repeated in accounts or transactions), merchant categories live in merchants, payment method names live in payment_methods, and daily currency rates live in exchange_rates.

## 15. Python Implementation and OOP Concepts

WalletRepository (src/coinnest/repository.py) encapsulates all SQLite database operations over an injected connection object, promoting separation of concerns and enabling in-memory SQLite testing via pytest fixtures. Configuration paths are managed cleanly using pathlib.Path in config.py.

## 16. CLI Menu and Authentication

src/coinnest/auth.py validates administrator credentials stored in .env using PBKDF2-HMAC-SHA256 (200,000 iterations) and constant-time hmac.compare_digest() comparison, allowing up to 3 attempts with masked password input.

![Figure 7: CoinNest CLI Welcome Screen and Admin Login](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/02_cli_login.png)

**Figure 7: CoinNest CLI Welcome Screen and Admin Login**

![Figure 8: Successful Admin Login](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/03_login_success.png)

**Figure 8: Successful Admin Login**

![Figure 9: CoinNest Main Dashboard Menu](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/04_main_menu.png)

**Figure 9: CoinNest Main Dashboard Menu**

## 17. CRUD Operations and Transaction Management

WalletRepository implements parameterised SQL queries (?) for adding, listing, retrieving, updating, and deleting customers, with input validation (email format, 10-digit phone) and explicit commit()/rollback() handling on sqlite3.IntegrityError.

![Figure 10: Customer Management CRUD Operations in CLI](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/05_customer_crud.png)

**Figure 10: Customer Management CRUD Operations in CLI**

## 18. Payment Retry Mechanism using Decorators

The @retry_failed_payment(max_attempts=3, delay_seconds=0) decorator in src/coinnest/retry.py wraps payment execution, passing attempt_number to the inner function and logging every attempt to payment_attempts while atomically updating transactions.status. Already-successful payments are rejected with ValueError.

![Figure 11: Payment Retry Decorator Workflow](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/diagrams/05_payment_retry_workflow.png)

**Figure 11: Payment Retry Decorator Workflow**

![Figure 12: Payment Retry Execution Logging Every Attempt](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/08_payment_retry_attempts.png)

**Figure 12: Payment Retry Execution Logging Every Attempt**

## 19. Pandas Data Cleaning and ETL Pipeline

create_dirty_sample() generates 1,225 raw CSV records containing 25 duplicate transaction_ref rows, negative amounts (-50), inconsistent currency casing/whitespace ('inr', ' eur '), missing dates (''), invalid dates ('invalid-date'), and mixed date formats ('2026/11/DD'). clean_transactions() standardizes strings, parses dates with pd.to_datetime(..., format='mixed', errors='coerce'), drops duplicates and invalid rows, and engineers transaction_date and amount_band (LOW, MEDIUM, HIGH), yielding 857 clean records.

![Figure 13: Pandas ETL and FX Conversion Pipeline](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/diagrams/04_etl_pipeline.png)

**Figure 13: Pandas ETL and FX Conversion Pipeline**

![Figure 14: Raw Dirty Transaction Dataset Before Cleaning](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/09_raw_dirty_dataset.png)

**Figure 14: Raw Dirty Transaction Dataset Before Cleaning**

![Figure 15: Cleaned and Enriched Pandas Output](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/10_pandas_cleaning_output.png)

**Figure 15: Cleaned and Enriched Pandas Output**

## 20. Frankfurter Exchange-Rate API and CSV Fallback

get_conversion_rates() queries the Frankfurter API (https://api.frankfurter.app/latest) using requests with configurable timeout from .env. On network or API failure (RequestException, ValueError, KeyError), it logs a warning and seamlessly loads fallback rates from data/raw/exchange_rates_fallback.csv. Converted amounts are stored in imported_transactions via ON CONFLICT(transaction_ref) DO UPDATE, ensuring reruns add zero duplicates.

![Figure 16: ETL Pipeline Execution Output](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/11_etl_execution.png)

**Figure 16: ETL Pipeline Execution Output**

![Figure 17: Exchange-Rate API Exception Handling and CSV Fallback](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/12_exchange_rate_fallback.png)

**Figure 17: Exchange-Rate API Exception Handling and CSV Fallback**

![Figure 18: ETL Rerun Demonstrating Idempotency (857 Rows Unchanged)](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/13_etl_rerun_idempotent.png)

**Figure 18: ETL Rerun Demonstrating Idempotency (857 Rows Unchanged)**

## 21. SQL Analytics and Business Question

Official Business Question: "What are the daily success and failure rates for each payment method?"
The daily_payment_method_rates SQL view filters WHERE t.status IN ('SUCCESS', 'FAILED') so PENDING transactions are excluded from the denominator, and aggregates logical rows in transactions so retries in payment_attempts never inflate counts. Success rate = 100.0 * successful / total; failure rate = 100.0 * failed / total. Cross-checking against pandas_daily_rates() across all 155 date/method groups confirms 100% count agreement and rate agreement within 0.01% (two .xx5 rows differ by 0.01% due to SQLite half-away-from-zero ROUND() vs NumPy round-half-to-even).

![Figure 19: SQL View Definition (daily_payment_method_rates)](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/14_sql_daily_rates_query.png)

**Figure 19: SQL View Definition (daily_payment_method_rates)**

![Figure 20: Actual SQL View Output (155 Date/Method Groups)](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/15_sql_daily_rates_output.png)

**Figure 20: Actual SQL View Output (155 Date/Method Groups)**

![Figure 21: Pandas Analytics Output (pandas_daily_rates)](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/16_pandas_analytics_output.png)

**Figure 21: Pandas Analytics Output (pandas_daily_rates)**

![Figure 22: SQL vs Pandas Consistency and Rounding Verification](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/17_sql_pandas_consistency.png)

**Figure 22: SQL vs Pandas Consistency and Rounding Verification**

## 22. Indexing and Query Performance Analysis

Filtering transactions by created_at >= '2026-01-01' performs a full table scan without an index. Creating idx_transactions_created_at ON transactions(created_at) converts the plan to an indexed range search.

| State | EXPLAIN QUERY PLAN Output | Access Method |
| --- | --- | --- |
| Before Index | (2, 0, 216, 'SCAN transactions') | Full Table Scan |
| After Index | (3, 0, 204, 'SEARCH transactions USING INDEX idx_transactions_created_at (created_at>?)') | Index Range Scan |

![Figure 23: Query Execution Plan Before Indexing](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/18_query_plan_before_index.png)

**Figure 23: Query Execution Plan Before Indexing**

![Figure 24: Query Execution Plan After Indexing](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/19_query_plan_after_index.png)

**Figure 24: Query Execution Plan After Indexing**

## 23. Testing and Code Quality

The project includes 17 automated pytest tests using in-memory SQLite and temporary-directory fixtures across test_auth.py, test_database.py, test_retry.py, test_etl.py, and test_analytics.py, plus strict Flake8 PEP 8 checks.

| Test Module | Tests | Coverage Summary | Result |
| --- | --- | --- | --- |
| test_auth.py | 3 | Credential validation, rejection, login prompt | 3 PASSED |
| test_database.py | 6 | PRAGMA FK, unique email, CHECK >= 0, view, CRUD, FK rollback | 6 PASSED |
| test_retry.py | 3 | Success retry, exhausted retries, SUCCESS guard | 3 PASSED |
| test_etl.py | 3 | Pandas cleaning, API fallback to CSV, ETL idempotency | 3 PASSED |
| test_analytics.py | 2 | SQL vs Pandas consistency, CTE+RANK, EXPLAIN PLAN | 2 PASSED |

![Figure 25: Pytest Execution Showing All 17 Passing Tests](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/20_pytest_results.png)

**Figure 25: Pytest Execution Showing All 17 Passing Tests**

![Figure 26: Flake8 Strict PEP 8 Check (0 Issues)](/Users/samiksha.pawar/Downloads/coinnest_login_fix/reports/screenshots/21_flake8_results.png)

**Figure 26: Flake8 Strict PEP 8 Check (0 Issues)**

## 24. Results and Dataset Summary

| Metric | Verified Value | Verification Source |
| --- | --- | --- |
| Customers (Bengaluru) | 10,000 | check_db.py / data/coinnest.db |
| Accounts | 10,000 | check_db.py / data/coinnest.db |
| Transactions (1 Month) | 30,000 (seeded in 0.41s) | check_db.py / seed_database() |
| Payment Attempts | 29,358 | check_db.py / data/coinnest.db |
| Fraud Alerts | 748 | check_db.py / data/coinnest.db |
| Merchants / Payment Methods | 25 / 5 | check_db.py / data/coinnest.db |
| Exchange Rates | 92 | check_db.py / data/coinnest.db |
| ETL Raw / Clean Staging Rows | 1,225 raw -> 857 clean | run_etl(use_api=False) x2 |
| Daily Analytics Groups | 155 | verify_daily_rates_consistency() |
| Pytest / Flake8 | 17 passed (0.57s) / 0 issues | pytest -v & flake8 src tests main.py |

## 25. Limitations

• Uses synthetic Faker data and sample historical seed rates rather than live financial feeds.
• Local single-administrator CLI authentication via .env; not designed for concurrent multi-user web access.
• SQLite ROUND(..., 2) uses half-away-from-zero while NumPy/Pandas uses round-half-to-even, creating a 0.01% tie-breaking difference on exact .xx5 percentages.

## 26. Future Enhancements

• Add role-based multi-user authentication and encrypted audit logs.
• Integrate scheduled background ETL jobs and real-time fraud-alert threshold rules.
• Export daily payment-method analytics directly to CSV/PDF summaries from the CLI.

## 27. Conclusion

CoinNest – Transaction Monitoring System successfully satisfies all Case Study No. 12 requirements: a normalized 3NF SQLite database with foreign-key enforcement, an OOP CLI with PBKDF2 login and atomic CRUD, a @retry_failed_payment decorator logging every attempt, 10,000-customer / 30,000-transaction seeding, idempotent Pandas ETL with Frankfurter API and CSV fallback, verified SQL/Pandas analytics, index optimization, and 17 passing pytest tests with 0 Flake8 issues.

## 28. References

1. Python 3.14 Documentation — sqlite3, functools, pathlib, logging (docs.python.org)
2. Pandas Documentation — DataFrame cleaning, groupby, merge, to_datetime (pandas.pydata.org)
3. Frankfurter Exchange-Rate API Documentation (frankfurter.app)
4. SQLite Documentation — PRAGMA foreign_keys, UPSERT, EXPLAIN QUERY PLAN (sqlite.org)
5. Pytest & Flake8 Documentation (docs.pytest.org, flake8.pycqa.org)
