
"""Generate synthetic customers and wallet transactions."""

from datetime import datetime, timedelta
from random import Random

from faker import Faker

from .database import initialize_database

fake = Faker("en_IN")


def seed_database(
    db_path=None,
    customer_count=10000,
    transaction_count=30000,
    seed=42,
):
    rng = Random(seed)
    Faker.seed(seed)
    conn = initialize_database(db_path)

    try:
        existing_transactions = conn.execute(
            "SELECT COUNT(*) FROM transactions"
        ).fetchone()[0]

        if existing_transactions >= transaction_count:
            return conn

        methods = [
            "UPI",
            "Debit Card",
            "Credit Card",
            "Net Banking",
            "Wallet",
        ]

        for method in methods:
            conn.execute(
                """
                INSERT OR IGNORE INTO payment_methods(method_name)
                VALUES(?)
                """,
                (method,),
            )

        categories = [
            "Retail",
            "Food",
            "Travel",
            "Entertainment",
            "Utilities",
        ]

        for i in range(25):
            conn.execute(
                """
                INSERT OR IGNORE INTO merchants
                (merchant_name, category, city)
                VALUES (?, ?, ?)
                """,
                (
                    f"{fake.company()} {i}",
                    rng.choice(categories),
                    "Bengaluru",
                ),
            )

        existing_customers = conn.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        for idx in range(existing_customers + 1, customer_count + 1):
            conn.execute(
                """
                INSERT INTO customers
                (full_name, email, phone, city, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    fake.name(),
                    f"user{idx}.{fake.user_name()}@coinnest.in",
                    f"9{idx:09d}",
                    "Bengaluru",
                    fake.date_time_between(
                        start_date="-90d",
                        end_date="now",
                    ).isoformat(timespec="seconds"),
                ),
            )

        customers = [
            row[0]
            for row in conn.execute(
                "SELECT customer_id FROM customers"
            )
        ]

        for customer_id in customers:
            conn.execute(
                """
                INSERT OR IGNORE INTO accounts
                (
                    customer_id,
                    account_number,
                    balance_minor_units,
                    currency,
                    account_status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    customer_id,
                    f"CN{customer_id:010d}",
                    rng.randint(50000, 5000000),
                    "INR",
                    "ACTIVE",
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )

        account_ids = [
            row[0]
            for row in conn.execute(
                "SELECT account_id FROM accounts"
            )
        ]

        merchant_ids = [
            row[0]
            for row in conn.execute(
                "SELECT merchant_id FROM merchants"
            )
        ]

        method_ids = [
            row[0]
            for row in conn.execute(
                "SELECT payment_method_id FROM payment_methods"
            )
        ]

        start = datetime.now() - timedelta(days=30)
        rate_cache = {}

        current = conn.execute(
            "SELECT COUNT(*) FROM transactions"
        ).fetchone()[0]

        for i in range(current, transaction_count):
            when = start + timedelta(
                minutes=rng.randint(0, 30 * 24 * 60)
            )

            currency = rng.choices(
                ["INR", "USD", "EUR", "GBP"],
                weights=[85, 7, 5, 3],
            )[0]

            amount = rng.randint(1000, 250000)

            # Sample rates are used for seeded demonstration data.
            rate = {
                "INR": 1.0,
                "USD": 83.0,
                "EUR": 90.0,
                "GBP": 105.0,
            }[currency]

            rate_id = None

            if currency != "INR":
                rate_date = when.date().isoformat()
                cache_key = (currency, rate_date)

                if cache_key not in rate_cache:
                    conn.execute(
                        """
                        INSERT OR IGNORE INTO exchange_rates
                        (
                            base_currency,
                            target_currency,
                            rate_date,
                            rate,
                            source
                        )
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            currency,
                            "INR",
                            rate_date,
                            rate,
                            "Seed sample rate",
                        ),
                    )

                    rate_cache[cache_key] = conn.execute(
                        """
                        SELECT exchange_rate_id
                        FROM exchange_rates
                        WHERE base_currency = ? AND rate_date = ?
                        """,
                        (currency, rate_date),
                    ).fetchone()[0]

                rate_id = rate_cache[cache_key]

            status = rng.choices(
                ["SUCCESS", "FAILED", "PENDING"],
                weights=[88, 10, 2],
            )[0]

            cur = conn.execute(
                """
                INSERT OR IGNORE INTO transactions
                (
                    reference_code,
                    account_id,
                    merchant_id,
                    payment_method_id,
                    amount_minor_units,
                    currency,
                    amount_inr_paise,
                    exchange_rate_id,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    f"CN-TXN-{i+1:07d}",
                    rng.choice(account_ids),
                    rng.choice(merchant_ids),
                    rng.choice(method_ids),
                    amount,
                    currency,
                    int(amount * rate),
                    rate_id,
                    status,
                    when.isoformat(timespec="seconds"),
                ),
            )

            txn_id = cur.lastrowid

            if txn_id and status in ("SUCCESS", "FAILED"):
                conn.execute(
                    """
                    INSERT OR IGNORE INTO payment_attempts
                    (
                        transaction_id,
                        attempt_number,
                        status,
                        attempted_at,
                        message
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        txn_id,
                        1,
                        status,
                        when.isoformat(timespec="seconds"),
                        "Seeded initial attempt",
                    ),
                )

            if txn_id and rng.random() < 0.025:
                conn.execute(
                    """
                    INSERT INTO fraud_alerts
                    (
                        transaction_id,
                        alert_type,
                        risk_score,
                        alert_status,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        txn_id,
                        rng.choice(
                            [
                                "Unusual amount",
                                "Repeated payment",
                                "Unusual activity",
                            ]
                        ),
                        rng.randint(60, 99),
                        "OPEN",
                        when.isoformat(timespec="seconds"),
                    ),
                )

        conn.commit()
        return conn

    except Exception:
        conn.rollback()
        conn.close()
        raise
