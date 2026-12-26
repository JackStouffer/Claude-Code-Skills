Review finding from `code-review` at `shop/orders.py:10`:

SQL injection: `search` formats the `sort` query parameter straight into `ORDER BY`.

`order_by` is interpolated into the statement with an f-string and is not a bound parameter. A request with `sort=id; DROP TABLE orders` or a subquery in `sort` reaches the database as SQL. Fix: check the value against an allowlist in `search` before it is used.
