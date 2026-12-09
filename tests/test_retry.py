
from coinnest.repository import WalletRepository


def test_retry_decorator_records_each_attempt(db):
    repo = WalletRepository(db)

    customer_id = repo.add_customer(
        "Retry User",
        "retry@example.com",
        "9876500000",
    )

    db.execute(
        """
        INSERT INTO accounts (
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
            "RETRY-ACC",
            100000,
            "INR",
            "ACTIVE",
            "2026-12-01",
        ),
    )

    db.execute(
        """
        INSERT INTO merchants (
            merchant_name,
            category,
            city
        )
        VALUES (?, ?, ?)
        """,
        ("Retry Shop", "Retail", "Bengaluru"),
    )

    db.execute(
        "INSERT INTO payment_methods(method_name) VALUES(?)",
        ("UPI",),
    )

    db.execute(
        """
        INSERT INTO transactions (
            reference_code,
            account_id,
            merchant_id,
            payment_method_id,
            amount_minor_units,
            currency,
            amount_inr_paise,
            status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "RETRY-TXN",
            1,
            1,
            1,
            500,
            "INR",
            500,
            "FAILED",
            "2026-12-01T10:00:00",
        ),
    )

    db.commit()

    assert repo.retry_demo_payment(
        1,
        [False, False, True],
    ) is True

    attempts = db.execute(
        """
        SELECT attempt_number, status
        FROM payment_attempts
        ORDER BY attempt_number
        """
    ).fetchall()

    assert [(row[0], row[1]) for row in attempts] == [
        (1, "FAILED"),
        (2, "FAILED"),
        (3, "SUCCESS"),
    ]

    transaction_status = db.execute(
        """
        SELECT status
        FROM transactions
        WHERE transaction_id = 1
        """
    ).fetchone()[0]

    assert transaction_status == "SUCCESS"


def test_retry_decorator_handles_exhausted_retries(db):
    repo = WalletRepository(db)
    customer_id = repo.add_customer(
        "Exhausted User",
        "exhausted@example.com",
        "9876500001",
    )

    db.execute(
        """
        INSERT INTO accounts (
            customer_id,
            account_number,
            balance_minor_units,
            currency,
            account_status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (customer_id, "EXH-ACC", 100000, "INR", "ACTIVE", "2026-12-01"),
    )
    db.execute(
        """
        INSERT INTO merchants (merchant_name, category, city)
        VALUES (?, ?, ?)
        """,
        ("Exhausted Shop", "Retail", "Bengaluru"),
    )
    db.execute("INSERT INTO payment_methods(method_name) VALUES(?)", ("UPI",))
    db.execute(
        """
        INSERT INTO transactions (
            reference_code,
            account_id,
            merchant_id,
            payment_method_id,
            amount_minor_units,
            currency,
            amount_inr_paise,
            status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        ("EXH-TXN", 1, 1, 1, 500, "INR", 500, "FAILED", "2026-12-01T10:00:00"),
    )
    db.commit()

    assert repo.retry_demo_payment(1, [False, False, False]) is False

    attempts = db.execute(
        """
        SELECT attempt_number, status
        FROM payment_attempts
        ORDER BY attempt_number
        """
    ).fetchall()
    assert [(row[0], row[1]) for row in attempts] == [
        (1, "FAILED"),
        (2, "FAILED"),
        (3, "FAILED"),
    ]

    status = db.execute(
        "SELECT status FROM transactions WHERE transaction_id = 1"
    ).fetchone()[0]
    assert status == "FAILED"


def test_retry_rejects_already_successful_transaction(db):
    import pytest

    repo = WalletRepository(db)
    customer_id = repo.add_customer(
        "Success User",
        "success@example.com",
        "9876500002",
    )
    db.execute(
        """
        INSERT INTO accounts (
            customer_id,
            account_number,
            balance_minor_units,
            currency,
            account_status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (customer_id, "SUC-ACC", 100000, "INR", "ACTIVE", "2026-12-01"),
    )
    db.execute(
        """
        INSERT INTO merchants (merchant_name, category, city)
        VALUES (?, ?, ?)
        """,
        ("Success Shop", "Retail", "Bengaluru"),
    )
    db.execute("INSERT INTO payment_methods(method_name) VALUES(?)", ("UPI",))
    db.execute(
        """
        INSERT INTO transactions (
            reference_code,
            account_id,
            merchant_id,
            payment_method_id,
            amount_minor_units,
            currency,
            amount_inr_paise,
            status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "SUC-TXN",
            1,
            1,
            1,
            500,
            "INR",
            500,
            "SUCCESS",
            "2026-12-01T10:00:00",
        ),
    )
    db.commit()

    with pytest.raises(ValueError, match="cannot be retried"):
        repo.retry_demo_payment(1, [True])
