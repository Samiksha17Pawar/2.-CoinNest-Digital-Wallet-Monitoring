import logging

import pandas as pd
import requests

from .config import (
    FRANKFURTER_BASE_URL,
    FRANKFURTER_TIMEOUT,
    ROOT_DIR,
)
from .database import connect, initialize_database

logger = logging.getLogger(__name__)

RAW_PATH = ROOT_DIR / "data" / "raw" / "transactions_dirty.csv"
CLEAN_PATH = ROOT_DIR / "data" / "processed" / "transactions_clean.csv"
RATE_FALLBACK_PATH = ROOT_DIR / "data" / "raw" / "exchange_rates_fallback.csv"


def fetch_exchange_rates(
    base="USD",
    symbols=("INR",),
    rate_date="latest",
):
    """Fetch exchange rates from Frankfurter."""
    url = f"{FRANKFURTER_BASE_URL}/{rate_date}"

    response = requests.get(
        url,
        params={
            "from": base,
            "to": ",".join(symbols),
        },
        timeout=FRANKFURTER_TIMEOUT,
    )
    response.raise_for_status()

    payload = response.json()

    return {
        "base_currency": payload["base"],
        "rate_date": payload["date"],
        "rates": payload["rates"],
    }


def create_dirty_sample(path=RAW_PATH, rows=1200, seed=21):
    """Generate sample transactions containing duplicates and invalid data."""
    from random import Random

    rng = Random(seed)
    records = []

    for i in range(rows):
        day = (i % 28) + 1
        hour = rng.randrange(24)
        minute = rng.randrange(60)
        if i % 40 == 0:
            created_at = ""
        elif i % 40 == 1:
            created_at = "invalid-date"
        elif i % 15 == 0:
            created_at = f"2026/11/{day:02d} {hour:02d}:{minute:02d}:00"
        else:
            created_at = f"2026-11-{day:02d} {hour:02d}:{minute:02d}:00"

        records.append(
            {
                "transaction_ref": f"IMPORT-{i:05d}",
                "amount": [
                    -50,
                    125.5,
                    899.0,
                    2499.0,
                ][rng.randrange(4)],
                "currency": [
                    "inr",
                    "INR",
                    "usd",
                    "EUR",
                    " eur ",
                ][rng.randrange(5)],
                "payment_method": [
                    "UPI",
                    "Card",
                    "Net Banking",
                ][rng.randrange(3)],
                "created_at": created_at,
            }
        )

    if records:
        records.extend(records[:25])

    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(records).to_csv(path, index=False)

    return path


def clean_transactions(
    input_path=RAW_PATH,
    output_path=CLEAN_PATH,
):
    """Clean transaction data using Pandas."""
    df = pd.read_csv(input_path)

    before = len(df)

    df["transaction_ref"] = df["transaction_ref"].astype(str).str.strip()

    df["currency"] = df["currency"].astype(str).str.strip().str.upper()

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce",
    )

    df["created_at"] = pd.to_datetime(
        df["created_at"],
        format="mixed",
        errors="coerce",
    )

    df = df.drop_duplicates(
        subset=["transaction_ref"],
        keep="first",
    )

    df = df.dropna(
        subset=[
            "transaction_ref",
            "amount",
            "created_at",
            "currency",
        ]
    )

    df = df[
        (df["transaction_ref"] != "")
        & (df["amount"] > 0)
        & (df["currency"].str.fullmatch(r"[A-Z]{3}"))
    ]

    df["transaction_date"] = df["created_at"].dt.date.astype(str)

    df["amount_band"] = pd.cut(
        df["amount"],
        bins=[0, 500, 2000, float("inf")],
        labels=["LOW", "MEDIUM", "HIGH"],
    ).astype(str)

    df["payment_method"] = (
        df["payment_method"].astype(str).str.strip().str.title()
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(output_path, index=False)

    logger.info(
        "Pandas cleaning: %s input rows -> %s clean rows",
        before,
        len(df),
    )

    return df


def load_exchange_rate(conn, rate_data):
    """Insert an exchange rate and return its database ID."""
    base = rate_data["base_currency"]
    target = "INR"
    rate_date = rate_data["rate_date"]
    rate = float(rate_data["rates"]["INR"])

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
            base,
            target,
            rate_date,
            rate,
            "Frankfurter API",
        ),
    )

    result = conn.execute(
        """
        SELECT exchange_rate_id, rate
        FROM exchange_rates
        WHERE base_currency = ?
          AND target_currency = ?
          AND rate_date = ?
        """,
        (base, target, rate_date),
    ).fetchone()

    if result is None:
        raise ValueError("Could not retrieve stored exchange rate")

    return result["exchange_rate_id"], float(result["rate"])


def load_rate_csv_fallback(conn, path=RATE_FALLBACK_PATH):
    """Load fallback rates from CSV and return a rate dictionary."""
    if not path.exists():
        logger.warning("No exchange-rate fallback CSV found")
        return {}

    rates_df = pd.read_csv(path)

    required = {
        "base_currency",
        "target_currency",
        "rate_date",
        "rate",
    }

    if not required.issubset(rates_df.columns):
        raise ValueError("Fallback CSV is missing required columns")

    fallback_rates = {}

    for row in rates_df.itertuples(index=False):
        base = str(row.base_currency).strip().upper()
        target = str(row.target_currency).strip().upper()

        if target != "INR":
            continue

        rate_data = {
            "base_currency": base,
            "rate_date": str(row.rate_date),
            "rates": {"INR": float(row.rate)},
        }

        exchange_rate_id, rate = load_exchange_rate(
            conn,
            rate_data,
        )

        fallback_rates[base] = {
            "exchange_rate_id": exchange_rate_id,
            "rate": rate,
        }

    logger.info(
        "Loaded %s fallback exchange rates",
        len(fallback_rates),
    )

    return fallback_rates


def get_conversion_rates(conn, currencies, use_api=True):
    """Get INR conversion rates for all foreign currencies."""
    conversion_rates = {}
    fallback_rates = {}

    for currency in sorted(currencies):
        if currency == "INR":
            continue

        rate_data = None

        if use_api:
            try:
                rate_data = fetch_exchange_rates(
                    currency,
                    ("INR",),
                )

                logger.info(
                    "Fetched %s to INR rate for %s",
                    currency,
                    rate_data["rate_date"],
                )

            except (
                requests.RequestException,
                ValueError,
                KeyError,
            ) as exc:
                logger.warning(
                    "API unavailable for %s: %s",
                    currency,
                    exc,
                )

        if rate_data:
            exchange_rate_id, rate = load_exchange_rate(
                conn,
                rate_data,
            )

            conversion_rates[currency] = {
                "exchange_rate_id": exchange_rate_id,
                "rate": rate,
            }

        else:
            if not fallback_rates:
                fallback_rates = load_rate_csv_fallback(conn)

            if currency not in fallback_rates:
                raise ValueError(
                    f"No INR conversion rate available for {currency}"
                )

            conversion_rates[currency] = fallback_rates[currency]

    return conversion_rates


def prepare_staging_table(conn):
    """Create or update the imported transactions staging table."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS imported_transactions (
            transaction_ref TEXT PRIMARY KEY,
            amount REAL NOT NULL,
            currency TEXT NOT NULL,
            payment_method TEXT NOT NULL,
            transaction_date TEXT NOT NULL,
            amount_inr_paise INTEGER NOT NULL DEFAULT 0,
            exchange_rate_id INTEGER,
            FOREIGN KEY (exchange_rate_id)
                REFERENCES exchange_rates(exchange_rate_id)
        )
        """)

    columns = {
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(imported_transactions)"
        ).fetchall()
    }

    if "amount_inr_paise" not in columns:
        conn.execute("""
            ALTER TABLE imported_transactions
            ADD COLUMN amount_inr_paise INTEGER NOT NULL DEFAULT 0
            """)

    if "exchange_rate_id" not in columns:
        conn.execute("""
            ALTER TABLE imported_transactions
            ADD COLUMN exchange_rate_id INTEGER
            REFERENCES exchange_rates(exchange_rate_id)
            """)


def run_etl(use_api=True):
    """Run the complete cleaning and currency conversion pipeline."""
    initialize_database().close()

    RAW_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if not RAW_PATH.exists():
        create_dirty_sample()

    df = clean_transactions()

    conn = connect()

    try:
        prepare_staging_table(conn)

        currencies = set(df["currency"].unique())

        conversion_rates = get_conversion_rates(
            conn,
            currencies,
            use_api=use_api,
        )

        inserted_or_updated = 0

        for row in df.itertuples(index=False):
            currency = row.currency

            if currency == "INR":
                amount_inr = float(row.amount)
                exchange_rate_id = None

            else:
                rate_info = conversion_rates[currency]

                amount_inr = float(row.amount) * rate_info["rate"]

                exchange_rate_id = rate_info["exchange_rate_id"]

            # Convert rupees into paise.
            amount_inr_paise = round(amount_inr * 100)

            if amount_inr_paise <= 0:
                continue

            cursor = conn.execute(
                """
                INSERT INTO imported_transactions
                (
                    transaction_ref,
                    amount,
                    currency,
                    payment_method,
                    transaction_date,
                    amount_inr_paise,
                    exchange_rate_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(transaction_ref)
                DO UPDATE SET
                    amount = excluded.amount,
                    currency = excluded.currency,
                    payment_method = excluded.payment_method,
                    transaction_date = excluded.transaction_date,
                    amount_inr_paise = excluded.amount_inr_paise,
                    exchange_rate_id = excluded.exchange_rate_id
                """,
                (
                    row.transaction_ref,
                    float(row.amount),
                    currency,
                    row.payment_method,
                    row.transaction_date,
                    amount_inr_paise,
                    exchange_rate_id,
                ),
            )

            inserted_or_updated += cursor.rowcount

        conn.commit()

        staging_count = conn.execute("""
            SELECT COUNT(*)
            FROM imported_transactions
            """).fetchone()[0]

        logger.info(
            "ETL complete. Clean rows=%s; "
            "processed rows=%s; staging rows=%s",
            len(df),
            inserted_or_updated,
            staging_count,
        )

        print(f"Cleaned rows: {len(df)}")
        print(f"Processed rows: {inserted_or_updated}")
        print(f"Total staging rows: {staging_count}")

        return len(df)

    except Exception:
        conn.rollback()
        logger.exception("ETL pipeline failed")
        raise

    finally:
        conn.close()
