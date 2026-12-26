import unittest

from shop import api, checkout, customers, db


class Provider:
    def __init__(self, timeouts=0):
        self.timeouts = timeouts
        self.calls = []

    def charge(self, amount_cents, idempotency_key, reference):
        self.calls.append((amount_cents, idempotency_key, reference))
        if len(self.calls) <= self.timeouts:
            raise checkout.PaymentTimeout()
        return "ok"


class ShopTest(unittest.TestCase):
    def setUp(self):
        self.conn = db.connect()
        self.customer = customers.add_customer(self.conn, "Ada")
        self.conn.execute("INSERT INTO products (id, price_cents, stock) VALUES (1, 1500, 2)")
        self.conn.commit()
        self.order = {"customer_id": self.customer, "product_id": 1}

    def test_order_is_paid(self):
        status, body = api.post_order(self.conn, Provider(), self.order)
        self.assertEqual(status, 201)
        row = self.conn.execute("SELECT * FROM orders WHERE id = ?", (body["id"],)).fetchone()
        self.assertEqual((row["status"], row["total_cents"]), ("paid", 1500))

    def test_timed_out_charge_is_retried(self):
        provider = Provider(timeouts=1)
        self.assertEqual(api.post_order(self.conn, provider, self.order)[0], 201)
        self.assertEqual(len(provider.calls), 2)

    def test_out_of_stock(self):
        self.conn.execute("UPDATE products SET stock = 0")
        self.assertEqual(api.post_order(self.conn, Provider(), self.order)[0], 409)

    def test_search_sorts(self):
        for _ in range(2):
            api.post_order(self.conn, Provider(), self.order)
        ids = [row["id"] for row in api.search_orders(self.conn, {"sort": "oldest"})[1]]
        self.assertEqual(ids, sorted(ids))
