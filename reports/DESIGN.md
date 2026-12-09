# CoinNest database design summary

## Tables and relationships
- customers 1—many accounts: one customer may own wallet accounts.
- accounts 1—many transactions: each payment is charged to one wallet account.
- merchants 1—many transactions: each recorded payment is made to one merchant.
- payment_methods 1—many transactions: each payment uses one method.
- transactions 1—many payment_attempts: a logical payment can have multiple tries.
- transactions 1—many fraud_alerts: a payment may trigger zero or more alerts.
- exchange_rates 1—many transactions: a stored daily currency rate may be referenced by many transactions.

## 3NF justification
Customer, merchant and payment-method attributes are stored once in their own tables. Accounts reference customers rather than repeating customer details. Transactions reference account, merchant and payment method IDs rather than repeating their descriptive attributes. Attempts and fraud alerts are separate child records because each transaction may have multiple attempts or alerts. Exchange rates are stored by currency pair and date and referenced by foreign key. Non-key attributes describe their table's key, the design avoids repeating groups, and transitive descriptive dependencies are moved to lookup tables.

## Business-question definition
For each calendar date and payment method, count logical transactions whose final status is SUCCESS or FAILED. Success rate = successful logical transactions / (successful + failed logical transactions) × 100. Failure rate = failed logical transactions / (successful + failed logical transactions) × 100. PENDING transactions are excluded until they have a final outcome. Retry rows are not counted as separate payments.
