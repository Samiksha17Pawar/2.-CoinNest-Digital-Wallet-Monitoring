# CoinNest Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ACCOUNTS : owns
    ACCOUNTS ||--o{ TRANSACTIONS : funds
    MERCHANTS ||--o{ TRANSACTIONS : receives
    PAYMENT_METHODS ||--o{ TRANSACTIONS : uses
    EXCHANGE_RATES ||--o{ TRANSACTIONS : converts
    EXCHANGE_RATES ||--o{ IMPORTED_TRANSACTIONS : converts
    TRANSACTIONS ||--o{ PAYMENT_ATTEMPTS : has
    TRANSACTIONS ||--o{ FRAUD_ALERTS : triggers

    CUSTOMERS {
        int customer_id PK
        text full_name
        text email UK
        text phone UK
        text city
        text created_at
    }
    ACCOUNTS {
        int account_id PK
        int customer_id FK
        text account_number UK
        int balance_minor_units
        text currency
        text account_status
        text created_at
    }
    MERCHANTS {
        int merchant_id PK
        text merchant_name UK
        text category
        text city
    }
    PAYMENT_METHODS {
        int payment_method_id PK
        text method_name UK
        int is_active
    }
    EXCHANGE_RATES {
        int exchange_rate_id PK
        text base_currency
        text target_currency
        text rate_date
        real rate
        text source
    }
    TRANSACTIONS {
        int transaction_id PK
        text reference_code UK
        int account_id FK
        int merchant_id FK
        int payment_method_id FK
        int amount_minor_units
        text currency
        int amount_inr_paise
        int exchange_rate_id FK
        text status
        text created_at
    }
    PAYMENT_ATTEMPTS {
        int attempt_id PK
        int transaction_id FK
        int attempt_number
        text status
        text attempted_at
        text message
    }
    FRAUD_ALERTS {
        int fraud_alert_id PK
        int transaction_id FK
        text alert_type
        int risk_score
        text alert_status
        text created_at
    }
    IMPORTED_TRANSACTIONS {
        text transaction_ref PK
        real amount
        text currency
        text payment_method
        text transaction_date
        int amount_inr_paise
        int exchange_rate_id FK
    }
```

## Table Purposes

- **customers**: Stores Bengaluru wallet customer profiles (`email` and `phone` are `UNIQUE`).
- **accounts**: Stores customer wallet accounts, balances in minor units (`balance_minor_units >= 0`), currency, and status.
- **merchants**: Lookup table for Bengaluru merchants and categories.
- **payment_methods**: Lookup table for supported payment channels (UPI, Debit Card, Credit Card, Net Banking, Wallet).
- **exchange_rates**: Stores daily foreign-to-INR conversion rates from the Frankfurter API or CSV fallback.
- **transactions**: Core operational ledger of logical wallet payments with `CHECK (amount_minor_units > 0)` and `status IN ('SUCCESS', 'FAILED', 'PENDING')`.
- **payment_attempts**: Child audit log recording every payment attempt and retry via the `@retry_failed_payment` decorator.
- **fraud_alerts**: Risk alerts (`risk_score BETWEEN 1 AND 100`) linked to transactions.
- **imported_transactions**: Idempotent ETL staging table populated via Pandas cleaning and SQLite `UPSERT` (`ON CONFLICT(transaction_ref) DO UPDATE`).

`exchange_rates` is an optional parent for foreign-currency transactions; INR transactions can leave `exchange_rate_id` NULL. A logical payment is represented once in `transactions`; each retry is a separate child row in `payment_attempts`.
