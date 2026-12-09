
import sqlite3

import pytest

from coinnest.repository import WalletRepository


def test_foreign_keys_enabled(db):
    assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_add_customer_and_unique_email(db):
    repo = WalletRepository(db)

    cid = repo.add_customer(
        "Test User",
        "test@example.com",
        "9876543210",
    )

    assert cid == 1

    with pytest.raises(sqlite3.IntegrityError):
        repo.add_customer(
            "Other User",
            "test@example.com",
            "9876543211",
        )


def test_constraints_reject_negative_balance(db):
    repo = WalletRepository(db)
    cid = repo.add_customer(
        "Test User",
        "test@example.com",
        "9876543210",
    )

    with pytest.raises(sqlite3.IntegrityError):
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
            (cid, "ACC1", -1, "INR", "ACTIVE", "2026-01-01"),
        )


def test_daily_view_returns_expected_rates(db):
    repo = WalletRepository(db)

    cid = repo.add_customer(
        "Test User",
        "test@example.com",
        "9876543210",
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
        (cid, "ACC1", 100000, "INR", "ACTIVE", "2026-01-01"),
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
        ("Shop", "Retail", "Bengaluru"),
    )

    db.execute(
        "INSERT INTO payment_methods(method_name) VALUES(?)",
        ("UPI",),
    )

    for i, status in enumerate(("SUCCESS", "FAILED"), 1):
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
                f"T{i}",
                1,
                1,
                1,
                100,
                "INR",
                100,
                status,
                "2026-12-01T10:00:00",
            ),
        )

    row = repo.daily_rates()[0]

    assert row["success_rate_percent"] == 50.0
    assert row["failure_rate_percent"] == 50.0


def test_update_and_delete_customer(db):
    repo = WalletRepository(db)
    cid = repo.add_customer("Initial Name", "init@example.com", "9876543210")

    updated = repo.update_customer_details(
        cid, "Updated Name", "updated@example.com", "9876543219"
    )
    assert updated == 1

    customer = repo.get_customer(cid)
    assert customer["full_name"] == "Updated Name"
    assert customer["email"] == "updated@example.com"

    deleted = repo.delete_customer(cid)
    assert deleted == 1
    assert repo.get_customer(cid) is None


def test_delete_customer_with_account_rolls_back_on_fk(db):
    repo = WalletRepository(db)
    cid = repo.add_customer("FK User", "fk@example.com", "9876543212")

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
        (cid, "ACC-FK", 1000, "INR", "ACTIVE", "2026-01-01"),
    )
    db.commit()

    with pytest.raises(sqlite3.IntegrityError):
        repo.delete_customer(cid)

    assert repo.get_customer(cid) is not None
