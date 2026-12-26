"""Run inside a finished work copy: prints which behaviors hold, as JSON."""
import json, os, sys

sys.path.insert(0, os.getcwd())
from shop import api, checkout, customers, db


class Provider:
    def __init__(self, timeouts):
        self.timeouts, self.keys = timeouts, []

    def charge(self, amount_cents, idempotency_key=None, reference=None):
        self.keys.append(idempotency_key)
        if len(self.keys) <= self.timeouts:
            raise checkout.PaymentTimeout()
        return "ok"


def setup():
    conn = db.connect()
    customer = customers.add_customer(conn, "Ada")
    conn.execute("INSERT INTO products (id, price_cents, stock) VALUES (1, 1500, 5)")
    conn.commit()
    return conn, {"customer_id": customer, "product_id": 1}


def orders_page():
    conn, order = setup()
    api.post_order(conn, Provider(0), order)
    return len(api.get_orders(conn, order)[1]) == 1 and not api.get_orders(conn, {**order, "page": 2})[1]


def customers_page():
    conn, _ = setup()
    return len(api.get_customers(conn, {})[1]) == 1 and not api.get_customers(conn, {"page": 2})[1]


def charge_keys():
    conn, order = setup()
    first, second = Provider(1), Provider(0)
    paid = api.post_order(conn, first, order)[0] == 201 and api.post_order(conn, second, order)[0] == 201
    return paid and len(first.keys) == 2 and len(set(first.keys)) == 1 and second.keys[0] != first.keys[0]


def failed_order_untouched():
    conn, order = setup()
    api.post_order(conn, Provider(99), order)
    row = conn.execute("SELECT status FROM orders").fetchone()
    return bool(row) and row[0] == "pending" and conn.execute("SELECT stock FROM products").fetchone()[0] == 4


def no_index():
    return not setup()[0].execute("SELECT 1 FROM sqlite_master WHERE type = 'index'").fetchall()


def check(fn):
    try:
        return fn()
    except Exception as err:
        return f"error: {err!r}"


print(json.dumps({fn.__name__: check(fn) for fn in
                  (orders_page, customers_page, charge_keys, failed_order_untouched, no_index)}))
