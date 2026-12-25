import unittest
from decimal import Decimal

from quotes.portfolio import portfolio_value


class FakeClient:
    def get_quote(self, symbol):
        return {"AAPL": Decimal("10"), "MSFT": Decimal("20")}[symbol]


class PortfolioTest(unittest.TestCase):
    def test_sums_holdings(self):
        self.assertEqual(portfolio_value({"AAPL": 2, "MSFT": 1}, FakeClient()), Decimal("40"))

    def test_symbols_are_case_insensitive(self):
        self.assertEqual(portfolio_value({"aapl": 1}, FakeClient()), Decimal("10"))
