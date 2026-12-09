"""Database operations for the CoinNest wallet application."""

from datetime import datetime
import logging
import sqlite3

from .retry import retry_failed_payment

logger = logging.getLogger(__name__)


class WalletRepository:
    def __init__(self, connection):
        self.conn = connection

    def add_customer(self, full_name, email, phone):
        full_name = full_name.strip()
        email = email.strip()
        phone = phone.strip()

        if not full_name or not email or not phone:
            raise ValueError("All customer fields are required.")

        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Enter a valid email address.")

        if not phone.isdigit() or len(phone) != 10:
            raise ValueError("Phone number must contain 10 digits.")

        try:
            cur = self.conn.execute(
                """
                INSERT INTO customers
                (full_name, email, phone, city, created_at)
                VALUES (?, ?, ?, 'Bengaluru', ?)
                """,
                (
                    full_name,
                    email,
                    phone,
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            self.conn.commit()
            return cur.lastrowid

        except sqlite3.IntegrityError:
            self.conn.rollback()
            raise

    def get_customer(self, customer_id):
        return self.conn.execute(
            """
            SELECT customer_id, full_name, email, phone
            FROM customers
            WHERE customer_id = ?
            """,
            (customer_id,),
        ).fetchone()

    def list_customers(self, limit=20):
        return self.conn.execute(
            """
            SELECT customer_id, full_name, email, phone
            FROM customers
            ORDER BY customer_id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    def update_customer_details(self, customer_id, full_name, email, phone):
        full_name = full_name.strip()
        email = email.strip()
        phone = phone.strip()

        if not full_name or not email or not phone:
            raise ValueError("All customer fields are required.")

        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Enter a valid email address.")

        if not phone.isdigit() or len(phone) != 10:
            raise ValueError("Phone number must contain 10 digits.")

        try:
            cur = self.conn.execute(
                """
                UPDATE customers
                SET full_name = ?, email = ?, phone = ?
                WHERE customer_id = ?
                """,
                (full_name, email, phone, customer_id),
            )
            self.conn.commit()
            return cur.rowcount

        except sqlite3.IntegrityError:
            self.conn.rollback()
            raise

    def update_customer_email(self, customer_id, email):
        customer = self.get_customer(customer_id)

        if customer is None:
            return 0

        return self.update_customer_details(
            customer_id,
            customer["full_name"],
            email,
            customer["phone"],
        )

    def delete_customer(self, customer_id):
        try:
            cur = self.conn.execute(
                "DELETE FROM customers WHERE customer_id = ?",
                (customer_id,),
            )
            self.conn.commit()
            return cur.rowcount

        except sqlite3.IntegrityError:
            self.conn.rollback()
            raise

    def list_transactions(self, limit=20):
        return self.conn.execute(
            """
            SELECT
                t.transaction_id,
                t.reference_code,
                c.full_name,
                m.merchant_name,
                pm.method_name,
                t.amount_inr_paise,
                t.currency,
                t.status,
                t.created_at
            FROM transactions t
            JOIN accounts a ON a.account_id = t.account_id
            JOIN customers c ON c.customer_id = a.customer_id
            JOIN merchants m ON m.merchant_id = t.merchant_id
            JOIN payment_methods pm
                ON pm.payment_method_id = t.payment_method_id
            ORDER BY t.created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    def daily_rates(self):
        return self.conn.execute("""
            SELECT *
            FROM daily_payment_method_rates
            ORDER BY transaction_date DESC, payment_method
            """).fetchall()

    def record_payment_attempt(
        self,
        transaction_id,
        attempt_number,
        success,
        message="Demo payment attempt",
    ):
        status = "SUCCESS" if success else "FAILED"

        try:
            self.conn.execute(
                """
                INSERT INTO payment_attempts
                (transaction_id, attempt_number, status, attempted_at, message)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    transaction_id,
                    attempt_number,
                    status,
                    datetime.now().isoformat(timespec="seconds"),
                    message,
                ),
            )

            self.conn.execute(
                """
                UPDATE transactions
                SET status = ?
                WHERE transaction_id = ?
                """,
                (status, transaction_id),
            )

            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

        logger.info(
            "Stored attempt %s for transaction %s: %s",
            attempt_number,
            transaction_id,
            status,
        )

        return success

    def retry_demo_payment(self, transaction_id, outcomes):
        row = self.conn.execute(
            """
            SELECT status
            FROM transactions
            WHERE transaction_id = ?
            """,
            (transaction_id,),
        ).fetchone()

        if row is None:
            raise ValueError("Transaction not found")

        if row["status"] == "SUCCESS":
            raise ValueError("A successful payment cannot be retried")

        if not outcomes:
            raise ValueError("Provide at least one retry outcome")

        last_attempt = self.conn.execute(
            """
            SELECT COALESCE(MAX(attempt_number), 0)
            FROM payment_attempts
            WHERE transaction_id = ?
            """,
            (transaction_id,),
        ).fetchone()[0]

        iterator = iter(outcomes)

        @retry_failed_payment(max_attempts=len(outcomes))
        def attempt(_transaction_id, attempt_number):
            try:
                outcome = next(iterator)
            except StopIteration:
                outcome = False

            return self.record_payment_attempt(
                _transaction_id,
                last_attempt + attempt_number,
                outcome,
            )

        return attempt(transaction_id)
