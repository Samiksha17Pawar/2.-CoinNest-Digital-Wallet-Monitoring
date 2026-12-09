from coinnest.analysis import (
    daily_payment_method_rankings,
    explain_index,
    verify_daily_rates_consistency,
)
from coinnest.seed import seed_database


def test_sql_and_pandas_daily_rates_match_and_exclude_pending(tmp_path):
    db_file = tmp_path / "analytics.db"
    conn = seed_database(
        db_path=db_file,
        customer_count=50,
        transaction_count=200,
        seed=42,
    )
    conn.close()

    is_consistent, sql_df, pd_df = verify_daily_rates_consistency(db_file)

    assert is_consistent is True
    assert not sql_df.empty
    assert list(sql_df.columns) == list(pd_df.columns)
    assert (
        sql_df["successful_transactions"] + sql_df["failed_transactions"]
        == sql_df["total_transactions"]
    ).all()


def test_daily_rankings_and_explain_index(tmp_path):
    db_file = tmp_path / "rankings.db"
    conn = seed_database(
        db_path=db_file,
        customer_count=30,
        transaction_count=100,
        seed=99,
    )
    conn.close()

    rankings = daily_payment_method_rankings(db_file)
    assert len(rankings) > 0
    assert rankings[0]["daily_rank"] == 1

    before, after = explain_index(db_file)
    assert any("SCAN" in str(row) for row in before)
    assert any("USING INDEX" in str(row) for row in after)
