
"""Pandas analysis and SQLite query-plan utilities."""

import pandas as pd

from .database import connect


def pandas_daily_rates(db_path=None):
    conn = connect(db_path)

    try:
        df = pd.read_sql_query(
            """
            SELECT
                date(created_at) AS transaction_date,
                payment_method_id,
                status
            FROM transactions
            WHERE status IN ('SUCCESS', 'FAILED')
            """,
            conn,
        )

        methods = pd.read_sql_query(
            """
            SELECT payment_method_id, method_name
            FROM payment_methods
            """,
            conn,
        )
    finally:
        conn.close()

    if df.empty:
        return pd.DataFrame(
            columns=[
                "transaction_date",
                "payment_method",
                "total_transactions",
                "successful_transactions",
                "failed_transactions",
                "success_rate_percent",
                "failure_rate_percent",
            ]
        )

    summary = (
        df.assign(
            success=(df.status == "SUCCESS").astype(int),
            failed=(df.status == "FAILED").astype(int),
        )
        .groupby(
            ["transaction_date", "payment_method_id"],
            as_index=False,
        )
        .agg(
            total_transactions=("status", "size"),
            successful_transactions=("success", "sum"),
            failed_transactions=("failed", "sum"),
        )
    )

    summary = summary.merge(
        methods,
        on="payment_method_id",
        how="left",
    )

    summary["success_rate_percent"] = (
        summary.successful_transactions
        / summary.total_transactions
        * 100
    ).round(2)

    summary["failure_rate_percent"] = (
        summary.failed_transactions
        / summary.total_transactions
        * 100
    ).round(2)

    summary = summary.rename(columns={"method_name": "payment_method"})

    return summary[
        [
            "transaction_date",
            "payment_method",
            "total_transactions",
            "successful_transactions",
            "failed_transactions",
            "success_rate_percent",
            "failure_rate_percent",
        ]
    ].sort_values(
        ["transaction_date", "payment_method"]
    ).reset_index(drop=True)


def sql_daily_rates(db_path=None):
    """Query the daily_payment_method_rates SQL view into a DataFrame."""
    conn = connect(db_path)

    try:
        return pd.read_sql_query(
            """
            SELECT
                transaction_date,
                payment_method,
                total_transactions,
                successful_transactions,
                failed_transactions,
                success_rate_percent,
                failure_rate_percent
            FROM daily_payment_method_rates
            ORDER BY transaction_date, payment_method
            """,
            conn,
        )
    finally:
        conn.close()


def verify_daily_rates_consistency(db_path=None):
    """Verify SQL view and Pandas daily rate calculations match."""
    sql_df = sql_daily_rates(db_path)
    pd_df = pandas_daily_rates(db_path)

    if sql_df.shape != pd_df.shape or list(sql_df.columns) != list(
        pd_df.columns
    ):
        return False, sql_df, pd_df

    key_and_count_cols = [
        "transaction_date",
        "payment_method",
        "total_transactions",
        "successful_transactions",
        "failed_transactions",
    ]
    if not sql_df[key_and_count_cols].equals(pd_df[key_and_count_cols]):
        return False, sql_df, pd_df

    # Allow 0.01 tolerance for SQLite vs NumPy rounding tie-breaking.
    rates_match = (
        (sql_df["success_rate_percent"] - pd_df["success_rate_percent"])
        .abs()
        .le(0.01)
        .all()
        and (sql_df["failure_rate_percent"] - pd_df["failure_rate_percent"])
        .abs()
        .le(0.01)
        .all()
    )
    return bool(rates_match), sql_df, pd_df


def daily_payment_method_rankings(db_path=None):
    """Rank payment methods daily by successful transaction count."""
    conn = connect(db_path)

    try:
        return conn.execute(
            """
            WITH daily_success AS (
                SELECT
                    date(t.created_at) AS transaction_date,
                    pm.method_name AS payment_method,
                    COUNT(*) AS successful_count
                FROM transactions t
                JOIN payment_methods pm
                    ON pm.payment_method_id = t.payment_method_id
                WHERE t.status = 'SUCCESS'
                GROUP BY
                    date(t.created_at),
                    pm.payment_method_id,
                    pm.method_name
            )
            SELECT
                transaction_date,
                payment_method,
                successful_count,
                RANK() OVER (
                    PARTITION BY transaction_date
                    ORDER BY successful_count DESC
                ) AS daily_rank
            FROM daily_success
            ORDER BY transaction_date, daily_rank, payment_method
            """
        ).fetchall()
    finally:
        conn.close()


def explain_index(db_path=None):
    conn = connect(db_path)

    try:
        conn.execute(
            "DROP INDEX IF EXISTS idx_transactions_created_at"
        )

        before = conn.execute(
            """
            EXPLAIN QUERY PLAN
            SELECT *
            FROM transactions
            WHERE created_at >= ?
            """,
            ("2026-01-01",),
        ).fetchall()

        conn.execute(
            """
            CREATE INDEX idx_transactions_created_at
            ON transactions(created_at)
            """
        )

        after = conn.execute(
            """
            EXPLAIN QUERY PLAN
            SELECT *
            FROM transactions
            WHERE created_at >= ?
            """,
            ("2026-01-01",),
        ).fetchall()

        conn.commit()

        return (
            [tuple(row) for row in before],
            [tuple(row) for row in after],
        )
    finally:
        conn.close()
