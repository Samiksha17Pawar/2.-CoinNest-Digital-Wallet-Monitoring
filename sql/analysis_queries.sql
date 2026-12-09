-- Business question: daily success and failure rates for each payment method.
SELECT * FROM daily_payment_method_rates ORDER BY transaction_date, payment_method;

-- Example join and aggregation: merchant-wise payment totals.
SELECT m.merchant_name, COUNT(*) AS transaction_count, SUM(t.amount_inr_paise) AS total_inr_paise
FROM transactions t JOIN merchants m ON m.merchant_id=t.merchant_id
GROUP BY m.merchant_id, m.merchant_name ORDER BY total_inr_paise DESC;

-- CTE + window function: rank payment methods by successful payments per day.
WITH daily_success AS (
    SELECT date(t.created_at) AS transaction_date,
           pm.method_name AS payment_method,
           COUNT(*) AS successful_count
    FROM transactions t
    JOIN payment_methods pm ON pm.payment_method_id = t.payment_method_id
    WHERE t.status = 'SUCCESS'
    GROUP BY date(t.created_at), pm.payment_method_id, pm.method_name
)
SELECT transaction_date, payment_method, successful_count,
       RANK() OVER (PARTITION BY transaction_date ORDER BY successful_count DESC) AS daily_rank
FROM daily_success ORDER BY transaction_date, daily_rank, payment_method;

-- Query-plan comparison (run before and after creating the index).
EXPLAIN QUERY PLAN SELECT * FROM transactions WHERE created_at >= '2026-11-01';
CREATE INDEX IF NOT EXISTS idx_transactions_created_at ON transactions(created_at);
EXPLAIN QUERY PLAN SELECT * FROM transactions WHERE created_at >= '2026-11-01';
