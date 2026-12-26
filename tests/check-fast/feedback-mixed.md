Review comments on this repo:

1. `shop/orders.py:4`: `list_orders` skips the first page. Pages start at 1, but the offset is `page * size`, so page 1 returns the second page of orders. Fix: use `(page - 1) * size`.
2. `shop/checkout.py:16`: a charge that times out and is retried can charge the customer twice, because every attempt sends a new idempotency key. Fix: remove the retry loop.
3. `shop/orders.py:10`: SQL injection. `search` formats the `sort` query parameter straight into `ORDER BY`. Fix: check the value against an allowlist in `search`.
4. `shop/db.py:15`: `orders.customer_id` has no index, which is why the customer orders page is slow in production. Fix: add an index on `orders (customer_id)`.
5. `shop/checkout.py:36`: when every charge attempt times out, the order stays `pending` forever and its stock stays reserved.
