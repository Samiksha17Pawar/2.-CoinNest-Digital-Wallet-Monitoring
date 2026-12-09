PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL UNIQUE,
    city TEXT NOT NULL DEFAULT 'Bengaluru',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS accounts (
    account_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    account_number TEXT NOT NULL UNIQUE,
    balance_minor_units INTEGER NOT NULL DEFAULT 0 CHECK (balance_minor_units >= 0),
    currency TEXT NOT NULL DEFAULT 'INR' CHECK (length(currency) = 3),
    account_status TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (account_status IN ('ACTIVE', 'INACTIVE', 'BLOCKED')),
    created_at TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS merchants (
    merchant_id INTEGER PRIMARY KEY AUTOINCREMENT,
    merchant_name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    city TEXT NOT NULL DEFAULT 'Bengaluru'
);

CREATE TABLE IF NOT EXISTS payment_methods (
    payment_method_id INTEGER PRIMARY KEY AUTOINCREMENT,
    method_name TEXT NOT NULL UNIQUE,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE IF NOT EXISTS exchange_rates (
    exchange_rate_id INTEGER PRIMARY KEY AUTOINCREMENT,
    base_currency TEXT NOT NULL CHECK (length(base_currency) = 3),
    target_currency TEXT NOT NULL DEFAULT 'INR' CHECK (target_currency = 'INR'),
    rate_date TEXT NOT NULL,
    rate REAL NOT NULL CHECK (rate > 0),
    source TEXT NOT NULL DEFAULT 'Frankfurter',
    UNIQUE (base_currency, target_currency, rate_date)
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference_code TEXT NOT NULL UNIQUE,
    account_id INTEGER NOT NULL,
    merchant_id INTEGER NOT NULL,
    payment_method_id INTEGER NOT NULL,
    amount_minor_units INTEGER NOT NULL CHECK (amount_minor_units > 0),
    currency TEXT NOT NULL CHECK (length(currency) = 3),
    amount_inr_paise INTEGER NOT NULL CHECK (amount_inr_paise > 0),
    exchange_rate_id INTEGER,
    status TEXT NOT NULL CHECK (status IN ('SUCCESS', 'FAILED', 'PENDING')),
    created_at TEXT NOT NULL,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id),
    FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id),
    FOREIGN KEY (payment_method_id) REFERENCES payment_methods(payment_method_id),
    FOREIGN KEY (exchange_rate_id) REFERENCES exchange_rates(exchange_rate_id)
);

CREATE TABLE IF NOT EXISTS payment_attempts (
    attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id INTEGER NOT NULL,
    attempt_number INTEGER NOT NULL CHECK (attempt_number >= 1),
    status TEXT NOT NULL CHECK (status IN ('SUCCESS', 'FAILED')),
    attempted_at TEXT NOT NULL,
    message TEXT,
    UNIQUE (transaction_id, attempt_number),
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS fraud_alerts (
    fraud_alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id INTEGER NOT NULL,
    alert_type TEXT NOT NULL,
    risk_score INTEGER NOT NULL CHECK (risk_score BETWEEN 1 AND 100),
    alert_status TEXT NOT NULL DEFAULT 'OPEN' CHECK (alert_status IN ('OPEN', 'REVIEWED', 'CLOSED')),
    created_at TEXT NOT NULL,
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON transactions(created_at);
CREATE INDEX IF NOT EXISTS idx_transactions_payment_method ON transactions(payment_method_id);
CREATE INDEX IF NOT EXISTS idx_transactions_account ON transactions(account_id);
CREATE INDEX IF NOT EXISTS idx_attempts_transaction ON payment_attempts(transaction_id);

CREATE VIEW IF NOT EXISTS daily_payment_method_rates AS
SELECT date(t.created_at) AS transaction_date,
       pm.method_name AS payment_method,
       COUNT(*) AS total_transactions,
       SUM(CASE WHEN t.status = 'SUCCESS' THEN 1 ELSE 0 END) AS successful_transactions,
       SUM(CASE WHEN t.status = 'FAILED' THEN 1 ELSE 0 END) AS failed_transactions,
       ROUND(100.0 * SUM(CASE WHEN t.status = 'SUCCESS' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate_percent,
       ROUND(100.0 * SUM(CASE WHEN t.status = 'FAILED' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_percent
FROM transactions t
JOIN payment_methods pm ON pm.payment_method_id = t.payment_method_id
WHERE t.status IN ('SUCCESS', 'FAILED')
GROUP BY date(t.created_at), pm.payment_method_id, pm.method_name;
