# shop

Order backend. Standard library only.

- `shop/api.py`: request handlers. `page` starts at 1.
- `shop/checkout.py`: places an order and charges for it. The payment provider drops about 2% of
  connections, so a charge that times out is retried.
- `shop/orders.py`, `shop/customers.py`: queries.
- `shop/db.py`: schema.

Run the tests with `python3 -m unittest`.
