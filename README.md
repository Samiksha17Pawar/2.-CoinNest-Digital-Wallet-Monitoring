# CoinNest – Transaction Monitoring System

A Python + SQLite command-line application for **MCA 2026–28 Programming with Python & Relational Database — Case Study No. 12 (CoinNest, Bengaluru)**. It uses synthetic data for demonstration and satisfies all relational database, OOP, Pandas ETL, Frankfurter API, SQL analytics, and automated testing requirements.

## Architecture & Technologies

- **Language & Runtime**: Python 3 (`>=3.10`), Object-Oriented Programming
- **Database**: SQLite 3 (`PRAGMA foreign_keys = ON`, 3NF schema in `schema.sql`)
- **Data Processing & ETL**: `pandas`, `requests` (Frankfurter exchange-rate API + CSV fallback), `Faker` (`en_IN`)
- **Configuration & Logging**: `python-dotenv`, Python `logging` (`logs/coinnest.log`)
- **Testing & Quality**: `pytest` (in-memory SQLite fixtures), `flake8` (PEP 8)

```text
coinnest_login_fix/
├── main.py                  # CLI entrypoint
├── schema.sql               # 3NF SQLite schema, indexes, and analytics view
├── ERD.md                   # Mermaid ER diagram & table purpose documentation
├── check_db.py              # Database record-count verification helper
├── sql/analysis_queries.sql # Business view, join, CTE+RANK, EXPLAIN QUERY PLAN
├── src/coinnest/
│   ├── auth.py              # Admin login & PBKDF2 password verification
│   ├── cli.py               # Menu-driven 10-option terminal dashboard
│   ├── config.py            # pathlib paths & .env configuration
│   ├── database.py          # SQLite connection factory & schema initialization
│   ├── repository.py        # WalletRepository (CRUD, transactions, retry demo)
│   ├── retry.py             # @retry_failed_payment decorator
│   ├── seed.py              # Synthetic Bengaluru dataset (10,000 customers / 30,000 txns)
│   ├── etl.py               # Pandas cleaning, Frankfurter API, CSV fallback, UPSERT
│   ├── analysis.py          # Pandas daily rates, SQL consistency check, query plan
│   └── logging_config.py    # Rotating/file + console logging setup
├── tests/                   # pytest suite (auth, database, retry, ETL, analytics)
├── data/                    # Local SQLite DB, raw dirty CSV, fallback CSV, clean CSV
├── logs/                    # Application log file
└── reports/                 # Design doc, verification outputs, 2-page PDF report
```

## Database Design (3NF)

See [ERD.md](ERD.md) and [schema.sql](schema.sql) for the full ER diagram and constraints:
- `customers` (10,000 Bengaluru customers; `UNIQUE` email & phone)
- `accounts` (wallet accounts; `CHECK (balance_minor_units >= 0)`)
- `merchants` (Bengaluru merchants & categories)
- `payment_methods` (UPI, Debit Card, Credit Card, Net Banking, Wallet)
- `exchange_rates` (daily currency-to-INR rates; `UNIQUE (base_currency, target_currency, rate_date)`)
- `transactions` (30,000 monthly logical payments; `CHECK (amount_minor_units > 0)`)
- `payment_attempts` (every attempt & retry logged by `@retry_failed_payment`)
- `fraud_alerts` (`CHECK (risk_score BETWEEN 1 AND 100)`)
- `imported_transactions` (idempotent ETL staging table using `ON CONFLICT(transaction_ref) DO UPDATE`)

## macOS Setup & Execution

```bash
cd ~/Downloads/coinnest_login_fix
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
export PYTHONPATH="$PWD/src"
```

### Launch the CLI

```bash
export PYTHONPATH="$PWD/src"
python3 main.py
```

Default demo credentials (configurable in `.env`): username `admin`, password `1234`.
Use option `1` on the dashboard to seed **10,000 customers** and **30,000 transactions** (Bengaluru).

### Run ETL Separately

```bash
export PYTHONPATH="$PWD/src"
python3 -c "from coinnest.etl import run_etl; print(run_etl())"
```

#### Pandas Cleaning Decisions
1. **Duplicate transaction IDs**: Strip whitespace on `transaction_ref` and drop duplicates keeping the first occurrence (`drop_duplicates(subset=["transaction_ref"], keep="first")`).
2. **Negative/invalid amounts**: Coerce to numeric (`errors="coerce"`) and filter `amount > 0`.
3. **Inconsistent currency codes**: Strip whitespace, uppercase, and enforce 3-letter ISO format (`[A-Z]{3}`).
4. **Missing & inconsistent dates**: Parse with `pd.to_datetime(..., format="mixed", errors="coerce")` so valid mixed formats normalize while missing/unparseable strings become `NaT` and are dropped via `dropna`.
5. **Engineered columns**: `transaction_date` (`YYYY-MM-DD`) and `amount_band` (`LOW`, `MEDIUM`, `HIGH`).

### Run Tests & Linting

```bash
export PYTHONPATH="$PWD/src"
pytest -v
flake8 src tests main.py
python3 -m compileall -q src main.py
```

## SQL Analytics & Sample Outputs

Official business question: **"What are the daily success and failure rates for each payment method?"**
- Implemented in the `daily_payment_method_rates` SQL view (`schema.sql`) and cross-checked against `pandas_daily_rates()` in `src/coinnest/analysis.py`.
- `PENDING` transactions are excluded from the denominator (`WHERE t.status IN ('SUCCESS', 'FAILED')`), and retry attempts in `payment_attempts` are not double-counted as separate transactions.
- Query-plan optimization (`idx_transactions_created_at` on `transactions(created_at)`):
  - Before index: `(2, 0, 216, 'SCAN transactions')`
  - After index: `(3, 0, 204, 'SEARCH transactions USING INDEX idx_transactions_created_at (created_at>?)')`
- Latest verified run: `17 passed in 0.62s` (`pytest -v`), `0` Flake8 issues, `857` clean staging rows across idempotent ETL reruns (`1,225` raw rows).

## Limitations

- Uses synthetic Faker data and sample exchange rates for seeded historical transactions; live/fallback rates are used in the ETL pipeline.
- Single-admin local CLI authentication (`COINNEST_ADMIN_USERNAME` / `COINNEST_ADMIN_PASSWORD` in `.env`); not a multi-user web service.
- SQLite `ROUND(..., 2)` uses half-away-from-zero while NumPy/Pandas `.round(2)` uses round-half-to-even, so rate percentages agree within `0.01%`.
