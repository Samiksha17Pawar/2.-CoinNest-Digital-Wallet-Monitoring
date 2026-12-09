import requests

from coinnest import etl


def test_clean_transactions_removes_duplicates_negatives_and_bad_dates(
    tmp_path,
):
    raw_csv = tmp_path / "dirty.csv"
    clean_csv = tmp_path / "clean.csv"

    etl.create_dirty_sample(path=raw_csv, rows=120, seed=7)
    df = etl.clean_transactions(input_path=raw_csv, output_path=clean_csv)

    assert clean_csv.exists()
    assert not df.empty
    assert df["transaction_ref"].is_unique
    assert (df["amount"] > 0).all()
    assert df["currency"].str.fullmatch(r"[A-Z]{3}").all()
    assert set(df["amount_band"]).issubset({"LOW", "MEDIUM", "HIGH"})
    assert df["transaction_date"].str.fullmatch(r"\d{4}-\d{2}-\d{2}").all()


def test_get_conversion_rates_falls_back_to_csv_on_api_error(db, monkeypatch):
    def failing_fetch(*args, **kwargs):
        raise requests.RequestException("Network unreachable")

    monkeypatch.setattr(etl, "fetch_exchange_rates", failing_fetch)

    rates = etl.get_conversion_rates(db, {"INR", "USD", "EUR"}, use_api=True)

    assert "INR" not in rates
    assert rates["USD"]["rate"] > 0
    assert rates["EUR"]["rate"] > 0


def test_run_etl_is_rerunnable_without_duplicate_staging_rows(
    tmp_path, monkeypatch
):
    db_file = tmp_path / "etl_test.db"
    raw_csv = tmp_path / "dirty.csv"
    clean_csv = tmp_path / "clean.csv"

    monkeypatch.setattr(etl, "RAW_PATH", raw_csv)
    monkeypatch.setattr(etl, "CLEAN_PATH", clean_csv)
    monkeypatch.setattr(
        etl,
        "connect",
        lambda: __import__("coinnest.database", fromlist=["connect"]).connect(
            db_file
        ),
    )
    monkeypatch.setattr(
        etl,
        "initialize_database",
        lambda: __import__(
            "coinnest.database", fromlist=["initialize_database"]
        ).initialize_database(db_file),
    )

    etl.create_dirty_sample(path=raw_csv, rows=100, seed=11)

    first_count = etl.run_etl(use_api=False)
    second_count = etl.run_etl(use_api=False)

    assert first_count == second_count

    conn = etl.connect()
    try:
        staging_count = conn.execute(
            "SELECT COUNT(*) FROM imported_transactions"
        ).fetchone()[0]
    finally:
        conn.close()

    assert staging_count == first_count
