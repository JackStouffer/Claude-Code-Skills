import uuid

CHARGE_ATTEMPTS = 3


class PaymentTimeout(Exception):
    """The provider did not answer. The charge may or may not have gone through."""


class OutOfStock(Exception):
    pass


def charge(provider, order_id, amount_cents):
    for attempt in range(1, CHARGE_ATTEMPTS + 1):
        key = str(uuid.uuid4())
        try:
            return provider.charge(amount_cents, idempotency_key=key, reference=order_id)
        except PaymentTimeout:
            if attempt == CHARGE_ATTEMPTS:
                raise


def place_order(conn, provider, customer_id, product_id):
    with conn:
        reserved = conn.execute(
            "UPDATE products SET stock = stock - 1 WHERE id = ? AND stock > 0", (product_id,)
        )
        if reserved.rowcount == 0:
            raise OutOfStock(product_id)
        price = conn.execute("SELECT price_cents FROM products WHERE id = ?", (product_id,)).fetchone()[0]
        order_id = conn.execute(
            "INSERT INTO orders (customer_id, product_id, total_cents) VALUES (?, ?, ?)",
            (customer_id, product_id, price),
        ).lastrowid
    charge(provider, order_id, price)
    with conn:
        conn.execute("UPDATE orders SET status = 'paid' WHERE id = ?", (order_id,))
    return order_id
