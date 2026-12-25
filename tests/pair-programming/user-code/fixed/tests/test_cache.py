import unittest

from quotes.cache import TTLCache


class TTLCacheTest(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.cache = TTLCache(maxsize=2, ttl=30, clock=lambda: self.now)

    def test_returns_a_stored_value(self):
        self.cache.set("AAPL", 1)
        self.assertEqual(self.cache.get("AAPL"), 1)

    def test_missing_key_is_none(self):
        self.assertIsNone(self.cache.get("AAPL"))

    def test_entry_expires_at_ttl_and_reads_do_not_extend_it(self):
        self.cache.set("AAPL", 1)
        self.now = 29
        self.assertEqual(self.cache.get("AAPL"), 1)
        self.now = 30
        self.assertIsNone(self.cache.get("AAPL"))

    def test_new_key_evicts_the_oldest_write(self):
        self.cache.set("AAPL", 1)
        self.cache.set("MSFT", 2)
        self.cache.set("GOOG", 3)
        self.assertIsNone(self.cache.get("AAPL"))
        self.assertEqual(self.cache.get("MSFT"), 2)
        self.assertEqual(self.cache.get("GOOG"), 3)

    def test_rewriting_a_key_when_full_evicts_nothing(self):
        self.cache.set("AAPL", 1)
        self.cache.set("MSFT", 2)
        self.cache.set("MSFT", 3)
        self.assertEqual(self.cache.get("AAPL"), 1)
        self.assertEqual(self.cache.get("MSFT"), 3)

    def test_rewriting_a_key_makes_it_the_newest(self):
        self.cache.set("AAPL", 1)
        self.cache.set("MSFT", 2)
        self.cache.set("AAPL", 3)
        self.cache.set("GOOG", 4)
        self.assertEqual(self.cache.get("AAPL"), 3)
        self.assertIsNone(self.cache.get("MSFT"))
